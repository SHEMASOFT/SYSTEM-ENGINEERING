"""LLM Provider Abstraction for SYSTEM-ENGINEERING.

Abstract base class and concrete implementations for LLM providers.
Supports OpenAI, Anthropic, and local models (Ollama, vLLM, llama.cpp).
"""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Iterator, List, Optional

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


@dataclass
class LLMMessage:
    """A single message in a conversation."""
    role: str  # system, user, assistant, tool
    content: str
    tool_calls: Optional[List[Dict]] = None
    tool_call_id: Optional[str] = None
    name: Optional[str] = None


@dataclass
class LLMResponse:
    """Response from an LLM provider."""
    content: str
    tool_calls: Optional[List[Dict]] = None
    usage: Optional[Dict[str, int]] = None
    finish_reason: Optional[str] = None
    raw_response: Optional[Any] = None


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, model: str, **kwargs):
        self.model = model
        self.config = kwargs

    @abstractmethod
    def chat(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        **kwargs
    ) -> LLMResponse:
        """Send messages and get a complete response."""
        raise NotImplementedError

    @abstractmethod
    def stream_chat(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        **kwargs
    ) -> Iterator[LLMResponse]:
        """Stream chat responses."""
        raise NotImplementedError

    def _format_messages(self, messages: List[LLMMessage]) -> List[Dict]:
        formatted = []
        for m in messages:
            entry: Dict[str, Any] = {"role": m.role, "content": m.content}
            if m.tool_calls:
                entry["tool_calls"] = m.tool_calls
            if m.tool_call_id:
                entry["tool_call_id"] = m.tool_call_id
            if m.name:
                entry["name"] = m.name
            formatted.append(entry)
        return formatted


class OpenAIProvider(LLMProvider):
    """OpenAI API provider (also works with OpenAI-compatible endpoints)."""

    def __init__(
        self,
        model: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        organization: Optional[str] = None,
        **kwargs
    ):
        if not HAS_OPENAI:
            raise ImportError("openai package required: pip install openai")
        super().__init__(model, **kwargs)
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = base_url
        self.organization = organization
        if not self.api_key:
            raise ValueError("OpenAI API key required (OPENAI_API_KEY env var or api_key param)")
        client_kwargs: Dict[str, Any] = {"api_key": self.api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
        if organization:
            client_kwargs["organization"] = organization
        self.client = openai.OpenAI(**client_kwargs)

    @staticmethod
    def _to_oai_tools(tools: Optional[List[Dict]]) -> Optional[List[Dict]]:
        if not tools:
            return None
        out = []
        for tool in tools:
            func = tool.get("function", tool)
            out.append({
                "type": "function",
                "function": {
                    "name": func.get("name", ""),
                    "description": func.get("description", ""),
                    "parameters": func.get("parameters", {"type": "object", "properties": {}}),
                },
            })
        return out

    def chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        req_kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs,
        }
        oai_tools = self._to_oai_tools(tools)
        if oai_tools:
            req_kwargs["tools"] = oai_tools
        try:
            response = self.client.chat.completions.create(**req_kwargs)
        except Exception as exc:
            return LLMResponse(content="", finish_reason="error", raw_response={"error": str(exc)})

        choice = response.choices[0]
        tool_calls = None
        if choice.message.tool_calls:
            tool_calls = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in choice.message.tool_calls
            ]
        usage = None
        if response.usage:
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }
            # Extract cached tokens (OpenAI: prompt_tokens_details.cached_tokens)
            prompt_tokens_details = getattr(response.usage, "prompt_tokens_details", None)
            if prompt_tokens_details and getattr(prompt_tokens_details, "cached_tokens", None) is not None:
                usage["cached_tokens"] = prompt_tokens_details.cached_tokens
        return LLMResponse(
            content=choice.message.content or "",
            tool_calls=tool_calls,
            usage=usage,
            finish_reason=choice.finish_reason,
            raw_response=response,
        )

    def stream_chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        req_kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            **kwargs,
        }
        oai_tools = self._to_oai_tools(tools)
        if oai_tools:
            req_kwargs["tools"] = oai_tools
        stream = self.client.chat.completions.create(**req_kwargs)
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield LLMResponse(
                    content=chunk.choices[0].delta.content,
                    finish_reason=chunk.choices[0].finish_reason,
                )


