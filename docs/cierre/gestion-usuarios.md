# Gestión de usuarios desde Gerencia

Verificación del 09/12/2026 en `feat/gestion-usuarios`, desde `37707908a8755b1467e95efe03ec001e85184010`. La administración de cuentas es una mejora adicional al alcance original y queda fuera de los hallazgos obligatorios de la devolución. Gerencia conserva los permisos de consulta del dominio. [Dominio](../dominio/dominio.md) · [Commit base](https://github.com/lucadiazg/TCI_S32_2026/commit/37707908a8755b1467e95efe03ec001e85184010)

## Funcionalidad

Desde **Estadísticas → Gestión de usuarios**, una cuenta de Gerencia puede consultar personal, buscar por legajo o nombre, filtrar por rol y estado, dar de alta cuentas, editar nombre y correo, cambiar el rol, restablecer la contraseña y activar o inhabilitar cuentas. La opción también aparece en el menú principal de Gerencia. El tablero mantiene su estructura.

El alta requiere un legajo de cinco dígitos, nombre, correo, rol existente y contraseña inicial. El legajo y el ID se conservan al editar. La contraseña debe contener algún carácter distinto de un espacio y admite hasta 128 caracteres. Se aplica el hash de `pwdlib` que usa el login. Los duplicados de legajo o correo devuelven `409`. El correo se compara sin distinguir mayúsculas de minúsculas.

| Método | Ruta | Resultado |
|---|---|---|
| GET | `/api/usuarios` | Lista ordenada por legajo. Acepta `q`, `rol` y `activo` |
| POST | `/api/usuarios` | Alta activa. HTTP `201` |
| PATCH | `/api/usuarios/{usuario_id}` | Edita los campos enviados de nombre, correo o rol |
| PATCH | `/api/usuarios/{usuario_id}/estado` | Habilita o inhabilita la cuenta |
| PATCH | `/api/usuarios/{usuario_id}/contrasena` | Actualiza el hash y revoca las sesiones existentes |

Las respuestas de cuenta exponen únicamente ID, legajo, nombre, correo, rol y estado. Los errores de validación indican el campo sin reflejar su valor. Un usuario inexistente devuelve `404`. Las acciones incompatibles con la protección de la cuenta propia devuelven `409`.

## Permisos y sesiones

| Sesión | Administración de usuarios | Escrituras del negocio |
|---|---|---|
| Gerencia activa | Listado, alta, edición, restablecimiento y estado | `403`. Estadísticas disponibles |
| Operario activo | `403` | Permisos actuales de Operario |
| Mantenimiento activo | `403` | Permisos actuales de Mantenimiento |
| Encargado activo | `403` | Permisos actuales de Encargado |
| Anónima, revocada o de una cuenta inactiva | `401` | `401` en rutas protegidas |

Cada petición autenticada consulta el usuario vigente en PostgreSQL. El JWT guarda la generación de sesión y el ID, y la autorización toma el rol de la base. Cambiar de rol modifica los permisos del JWT vigente en la siguiente petición. Inhabilitar una cuenta o restablecer su contraseña cambia su generación, de modo que los JWT anteriores permanecen revocados aunque la cuenta vuelva a habilitarse.

Las escrituras de usuarios se ejecutan en transacciones serializadas. Dentro de ese bloqueo se vuelve a verificar que el actor siga activo, conserve Gerencia y use una sesión vigente. Gerencia puede editar sus datos personales, pero su propia cuenta queda protegida contra la inhabilitación y pérdida de rol. Así se conserva al menos una Gerencia activa, incluso con dos solicitudes concurrentes. Inhabilitar conserva el registro de usuario y las claves externas del historial.

La migración `48a7c2e19f63` extiende el head anterior `6ff364ae9656` con `usuarios.version_sesion`. Las cuentas previas activas comienzan en cero y las inactivas en uno, para que sus sesiones antiguas sigan revocadas al habilitarlas. Los JWT previos a la migración se interpretan como versión cero. El seed y las credenciales demo se usan tal como estaban.

## Resultados del ensayo

Se usó Docker Compose con un proyecto y volúmenes separados, PostgreSQL 16.15 y FastAPI real. Los logins HTTP usaron las claves oficiales de prueba de hCaptcha y Chrome ejercitó el widget.

| Caso | Evidencia observada |
|---|---|
| Alta y credenciales nuevas | Alta `201` de legajo `47101`, login `200` y creación de incidencia como Operario |
| Duplicados y búsqueda | Legajo y correo duplicados `409`. Filtros por nombre, legajo, rol y estado ejercitados |
| Edición y cambio de rol | El mismo JWT pasó de recibir `403` en alta de reparación a obtener `201` como Mantenimiento. El ID siguió en `5` |
| Inhabilitación y reactivación | Login y JWT anterior devolvieron `401` con la cuenta inactiva. Tras habilitar, el login volvió a funcionar y el JWT anterior siguió en `401` |
| Restablecimiento | Contraseña anterior y JWT anterior rechazados. El login con la nueva contraseña funcionó |
| Prohibiciones | Todas las rutas de administración devolvieron `401` sin JWT y `403` para los otros tres roles, con el listado inicial intacto |
| Cuenta propia y concurrencia | Dos cambios propios devuelven `409`. La prueba paralela entre dos gerencias obtiene `200` y `403`, dejando una activa |
| Escrituras de negocio | Doce intentos de Gerencia, entre ellos reservas, maquinaria, incidencias, reparaciones, repuestos, compras, recepción y preventivos, devolvieron `403`. Estadísticas devolvió `200` |
| Seguridad de formularios | Los valores de contraseña del ensayo quedaron fuera de las respuestas y del log de FastAPI. El cuerpo inválido devolvió `422` saneado |
| Historia | PostgreSQL conservó el usuario `5` como autor de la incidencia `1` y del movimiento de stock `1`, vinculado a `reparacion:1` |
| Migración | Desde `6ff364ae9656` se conservaron ID, legajo, hash, estado y autor de incidente. Una cuenta activa recibió versión cero, y una inactiva, versión uno. Un JWT legado sin versión obtuvo `200` para una cuenta sin revocar |
| Navegador | En Chrome, Gerencia ingresó con hCaptcha, creó y editó el legajo `48202`, lo filtró, restableció su contraseña y confirmó la inhabilitación y la reactivación. Se verificó la redirección de Operario y el diseño a 390 px por emulación |

**Regresión.** Pytest sobre PostgreSQL aprobó 81 casos, incluidos 8 nuevos de gestión, con 0 fallidos. Build, lint y `git diff --check` aprobaron. Se mantienen los dos avisos de lint de incidencias, el aviso de tamaño de bundle y el aviso de deprecación de TestClient. [Pruebas automatizadas](../../backend/tests/test_gestion_usuarios.py)

- [Listado con búsqueda y filtros](capturas/gestion-usuarios-listado.png)
- [Confirmación de inhabilitación](capturas/gestion-usuarios-confirmacion.png)
- [Gestión de usuarios en vista móvil](capturas/gestion-usuarios-movil.png)

## Reproducir

1. En una copia de prueba, prepará `.env`, habilitá los datos demo y elegí puertos libres. Ejecutá `docker compose -p pharma-gestion-demo up --build -d --wait`. [Guía de arranque](../../README.md#ejecutar-pharmaplant-core)
2. Ingresá a Gerencia con `00004` y `Demo1234`, completá hCaptcha y abrí **Gestión de usuarios**. Creá un usuario con legajo libre, por ejemplo `48120`, y asignale Operario.
3. En otro perfil de navegador, iniciá sesión con el usuario nuevo. Desde Gerencia editá su nombre y cambialo a Mantenimiento. Confirmá el cambio. La API toma el rol nuevo inmediatamente. Si la navegación sigue mostrando el perfil anterior, recargá la interfaz.
4. Inhabilitá la cuenta y comprobá que se rechaza el acceso. Habilitala y volvé a iniciar sesión. Restablecé su contraseña y comprobá que solo la contraseña nueva permite obtener otra sesión.
5. Para ver el head desde el contenedor, ejecutá `docker compose -p pharma-gestion-demo exec backend uv run --no-sync alembic heads`. Para la suite creá `pharmaplant_test` en PostgreSQL descartable y configurá `DATABASE_URL` en tu terminal para apuntar a esa base. Desde `backend`, ejecutá `uv run alembic upgrade head` y `uv run python -m pytest -q`. Los casos de gestión se pueden ejecutar aparte con `uv run python -m pytest tests/test_gestion_usuarios.py -q`.

## Limitaciones y coordinación

La contraseña inicial o restablecida se entrega por el canal interno del equipo. La administración usa las cuentas de Gerencia ya provisionadas. El listado devuelve todos los resultados del filtro y mantiene el legajo fijo después del alta.

## Cierre del 11/12/2026

**Verificado como ampliación.** El commit [`5958989`](https://github.com/lucadiazg/TCI_S32_2026/commit/595898974860b6045503843d432328b35a467b2d) se integró por el [PR #78](https://github.com/lucadiazg/TCI_S32_2026/pull/78) y el [merge `aa5dee9`](https://github.com/lucadiazg/TCI_S32_2026/commit/aa5dee9dbe26a90092c974c86d35baaa89f28c48). El SHA funcional `f2628d9af70ef31f52a8bde8cdf4d089d4589d75` tiene un único head `48a7c2e19f63` y los ocho casos de gestión aprobaron dentro de la suite de 118. Las capturas y los 81 casos informados arriba conservan su contexto del 09/12. [CI del SHA funcional](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643) · [Suite final](capturas/Test_suite_completa_final.png)
