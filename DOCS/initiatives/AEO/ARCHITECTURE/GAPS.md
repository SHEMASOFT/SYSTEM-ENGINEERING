# GAPS — Brechas entre realidad y objetivo

| Campo | Valor |
|---|---|
| Estado | **No iniciado** |
| Fases responsables | D0 (identificacion) y D1 (priorizacion) |
| Ultima actualizacion | 2026-12-10 |

## 1. Proposito

Registrar diferencias verificadas entre la situacion existente y la arquitectura objetivo, con impacto, evidencia y prioridad.

## 2. Estado

No hay brechas confirmadas porque D0 no ha comenzado. Este documento no debe usarse para afirmar carencias del sistema.

## 3. Insumos conocidos (candidatos, no conclusiones)

Los siguientes elementos son entradas para D0. Se conservan como `REPORTED` o deuda documental hasta su verificacion:

| Insumo | Origen | Clasificacion |
|---|---|---|
| 17 hallazgos de la auditoria de memoria | Informe del propietario, registrado en `AEO-EVD-0004` | REPORTED |
| `DOCS/README.md` afirma que el arbol publico solo contiene referencia | Deuda detectada en preflight | VERIFIED |
| Indice `DOCS/adr/README.md` no incluye `ADR-0033` | Preflight | VERIFIED |
| Markdown-first no es validado por schema ni por `se trace` | Decision ADR-1001 | VERIFIED |
| Floor de version MANAGED debe actualizarse en cada bump | Codigo de validacion | VERIFIED |

**Nota de clasificacion:** cada fila lleva una sola etiqueta. El origen y el matiz se describen en la columna "Origen"; no se combinan etiquetas con matices entre parentesis.

## 4. Metodo previsto

1. Verificar cada insumo contra codigo, tests y registros.
2. Clasificarlo como brecha real, deuda menor o falso positivo.
3. Estimar impacto en AEO.
4. Proponer decision: aceptar, mitigar, corregir o diferir.
5. Priorizar por riesgo y dependencia.
6. Registrar evidencia y decision asociada.

## 5. Regla

No convertir automaticamente una limitacion conocida en una tarea de implementacion. Primero evaluar relevancia, impacto, alternativas y costo.
