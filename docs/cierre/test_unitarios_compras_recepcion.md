# Tests unitarios de compras y recepciones
## Objetivo
Verificar el funcionamiento de las reglas de negocio relacionadas con las recepciones de repuestos, las notificaciones de compras y las solicitudes de compra por previsión.

## Implementación
Los tests se encuentran en `backend/tests/unit/test_compras_recepcion.py` y fueron implementados utilizando pytest.
Se utiliza la estructura AAA (Arrange, Act, Assert):
- Arrange: preparación de los datos y dependencias simuladas.
- Act: ejecución de la función que se desea probar.
- Assert: verificación del resultado obtenido.
Se utilizan MagicMock y patch para simular las dependencias de las funciones evaluadas, evitando conexiones a bases de datos y servicios externos.
Los tests se ejecutan de forma aislada, sin necesidad de utilizar PostgreSQL, Docker ni realizar llamadas HTTP.

## Casos evaluados
| Nº | Caso de prueba | Resultado esperado |
|---|---|---|
| 1 | Incremento de stock después de una recepción | El stock físico aumenta de 5 a 8 unidades. |
| 2 | Recepción con cantidad cero | Se rechaza la recepción. |
| 3 | Recepción con cantidad negativa | Se rechaza la recepción. |
| 4 | Recepción superior a la cantidad pendiente | Se rechaza la recepción. |
| 5 | Recepción parcial | El pedido mantiene el estado pendiente. |
| 6 | Recepción completa | El pedido cambia al estado completado. |
| 7 | Notificación de pedido normal | La notificación incluye la urgencia normal. |
| 8 | Notificación de pedido urgente | La notificación incluye la urgencia urgente. |
| 9 | Destinatarios de notificaciones de compra | Se seleccionan usuarios activos con los roles Encargado y Gerencia. |
| 10 | Compra por previsión con stock suficiente | Se permite generar la solicitud de compra del Encargado. |

## Ejecución
Desde la carpeta backend, ejecutar:
```bash
uv run python -m pytest tests/unit/test_compras_recepcion.py -v
```
No es necesario iniciar Docker ni PostgreSQL.

## Resultados
Se ejecutaron los diez tests individualmente y posteriormente en conjunto.
Resultado de la ejecución conjunta:
```text
10 passed in 1.88s
```
- Tests ejecutados: 10.
- Tests aprobados: 10.
- Tests fallidos: 0.
- Porcentaje de aprobación: 100 %.

## Evidencias
- ![Resultados de los test unitarios](capturas/Test_unitarios_compras_recepcion.png)

## Conclusión
Los diez tests unitarios verifican los comportamientos esperados de las funciones evaluadas, incluyendo casos válidos y casos de borde.
La utilización de dependencias simuladas permite ejecutar las pruebas de manera aislada, sin modificar datos reales ni depender de servicios externos.
No fue necesario modificar el código funcional para obtener los resultados esperados.