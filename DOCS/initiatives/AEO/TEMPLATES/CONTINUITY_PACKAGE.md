# Paquete de continuidad — <fase / sesion>

| Campo | Valor |
|---|---|
| Fase | <fase> |
| Sesion de origen | `AEO-SES-####` |
| Fecha | YYYY-MM-DD |
| Autor | <rol> |
| Estado de la fase | Not Started / In Progress / Blocked / Ready for Owner Review / Approved / Closed |
| Ultima actualizacion | YYYY-MM-DD |

## 1. Estado en una linea

<que existe, que no existe y cual es el unico siguiente paso autorizado>

## 2. Hecho y verificado

| Elemento | Evidencia | Clasificacion |
|---|---|---|
| <elemento> | `AEO-EVD-####` | VERIFIED |

## 3. Hecho pero no verificado

| Elemento | Que falta | Clasificacion |
|---|---|---|
| <elemento> | <comprobacion pendiente> | REPORTED |

## 4. No hecho / fuera de alcance

<lista explicita de lo que no se hizo y no se debe asumir>

## 5. Decisiones vigentes

| ADR | Decision | Estado |
|---|---|---|
| `ADR-####` | <resumen> | Accepted |

## 6. Tareas abiertas

| Tarea | Estado | Dependencia | Responsable |
|---|---|---|---|
| `AEO-TASK-####` | <estado> | <dependencia> | <rol> |

## 7. Riesgos y bloqueos

| Riesgo/Bloqueo | Impacto | Ruta de resolucion |
|---|---|---|
| `AEO-RSK-####` | <impacto> | <accion> |

## 8. Siguiente accion autorizada

<accion exacta; quien la autoriza; que evidencia debe producir>

## 9. Que NO hacer sin autorizacion

- Commit, push, PR o merge.
- Escribir o migrar memorias.
- Iniciar la fase siguiente.
- Modificar codigo, agentes, skills, policies o CI.
- Corregir deuda documental fuera de alcance.

## 10. Comandos de verificacion

```
<comandos exactos para reproducir el estado>
```

## 11. Archivos clave

<rutas de documentos que un agente nuevo debe leer primero>

## 12. Preguntas abiertas para el propietario

1. <pregunta concreta>
