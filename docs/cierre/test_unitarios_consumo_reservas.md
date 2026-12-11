# Tests unitarios de consumo y reservas

- **Autor** · Luca Díaz Guevara
- **Legajo** · 33716
- **Integración** · commit [`353acf7`](https://github.com/lucadiazg/TCI_S32_2026/commit/353acf7) en el [PR #80](https://github.com/lucadiazg/TCI_S32_2026/pull/80), [merge `ffbbde9`](https://github.com/lucadiazg/TCI_S32_2026/commit/ffbbde9bab1dae1a4ffee49768b924975f443bcd).

## Objetivo

Verificar el cálculo de stock disponible, las validaciones del consumo de repuestos, la generación de alertas por umbral y el consumo de reservas de mantenimiento preventivo.

## Implementación

Los diez casos se encuentran en `backend/tests/unit/test_consumo_reservas.py` y utilizan pytest con la estructura Arrange / Act / Assert. Cada función prepara su propio escenario y ejecuta la propiedad o el servicio productivo de forma directa.

Se usan modelos reales de SQLModel en memoria, una sesión simulada con `MagicMock(spec=Session)`, registros en memoria para las búsquedas por clave y `patch` para sustituir las consultas y escrituras de los repositorios. Los mocks de notificación y de persistencia de alertas permiten inspeccionar los intentos de envío o registro. Las fixtures tienen alcance de función. La fixture `session` de integración de `conftest.py` solo abre PostgreSQL cuando se solicita y los casos unitarios se ejecutan sin ella.

Se evaluaron RN-01 (cantidad y descuento por uso), RN-05 (protección de las unidades reservadas), RN-02 (alerta cuando el disponible es igual o inferior al umbral) y RN-10 (consumo de una reserva activa de un preventivo en curso). También se verificó la asociación del repuesto con la máquina de la incidencia. En RN-10 se observó la transición en memoria y las llamadas a los colaboradores. La atomicidad, el rollback y la concurrencia se verifican en la suite de integración.

## Casos evaluados

| N.º | Caso de prueba | Entrada | Resultado esperado | Lógica productiva |
|---|---|---|---|---|
| 1 | Cálculo de stock disponible | Físico 10, reservado 3 | Disponible 7 | `Repuesto.stock_disponible` resta el reservado del físico. |
| 2 | Consumo con stock suficiente | Físico 10, reservado 3, consumo de 4 | Operación aceptada. Físico 6, reservado 3, disponible 3. | `registrar_uso` descuenta el físico y solicita guardar el uso. |
| 3 | Consumo con stock insuficiente | Físico 10, reservado 3, consumo de 8 | `ConflictoUso`. El stock conserva sus valores y no se guarda el consumo. | `registrar_uso` compara la cantidad con el disponible y protege las unidades reservadas. |
| 4 | Consumo de cero unidades | Cantidad 0 | `DatosInvalidos`. El stock conserva sus valores y no se guarda el consumo. | `registrar_uso` exige una cantidad de al menos 1. |
| 5 | Consumo con cantidad negativa | Cantidad −1 | `DatosInvalidos`. El stock conserva sus valores y no se guarda el consumo. | `registrar_uso` aplica el límite inferior a una cantidad negativa. |
| 6 | Repuesto incompatible con la máquina | Cantidad 1, repuesto sin asociación con la máquina | `DatosInvalidos`. El stock conserva sus valores y no se guarda el consumo. | `registrar_uso` consulta la asociación entre la máquina de la incidencia y el repuesto. |
| 7 | Disponible igual al umbral | Disponible 7, umbral 7 | Una alerta para el Encargado y solicitud de registro en el panel. | `generar_alerta_umbral` y `notificar_alerta_umbral` incluyen la igualdad. |
| 8 | Disponible inferior al umbral | Disponible 7, umbral 8 | Una alerta para el Encargado que informa ambos valores. | `generar_alerta_umbral` y `notificar_alerta_umbral` generan la alerta con el disponible por debajo del mínimo. |
| 9 | Disponible superior al umbral | Disponible 7, umbral 6 | Lista vacía, sin consulta de destinatarios ni registro de alertas. | `generar_alerta_umbral` y `notificar_alerta_umbral` descartan la alerta por encima del umbral. |
| 10 | Consumo de una reserva RN-10 | Preventivo en curso, reserva activa de 3, físico 10, reservado 3 | Físico 7, reservado 0, disponible 7 y reserva consumida. | `utilizar_reserva` descuenta ambos stocks, cambia el estado de la reserva y solicita registrar y notificar el consumo. |

## Ejecución

Desde la carpeta `backend`, con Python 3.12 y las dependencias instaladas con `uv sync --frozen`:

```bash
env -u DATABASE_URL PYTHON_DOTENV_DISABLED=1 uv run python -m pytest -v tests/unit/test_consumo_reservas.py
```

El comando unitario se ejecuta sin PostgreSQL, Docker, peticiones HTTP ni servicios externos. En PowerShell se puede reproducir con:

```powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
$env:PYTHON_DOTENV_DISABLED = '1'
uv run python -m pytest -v tests/unit/test_consumo_reservas.py
```

Para la suite completa, el siguiente ejemplo usa PostgreSQL 16 en un contenedor descartable, con un puerto dinámico local y los valores públicos de prueba de CI. Se ejecuta en Bash desde `backend`:

```bash
(
  set -e
  uv sync --frozen
  contenedor=$(docker run --rm -d --tmpfs /var/lib/postgresql/data \
    -p 127.0.0.1::5432 -e POSTGRES_DB=pharmaplant_test \
    -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres postgres:16-alpine)
  trap 'docker stop "$contenedor" >/dev/null' EXIT
  for intento in {1..30}; do
    if docker exec "$contenedor" pg_isready -q -h 127.0.0.1 -U postgres -d pharmaplant_test; then
      break
    fi
    sleep 1
  done
  docker exec "$contenedor" pg_isready -q -h 127.0.0.1 -U postgres -d pharmaplant_test
  enlace=$(docker port "$contenedor" 5432/tcp)
  export DATABASE_URL="postgresql+psycopg2://postgres:postgres@${enlace}/pharmaplant_test"
  export PYTHON_DOTENV_DISABLED=1
  export JWT_SECRET_KEY=pharmaplant-clave-exclusiva-para-tests-ci
  export JWT_ALGORITHM=HS256 JWT_EXPIRE_MINUTES=60
  export HCAPTCHA_SECRET=0x0000000000000000000000000000000000000000
  uv run alembic upgrade head
  uv run python -m pytest -v
)
```

Desde la raíz del repositorio:

```bash
git diff --check
```

## Resultados

Los diez casos se ejecutaron en conjunto y también por separado, en procesos independientes de pytest. La ejecución en Windows con Python 3.14.4, sin `DATABASE_URL` y con la carga de `.env` deshabilitada, dio `10 passed in 0.40s`.

La ejecución unitaria de la captura se realizó en Linux con Python 3.12.16, sin red y sin acceso a PostgreSQL.

```text
10 passed in 0.27s
```

- Tests ejecutados y aprobados: 10.
- Tests fallidos: 0.
- Porcentaje de aprobación: 100 %.

La suite completa se ejecutó en Linux con Python 3.12.16 y PostgreSQL 16 descartable, luego de instalar las dependencias con `uv sync --frozen` y aplicar todas las migraciones con `uv run alembic upgrade head`. El comando `uv run python -m pytest -v` del workflow de GitHub Actions descubrió y ejecutó los 92 casos previos y los diez nuevos.

```text
102 passed, 1 warning in 25.33s
```

La advertencia provino de la deprecación de `httpx` con `starlette.testclient` en las pruebas existentes. La compatibilidad con el job de backend se verificó localmente.

## Evidencias

- [Terminal de los diez tests de Luca, ejecución original](capturas/Test_unitarios_consumo_reservas.png).
- [Suite histórica del commit `353acf7`, 102 aprobados](capturas/Test_suite_completa_consumo_reservas.png).
- **11/12/2026, SHA funcional `f2628d9af70ef31f52a8bde8cdf4d089d4589d75`.** El módulo aislado dio **10 aprobados en 0,25 s**. [Captura conjunta de los 30 unitarios](capturas/Test_unitarios_30_final.png) · [Suite completa del código integrado](capturas/Test_suite_completa_final.png) · [CI del SHA funcional](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643).

## Conclusión

Los casos usan servicios y modelos existentes. Los tres módulos individuales están integrados en `backend/tests/unit/`. [Ficha de Constanza](test_unitarios_compras_recepcion.md) · [Ficha de Zoe](LD-05.md#pruebas-unitarias)