class AnthropicProvider(LLMProvider):
    """Anthropic (Claude) API provider."""

    def __init__(self, model, api_key=None, base_url=None, **kwargs):
        if not HAS_ANTHROPIC:
            raise ImportError("anthropic package required: pip install anthropic")
        super().__init__(model, **kwargs)
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.base_url = base_url
        if not self.api_key:
            raise ValueError("Anthropic API key required (ANTHROPIC_API_KEY env var or api_key param)")
        client_kwargs: Dict[str, Any] = {"api_key": self.api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
        self.client = anthropic.Anthropic(**client_kwargs)

    @staticmethod
    def _split_system(messages: List[LLMMessage]):
        system_parts: List[str] = []
        out: List[Dict[str, Any]] = []
        for m in messages:
            if m.role == "system":
                if m.content:
                    system_parts.append(m.content)
            elif m.role == "assistant" and m.tool_calls:
                blocks: List[Dict[str, Any]] = []
                if m.content:
                    blocks.append({"type": "text", "text": m.content})
                for idx, tc in enumerate(m.tool_calls):
                    fn = tc.get("function", {}) if isinstance(tc, dict) else {}
                    raw_args = fn.get("arguments", {})
                    if isinstance(raw_args, str):
                        try:
                            parsed_args = json.loads(raw_args) if raw_args.strip() else {}
                        except json.JSONDecodeError:
                            parsed_args = {}
                    elif isinstance(raw_args, dict):
                        parsed_args = raw_args
                    else:
                        parsed_args = {}
                    if not isinstance(parsed_args, dict):
                        parsed_args = {}
                    blocks.append({
                        "type": "tool_use",
                        "id": (tc.get("id") if isinstance(tc, dict) else None) or f"call_{idx}",
                        "name": fn.get("name", ""),
                        "input": parsed_args,
                    })
                out.append({"role": "assistant", "content": blocks})
            elif m.role == "tool":
                tool_result_block = {
                    "type": "tool_result",
                    "tool_use_id": m.tool_call_id or "",
                    "content": m.content or "",
                }
                if (
                    out
                    and out[-1].get("role") == "user"
                    and isinstance(out[-1].get("content"), list)
                ):
                    out[-1]["content"].append(tool_result_block)
                else:
                    out.append({"role": "user", "content": [tool_result_block]})
            else:
                out.append({"role": m.role, "content": m.content})
        return "\n\n".join(system_parts), out

    @staticmethod
    def _to_anthropic_tools(tools: Optional[List[Dict]]) -> Optional[List[Dict]]:
        if not tools:
            return None
        out = []
        for tool in tools:
            func = tool.get("function", tool)
            out.append({
                "name": func.get("name", ""),
                "description": func.get("description", ""),
                "input_schema": func.get("parameters", {"type": "object", "properties": {}}),
            })
        return out

    def chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        system, msgs = self._split_system(messages)
        req_kwargs: Dict[str, Any] = {
            "model": self.model,
            "system": system,
            "messages": msgs,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        anth_tools = self._to_anthropic_tools(tools)
        if anth_tools:
            req_kwargs["tools"] = anth_tools
        try:
            response = self.client.messages.create(**req_kwargs)
        except Exception as exc:
            return LLMResponse(content="", finish_reason="error", raw_response={"error": str(exc)})

        content_parts: List[str] = []
        tool_calls: List[Dict] = []
        for block in response.content:
            if block.type == "text":
                content_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "type": "function",
                    "function": {"name": block.name, "arguments": json.dumps(block.input)},
                })
        cache_create = getattr(response.usage, "cache_creation_input_tokens", 0) or 0
        cache_read = getattr(response.usage, "cache_read_input_tokens", 0) or 0
        return LLMResponse(
            content="\n".join(content_parts),
            tool_calls=tool_calls or None,
            usage={
                "prompt_tokens": response.usage.input_tokens,
                "completion_tokens": response.usage.output_tokens,
                "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
                "cached_tokens": cache_create + cache_read,
            },
            finish_reason=response.stop_reason,
            raw_response=response,
        )

    def stream_chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        system, msgs = self._split_system(messages)
        req_kwargs: Dict[str, Any] = {
            "model": self.model,
            "system": system,
            "messages": msgs,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        anth_tools = self._to_anthropic_tools(tools)
        if anth_tools:
            req_kwargs["tools"] = anth_tools
        with self.client.messages.stream(**req_kwargs) as stream:
            for chunk in stream:
                if chunk.type == "content_block_delta" and chunk.delta.type == "text_delta":
                    yield LLMResponse(content=chunk.delta.text, finish_reason=None)
                elif chunk.type == "message_stop":
                    yield LLMResponse(content="", finish_reason="stop")



class LocalProvider(LLMProvider):
    """Local model provider (Ollama, vLLM, llama.cpp server, OpenAI-compatible)."""

    def __init__(self, model, base_url="http://localhost:11434", api_key: Optional[str] = None, **kwargs):
        if not HAS_REQUESTS:
            raise ImportError("requests package required: pip install requests")
        super().__init__(model, **kwargs)
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if self.api_key:
            self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})

    @staticmethod
    def _to_local_tools(tools: Optional[List[Dict]]) -> Optional[List[Dict]]:
        if not tools:
            return None
        out = []
        for tool in tools:
            func = tool.get("function", tool)
            out.append({
                "type": "function",
                "function": {
                    "name": func.get("name", ""),
                    "description": func.get("description", ""),
                    "parameters": func.get("parameters", {"type": "object", "properties": {}}),
                },
            })
        return out

    def chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        payload = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        if tools:
            payload["tools"] = self._to_local_tools(tools)
        try:
            resp = self.session.post(f"{self.base_url}/api/chat", json=payload, timeout=300)
            if resp.status_code == 404:
                return self._chat_openai_compatible(messages, tools, temperature, max_tokens)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            return LLMResponse(content="", finish_reason="error", raw_response={"error": str(exc)})

        message = data.get("message", {})
        return LLMResponse(
            content=message.get("content") or "",
            tool_calls=message.get("tool_calls"),
            finish_reason="stop",
            raw_response=data,
        )

    def _chat_openai_compatible(self, messages, tools, temperature, max_tokens):
        payload = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if tools:
            payload["tools"] = self._to_local_tools(tools)
        try:
            resp = self.session.post(f"{self.base_url}/v1/chat/completions", json=payload, timeout=300)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            return LLMResponse(content="", finish_reason="error", raw_response={"error": str(exc)})

        choices = data.get("choices") or []
        if not choices:
            return LLMResponse(content="", finish_reason="error", raw_response={"error": "Empty choices in provider response"})
        choice = choices[0]
        usage = None
        if "usage" in data and isinstance(data["usage"], dict):
            u = data["usage"]
            usage = {
                "prompt_tokens": u.get("prompt_tokens", 0),
                "completion_tokens": u.get("completion_tokens", 0),
                "total_tokens": u.get("total_tokens", 0),
            }
            # Extract cached tokens (OpenAI-compatible: prompt_tokens_details.cached_tokens)
            prompt_tokens_details = u.get("prompt_tokens_details")
            if isinstance(prompt_tokens_details, dict) and prompt_tokens_details.get("cached_tokens") is not None:
                usage["cached_tokens"] = prompt_tokens_details["cached_tokens"]
        msg = choice.get("message", {})
        return LLMResponse(
            content=msg.get("content") or "",
            tool_calls=msg.get("tool_calls"),
            finish_reason=choice.get("finish_reason", "stop"),
            usage=usage,
            raw_response=data,
        )

    def stream_chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        payload = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "stream": True,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        if tools:
            payload["tools"] = self._to_local_tools(tools)
        try:
            resp = self.session.post(f"{self.base_url}/api/chat", json=payload, stream=True, timeout=300)
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                message = data.get("message", {})
                if message.get("content"):
                    yield LLMResponse(content=message["content"], finish_reason=None)
                if data.get("done"):
                    yield LLMResponse(content="", finish_reason="stop")
                    break
        except Exception as exc:
            yield LLMResponse(content="", finish_reason="error", raw_response={"error": str(exc)})


