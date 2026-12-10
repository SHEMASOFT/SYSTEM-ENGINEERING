# Architecture — Indice

Esta carpeta conserva el diagnostico de la situacion existente, la arquitectura objetivo, las brechas y el roadmap tecnico de AEO.

## Estado en PRE-D0

| Documento | Estado | Fase que lo produce |
|---|---|---|
| [`AS_IS.md`](AS_IS.md) | No iniciado | D0 — diagnostico AS-IS |
| [`TO_BE.md`](TO_BE.md) | No iniciado | D1 — diseno objetivo |
| [`GAPS.md`](GAPS.md) | No iniciado | D0/D1 |
| [`ROADMAP.md`](ROADMAP.md) | Esbozo inicial | PRE-D0 y actualizaciones por fase |

**Regla:** durante PRE-D0 no se emite diagnostico ni diseno. Los documentos AS_IS, TO_BE y GAPS solo declaran su estado, su metodo futuro y los insumos conocidos. Cualquier afirmacion sobre la arquitectura real de SYSTEM-ENGINEERING debe provenir de D0 y clasificarse como `VERIFIED` o `REPORTED`.

## Jerarquia

1. `AS_IS.md`: que existe realmente, comprobado contra codigo, pruebas y registros.
2. `GAPS.md`: diferencias entre la realidad y el objetivo, con impacto y evidencia.
3. `TO_BE.md`: arquitectura objetivo propuesta, con alternativas y trade-offs.
4. `ROADMAP.md`: fases, dependencias, puertas y criterios de aceptacion.

## Enlaces

- Vision y alcance: [`../CHARTER.md`](../CHARTER.md) y [`../SCOPE.md`](../SCOPE.md).
- Estado vigente: [`../STATUS.md`](../STATUS.md).
- Decisiones: [`../DECISIONS/README.md`](../DECISIONS/README.md).
