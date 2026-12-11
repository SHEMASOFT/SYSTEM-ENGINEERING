# ADR-1005 — Estrategia de producto: construir verticalmente (P0 primero)

| Campo | Valor |
|---|---|
| ID | ADR-1005 |
| Título | Estrategia de producto: construir verticalmente (P0 primero) |
| Estado | Proposed (D1) |
| Fecha | 2026-12-10 |
| Autor | SHEMA-AI Coordinador (rol Architect delegado) |
| Clasificacion | DESIGN-ONLY |

## 1. Contexto

AEO tiene nueve capacidades (C1-C9) definidas en la arquitectura objetivo. Construir todas horizontalmente (todas a la vez) llevaría a sobreingeniería, delays y componentes sin uso inmediato. D1 debe definir una primera entrega funcional (P0) que complete un recorrido real de extremo a extremo.

## 2. Decisión

Adoptar una estrategia de **construir verticalmente (P0 primero)**:

- **P0:** Recorrido completo de extremo a extremo con capacidades mínimas necesarias.
- **P1:** Perfiles de agentes basados en evidencia, evaluación operacional, aprendizaje adaptativo.
- **P2:** Capacidades avanzadas, integración con otros harnesses, optimización.

## 3. Recorrido P0 (doce etapas)

1. Usuario presenta tarea.
2. AEO comprende intención, requisitos y restricciones (C1).
3. Clasifica riesgo y complejidad (C2).
4. Recupera contexto relevante (C6).
5. Elabora plan y lo descompone (C2).
6. Selecciona agentes adecuados (C3).
7. Delega y supervisa ejecución (C3, C4).
8. Recoge resultados y evidencias (C4, C7).
9. Ejecuta pruebas y revisión independiente según corresponda (C5).
10. Detecta bloqueos y solicita decisiones humanas cuando sean necesarias (C4, C9).
11. Produce informe final verificable (C4, C7).
12. Cierra sesión y conserva continuidad (C4, C6).

El recorrido debe funcionar con capacidades disponibles, sin depender de funcionalidades futuras de P1 o P2.

## 4. Alternativas consideradas

| Alternativa | Ventajas | Desventajas | Decisión |
|---|---|---|---|
| A: Construir todas las capacidades (C1-C9) horizontalmente | Cobertura completa desde el inicio | Sobreingeniería, delays, componentes sin uso inmediato | Rechazada |
| B: Construir verticalmente (P0 primero) | Valor funcional temprano, menor riesgo, retroalimentación temprana | Requiere definir P0 con cuidado | Aceptada |
| C: Solo construir C1 y C2 (sin ejecución) | Muy rápido de entregar | No entrega valor funcional completo | Rechazada |

## 5. Consecuencias

### Positivas
- Entrega valor funcional temprano (P0 funciona de extremo a extremo).
- Menor riesgo de sobreingeniería.
- Retroalimentación temprana del propietario sobre el recorrido completo.
- Posibilidad de ajustar arquitectura basada en uso real.

### Negativas
- P0 tiene capacidades limitadas (no todas las C1-C9 están al 100%).
- Algunas funcionalidades avanzadas quedan para P1/P2.
- Requiere disciplina para no ampliar alcance de P0.

## 6. Reglas de D1 aplicables

- `ARCHITECTURE/TO_BE.md`: regla 6 (no implementar nada durante el diseño).
- `ARCHITECTURE/GOVERNANCE.md`: regla G-8 (operaciones destructivas protegidas).
- `SCOPE.md`: regla 6 (ampliación de alcance requiere aprobación del propietario).

## 7. Relación con otros ADR

- ADR-1002: Arquitectura objetivo — define las nueve capacidades; ADR-1005 selecciona cuáles construir primero.
- ADR-1003: Modelo de memoria — P0 usa memoria canónica y de sesión, no Experience Memory avanzada.
- ADR-1004: Integración con OpenCode — P0 usa OpenCode como harness inicial.
- ADR-1005: Esta decisión define el alcance de P0.