class DummyProvider(LLMProvider):
    """Deterministic provider for tests that need no API keys."""

    def __init__(self, model="dummy", **kwargs):
        super().__init__(model, **kwargs)

    def chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        last = messages[-1].content if messages else ""
        return LLMResponse(
            content=json.dumps({"status": "COMPLETED", "output": {"echo": last}}),
            finish_reason="stop",
        )

    def stream_chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        yield LLMResponse(content="[DUMMY] ", finish_reason=None)
        yield LLMResponse(content="streaming ", finish_reason=None)
        yield LLMResponse(content="response", finish_reason="stop")


class UniversalProvider(LLMProvider):
    """Universal OpenAI-compatible provider.

    Works with any runtime that exposes an OpenAI-compatible chat completions
    endpoint (DeepSeek, OpenRouter, local OpenAI proxies, etc.). Configure the
    target runtime via ``base_url`` and ``api_key``.
    """

    def __init__(
        self,
        model: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 300,
        **kwargs
    ):
        if not HAS_REQUESTS:
            raise ImportError("requests package required: pip install requests")
        super().__init__(model, **kwargs)
        self.api_key = api_key or os.environ.get("SE_LLM_API_KEY")
        self.base_url = (base_url or "").rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if self.api_key:
            self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})

    def chat(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        **kwargs
    ) -> LLMResponse:
        if not self.base_url:
            return LLMResponse(
                content="",
                finish_reason="error",
                raw_response={"error": "UniversalProvider requires base_url"},
            )
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if tools:
            payload["tools"] = self._to_openai_tools(tools)

        url = f"{self.base_url}/chat/completions"
        try:
            resp = self.session.post(url, json=payload, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            return LLMResponse(
                content="", finish_reason="error", raw_response={"error": str(exc)}
            )

        choices = data.get("choices") or []
        if not choices:
            return LLMResponse(
                content="",
                finish_reason="error",
                raw_response={"error": "Empty choices in provider response"},
            )
        choice = choices[0]
        message = choice.get("message", {})
        tool_calls = None
        if message.get("tool_calls"):
            tool_calls = [
                {
                    "id": tc.get("id"),
                    "type": "function",
                    "function": {
                        "name": tc.get("function", {}).get("name", ""),
                        "arguments": tc.get("function", {}).get("arguments", "{}"),
                    },
                }
                for tc in message["tool_calls"]
            ]
        usage = None
        if "usage" in data and isinstance(data["usage"], dict):
            u = data["usage"]
            usage = {
                "prompt_tokens": u.get("prompt_tokens", 0),
                "completion_tokens": u.get("completion_tokens", 0),
                "total_tokens": u.get("total_tokens", 0),
            }
            cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens")
            if cached is not None:
                usage["cached_tokens"] = cached
        return LLMResponse(
            content=message.get("content") or "",
            tool_calls=tool_calls,
            usage=usage,
            finish_reason=choice.get("finish_reason", "stop"),
            raw_response=data,
        )

    def stream_chat(self, messages, tools=None, temperature=0.3, max_tokens=4096, **kwargs):
        if not self.base_url:
            yield LLMResponse(
                content="",
                finish_reason="error",
                raw_response={"error": "UniversalProvider requires base_url"},
            )
            return
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": self._format_messages(messages),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        if tools:
            payload["tools"] = self._to_openai_tools(tools)

        url = f"{self.base_url}/chat/completions"
        try:
            resp = self.session.post(url, json=payload, timeout=self.timeout, stream=True)
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    continue
                if line.startswith(b"data: "):
                    line = line[6:]
                if line == b"[DONE]":
                    break
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                choices = data.get("choices") or []
                if not choices:
                    continue
                choice = choices[0]
                delta = choice.get("delta", {})
                if delta.get("content"):
                    yield LLMResponse(content=delta["content"], finish_reason=None)
                if choice.get("finish_reason"):
                    yield LLMResponse(content="", finish_reason=choice["finish_reason"])
                    break
        except Exception as exc:
            yield LLMResponse(content="", finish_reason="error", raw_response={"error": str(exc)})

    @staticmethod
    def _to_openai_tools(tools: Optional[List[Dict]]) -> Optional[List[Dict]]:
        if not tools:
            return None
        out = []
        for tool in tools:
            func = tool.get("function", tool)
            out.append({
                "type": "function",
                "function": {
                    "name": func.get("name", ""),
                    "description": func.get("description", ""),
                    "parameters": func.get("parameters", {"type": "object", "properties": {}}),
                },
            })
        return out
