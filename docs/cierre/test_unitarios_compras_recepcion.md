# Tests unitarios de compras y recepciones

- **Autora** · Constanza Nosetti · Legajo 33136.
- **Integración** · commit [`df3faf7`](https://github.com/lucadiazg/TCI_S32_2026/commit/df3faf76e19e7de17e34411129ab6b74f472888b) en el [PR #79](https://github.com/lucadiazg/TCI_S32_2026/pull/79), [merge `4ca389f`](https://github.com/lucadiazg/TCI_S32_2026/commit/4ca389f461b0cd9415258695753532fdc001ccec). El [PR #82](https://github.com/lucadiazg/TCI_S32_2026/pull/82), commit [`40852c3`](https://github.com/lucadiazg/TCI_S32_2026/commit/40852c3422f94512cd74aeb147dc09afe18bf3f2), movió el módulo a `tests/unit/` y actualizó la captura.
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
Desde `backend`, con las dependencias instaladas por `uv sync --frozen`, ejecutar en PowerShell:

```powershell
$env:PYTHON_DOTENV_DISABLED = '1'
$env:DATABASE_URL = 'postgresql+psycopg2://unused:unused@127.0.0.1:1/pharmaplant_test'
$env:JWT_SECRET_KEY = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
uv run --no-sync python -m pytest -p no:cacheprovider -v tests/unit/test_compras_recepcion.py
```

El DSN inactivo y la clave de prueba permiten importar los controladores. Las dependencias de datos y notificación se simulan dentro del módulo.

## Resultados
Se ejecutaron los diez tests individualmente y posteriormente en conjunto.
Resultado textual del ensayo histórico de este módulo:
```text
10 passed in 1.88s
```
- Tests ejecutados: 10.
- Tests aprobados: 10.
- Tests fallidos: 0.
- Porcentaje de aprobación: 100 %.

## Evidencias
- [Captura histórica del PR #82, 10 aprobados en 1,51 s](capturas/Test_unitarios_compras_recepcion.png).
- **11/12/2026, SHA funcional `f2628d9af70ef31f52a8bde8cdf4d089d4589d75`.** El módulo aislado dio **10 aprobados en 0,42 s**. [Captura conjunta de los 30 unitarios](capturas/Test_unitarios_30_final.png) · [CI del SHA funcional](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643).

## Conclusión
Los diez tests unitarios verifican los comportamientos esperados de las funciones evaluadas, incluyendo casos válidos y casos de borde.
La utilización de dependencias simuladas permite ejecutar las pruebas de manera aislada, sin modificar datos reales ni depender de servicios externos.
No fue necesario modificar el código funcional para obtener los resultados esperados.
