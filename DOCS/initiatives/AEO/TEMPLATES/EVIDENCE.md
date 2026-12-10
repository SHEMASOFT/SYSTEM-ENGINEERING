# AEO-EVD-#### — <Titulo de la evidencia>

| Campo | Valor |
|---|---|
| Fecha | YYYY-MM-DD |
| Worktree | <ruta> |
| Commit / base | <sha> |
| Metodo | <comando, prueba, API o revision> |
| Duracion | <tiempo real> |
| Clasificacion | VERIFIED / REPORTED / DESIGN-ONLY / BLOCKED |
| Resultado | PASS / FAIL / WARN / INFO / Pendiente |

**Que se comprobo:**

1. <hecho comprobado>
2. <hecho comprobado>

**Comando(s) exactos:**

```
<comando reproducible>
```

**Salida relevante:** <resumen fiel; sin inventar>

**Evidencia cruda:** <ruta local o `No versionada`> (los logs crudos no se versionan)

**Que NO prueba esta evidencia:** <limites>

**Limitaciones:** <condiciones del entorno, permisos, alcance>

**Relaciones:** `AEO-REQ-####`, `AEO-TASK-####`, `ADR-####`.

**Regla:** una evidencia `REPORTED` no se eleva a `VERIFIED` sin reproducir la comprobacion. Sin evidencia no hay `PASS`.
