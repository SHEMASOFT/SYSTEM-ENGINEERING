# OBSERVABILITY — Modelo de observabilidad, evaluación y aprendizaje (D1)

| Campo | Valor |
|---|---|
| Estado | **DESIGN-ONLY** — propuesta de diseño, no implementada |
| Fase | D1 — diseno objetivo |
| Ultima actualizacion | 2026-12-10 |
| Clasificacion | DESIGN-ONLY |

## 1. Proposito

Definir cómo AEO observa, evalúa y aprende de su propia ejecución: trazas, resultados, calidad, confiabilidad, retrabajo, latencia, costos, y ciclo de aprendizaje adaptativo.

## 2. Métricas de observabilidad

| Métrica | Descripción | Umbral de alerta | Origen |
|---|---|---|---|
| Latencia de ejecución | Tiempo desde inicio hasta final de tarea | Según nivel de ceremonia | C4, C7 |
| Consumo de tokens | Tokens usados por ejecución | Según presupuesto asignado | C4, C7 |
| Costo de ejecución | Costo estimado por ejecución | Según presupuesto asignado | C4, C7 |
| Calidad de resultado | Puntuación de calidad por revisión independiente | Umbral definido por tarea | C5, C7 |
| Confiabilidad de agente | Tasa de éxito histórica del agente | Umbral definido por rol | C7, C8 |
| Retrabajo | Número de repeticiones de tarea | Umbral definido por fase | C7, C8 |
| Desviación plan-ejecución | Diferencia entre plan estimado y real | Umbral definido por fase | C2, C7 |

## 3. Ciclo de aprendizaje adaptativo (C8)

```
[Detección de patrones] --> [Propuesta de mejora] --> [Evaluación de candidato] --> [Aprobación humana] --> [Registro y reversibilidad]
```

### 3.1. Detectar (C7)

C7 identifica patrones y desviaciones en ejecuciones:
- Resultados inconsistentes entre tareas similares
- Agentes con baja confiabilidad recurrente
- Desviaciones significativas entre plan y ejecución
- Retrabajo frecuente en ciertos tipos de tarea

### 3.2. Proponer (C8)

C8 propone cambios en prompts, skills, perfiles y políticas basados en patrones detectados. Cada propuesta incluye:
- Descripción del cambio
- Rationale y evidencia de mejora esperada
- Alternativas consideradas
- Riesgos de la propuesta

### 3.3. Evaluar (C8)

Antes de adoptar un candidato, C8 lo evalúa:
- Pruebas de comportamiento (no suites completas)
- Comparación con baseline actual
- Análisis de impacto en dependencias

### 3.4. Aprobar (Propietario)

El propietario aprueba o rechaza el cambio. Ningún cambio se aplica sin aprobación humana.

### 3.5. Registrar (C8)

El cambio adoptado se registra con:
- Historial de cambios
- Evidencia de la mejora
- Aprobación del propietario
- Contrato de reversibilidad (cómo deshacer el cambio si causa problemas)

## 4. Reglas de aprendizaje

| Regla | Descripción |
|---|---|
| L-1: No modificación autónoma | C8 nunca modifica contratos, permisos o políticas críticas sin aprobación humana. |
| L-2: Evidencia requerida | Toda propuesta de mejora debe incluir evidencia de beneficio esperado. |
| L-3: Reversibilidad | Todo cambio adoptado debe ser reversible si causa problemas. |
| L-4: Evaluación antes de adopción | Los candidatos se evalúan antes de ser aceptados, no después. |

## 5. Métricas que permiten demostrar mejoras

| Métrica | Cómo se mide | Cómo se usa |
|---|---|---|
| Tasa de éxito por agente | Éxitos / total de tareas por agente | Seleccionar agente para tareas similares |
| Tiempo medio de resolución | Tiempo promedio por tipo de tarea | Detectar degradación de rendimiento |
| Tasa de retrabajo | Tareas repetidas / total de tareas | Identificar áreas de mejora en planificación |
| Calidad media por agente | Puntuación media de revisión independiente | Seleccionar agente para tareas críticas |
| Cobertura de pruebas | Pruebas ejecutadas / pruebas planificadas | Detectar gaps en verificación |

## 6. Relación con otros componentes

| Componente | Relación con observabilidad |
|---|---|
| C4 (Ejecución) | Provee trazas, estados y resultados de ejecución |
| C5 (Verificación) | Provee resultados de pruebas y revisiones |
| C2 (Planificación) | Provee plan estimado para comparar con ejecución real |
| C3 (Selección) | Usa puntuaciones de calidad y confiabilidad para seleccionar agentes |
| C8 (Aprendizaje) | Consume todas las métricas para proponer mejoras |
