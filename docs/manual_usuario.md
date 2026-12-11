# PharmaPlant CORE · Manual de usuario

**Sistema de Gestión de Stock y Mantenimiento de Planta**

Universidad Tecnológica Nacional · Facultad Regional La Plata

Ingeniería en Sistemas de Información · Desarrollo de Software · Comisión S32

**Entrega final del 11 de diciembre de 2026** · Manual 1.0 · Edición del sistema del 11/12/2026, API 0.1.0

| Integrante | Legajo |
| --- | ---: |
| Luca Díaz Guevara | 33716 |
| María Constanza Nosetti | 33136 |
| Zoe Valentina Puebla | 33784 |

<a name="indice"></a>

## Índice

| Capítulo | Qué vas a encontrar |
| --- | --- |
| [1. Primeros pasos](#primeros-pasos) | Qué resuelve el sistema y por dónde empezar |
| [2. Instalar y verificar la demo](#instalacion) | Requisitos, configuración, arranque, datos iniciales y reinicio |
| [3. Ingresar y salir](#ingreso) | Credenciales, CAPTCHA, menú y sesiones |
| [4. Roles y permisos](#permisos) | Quién puede consultar, registrar, autorizar y administrar |
| [5. Operario](#operario) | Identificar la máquina, reportar una falla y conocer su resolución |
| [6. Mantenimiento](#mantenimiento) | Reparaciones, repuestos, faltantes y trabajos planificados |
| [7. Encargado](#encargado) | Maquinaria, existencias, compras, recepciones y reservas |
| [8. Gerencia](#gerencia) | Interpretar las estadísticas y administrar las cuentas |
| [9. Reglas de negocio](#reglas) | RN-01 a RN-10 con ejemplos de cantidades y destinatarios |
| [10. Recorridos de principio a fin](#recorridos) | Once prácticas con datos, resultados, figuras y alternativas |
| [11. Solución de problemas](#problemas) | Qué revisar ante un error y cómo retomar el trabajo |
| [12. Alcance y limitaciones](#alcance) | Identificación por etiqueta, avisos simulados y pendientes |
| [13. Glosario](#glosario) | Vocabulario de planta, inventario y compras |
| [14. Versión y evidencias](#version) | SHA funcional, evolución y documentación de respaldo |

<a name="primeros-pasos"></a>

## 1. Primeros pasos

PharmaPlant CORE relaciona lo que ocurre en las máquinas de una planta farmacéutica con las existencias de su almacén. Si aparece una pérdida en una bomba, el operario identifica el ejemplar y reporta la falla. El técnico encuentra el aviso, verifica qué sello sirve para esa bomba y en qué estante está. Cuando registra el cambio, el almacén ve cuántos sellos quedan para el turno siguiente. Gerencia puede seguir los resultados en su tablero.

El sistema atiende mantenimiento **correctivo**, a partir de una incidencia, y **preventivo**, a partir de un trabajo planificado. Vincula cada uso con su trabajo y permite reservar piezas antes de una parada. Compras reúne faltantes, previsiones y alertas. La recepción registra lo que efectivamente ingresó al almacén. Son operaciones diferentes: generar un pedido todavía no aumenta las existencias.

- **Si ya tenés una cuenta**, abrí la dirección que te dio el responsable de la instalación. Empezá por [ingresar](#ingreso) y seguí el capítulo de tu rol.
- **Si vas a evaluar la entrega**, prepará una [demo independiente](#instalacion). Para una primera práctica, reportá una incidencia como Operario, atendela como Mantenimiento y volvé al panel del Operario para ver la resolución. Los [recorridos](#recorridos) indican cuándo cambiar de cuenta.
- **Si trabajás desde un celular**, usá los mismos menús. Para leer etiquetas desde la cámara, el teléfono debe poder llegar tanto a la interfaz como a la API. Consultá [cámara y conexión](#problemas) si el navegador no ofrece permisos.

<a name="instalacion"></a>

## 2. Instalar y verificar la demo

### 2.1 Qué necesitás

Para usar una instalación existente alcanza con un navegador actual y acceso a la red de la planta. Para **alojar** la demo necesitás una computadora con Git, Docker Engine con Compose v2 (Docker Desktop en Windows), espacio para las imágenes y dos volúmenes persistentes. La computadora debe poder ejecutar simultáneamente PostgreSQL, la API, la interfaz y Prism. El proyecto no publica mínimos medidos de CPU, memoria o disco. La cámara es opcional para trabajar por código. La descarga inicial y la validación de hCaptcha requieren salida a Internet.

### 2.2 Preparar una instalación independiente

1. Abrí PowerShell o Bash en una carpeta de trabajo. Para obtener la entrega en una carpeta nueva, ejecutá lo siguiente. En una copia ya disponible, entrá a la raíz que contiene `docker-compose.yml`.

   ```sh
   git clone https://github.com/lucadiazg/TCI_S32_2026.git pharmaplant-demo
   cd pharmaplant-demo
   docker version
   docker compose version
   ```

2. Creá el archivo de configuración **solo si todavía no existe**. Estos comandos conservan una configuración previa.

   **PowerShell**

   ```powershell
   if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
   ```

   **Bash**

   ```bash
   if [ ! -e .env ]; then cp .env.example .env; fi
   ```

3. Abrí `.env` con tu editor. Completá las dos claves privadas con valores distintos generados para esta instalación. Para una demo nueva, dejá el par público de prueba de hCaptcha que viene en la plantilla y `PHARMAPLANT_SEED_DEMO=true`. Conservá las claves entre arranques.
4. Elegí un **nombre de proyecto exclusivo** y cuatro puertos libres. Los comandos de este capítulo usan `pharmaplant-demo`. Si ya existe un proyecto con ese nombre, elegí otro y usalo en todos los comandos. Si hay otra instalación funcionando, cambiá los cuatro puertos en el archivo de esta demo antes de iniciar. Docker identificará sus volúmenes por el nombre de proyecto. [Plantilla de entorno](../.env.example) · [Servicios y volúmenes](../docker-compose.yml)

| Variable en `.env` | Qué configurar |
| --- | --- |
| `POSTGRES_PASSWORD` | Contraseña privada de esta base. En una instalación existente se conserva la usada al inicializar PostgreSQL. |
| `JWT_SECRET_KEY` | Clave privada aleatoria de al menos 32 bytes para firmar las sesiones. |
| `HCAPTCHA_SECRET`, `VITE_HCAPTCHA_SITEKEY` | Par de validación del servidor y clave pública del widget. Para la demo usá ambos valores de prueba de la misma plantilla. |
| `PHARMAPLANT_SEED_DEMO` | La plantilla propone `true`. El valor por omisión de Compose es `false`. Activa la evaluación inicial de los datos de ejemplo. |
| `POSTGRES_PORT`, `BACKEND_PORT`, `FRONTEND_PORT`, `PRISM_PORT` | Puertos del equipo anfitrión. Por omisión son 5433, 8001, 5176 y 4010, respectivamente. |
| `VITE_API_URL`, `FRONTEND_ORIGIN` | Dirección de la API vista desde el navegador y origen exacto de la interfaz autorizado por la API. Vacías usan `localhost` con los puertos elegidos. Al acceder desde otro equipo deben corresponder a las direcciones que ese equipo puede abrir. |

Compose configura internamente la conexión a PostgreSQL, el directorio de fotografías, la firma HS256 y la duración de la sesión de 60 minutos. La demo es de desarrollo. Para un despliegue de producción se requieren credenciales propias, un par de hCaptcha válido para el dominio, HTTPS para interfaz y API y `PHARMAPLANT_SEED_DEMO=false` en una base preparada para ese entorno. Cambiar el indicador del seed conserva las cuentas y datos que ya existían.

### 2.3 Iniciar y reconocer un arranque correcto

1. Desde esa misma carpeta ejecutá los dos comandos. El primero construye e inicia en segundo plano. El segundo muestra los servicios y puertos publicados.

   ```sh
   docker compose -p pharmaplant-demo up --build -d --wait
   docker compose -p pharmaplant-demo ps
   ```

2. Esperá a que PostgreSQL y el backend estén saludables. El backend aplica `alembic upgrade head`, evalúa el seed y luego inicia FastAPI. La interfaz espera a que la API responda. Si el arranque falla, consultá los mensajes de los servicios.

   ```sh
   docker compose -p pharmaplant-demo logs --tail 50 backend postgres
   ```

3. Abrí las direcciones de la tabla en tu navegador. Si elegiste otros puertos, reemplazá los números por los que muestra `ps`.

| Servicio | Dirección predeterminada | Qué comprobar |
| --- | --- | --- |
| Interfaz | `http://localhost:5176` | Aparece el formulario de ingreso. |
| Estado de la API | `http://localhost:8001/api/health` | Devuelve `{"status":"ok"}`. |
| Documentación de la API | `http://localhost:8001/docs` | Swagger muestra las operaciones del backend. |
| PostgreSQL | `localhost:5433` | Servicio de base de datos. El usuario trabaja desde la interfaz web. |
| Prism | `http://localhost:4010` | Simulador del contrato de la etapa M2. La interfaz de Compose opera contra FastAPI y PostgreSQL. |

### 2.4 Qué datos vas a encontrar

En una demo nueva hay cuatro [cuentas](#ingreso), dos máquinas, un trabajo preventivo planificado para la bomba y una orden **DEMO-PC-01** pendiente de cuatro sellos (ID **1** en la base nueva). El stock reservado inicial es cero. Estas son las cantidades **antes de realizar operaciones**.

| Repuesto | Máquina compatible | Físico = disponible | Mínimo | Ubicación |
| --- | --- | ---: | ---: | --- |
| `DEMO-VAL-01` · Válvula dosificadora | Bomba dosificadora | 10 | 3 | `DEMO-A01` |
| `DEMO-SEL-01` · Sello sanitario | Bomba dosificadora y envasadora | 3 | 3 | `DEMO-A01` |
| `DEMO-FIL-01` · Cartucho filtrante | Envasadora | 12 | 2 | `DEMO-B01` |

La marca de carga del seed evita repetir la demo al reiniciar. Una base con datos de negocio conserva su contenido. Si solo contiene cuentas, el seed puede completar el catálogo preservando las cuentas existentes. En una demo que ya se utilizó, tomá los ID y las existencias que muestra la pantalla. [Seed de la entrega](../backend/seed.py) · [Evidencia del arranque](cierre/LD-01.md)

### 2.5 Detener, retomar y comprobar la persistencia

1. Para terminar la sesión de demostración, detené los contenedores de **ese proyecto**.

   ```sh
   docker compose -p pharmaplant-demo stop
   ```

2. Para retomar, volvé a la misma carpeta con el mismo `.env` y repetí `docker compose -p pharmaplant-demo up --build -d --wait`.
3. Ingresá y buscá el último pedido o la última incidencia anotada. Los volúmenes de PostgreSQL y fotografías conservan las operaciones, los adjuntos y las cuentas. Para repetir un ejercicio desde cero, usá otro nombre de proyecto y puertos libres.

<a name="ingreso"></a>

## 3. Ingresar y salir

1. Abrí la interfaz. En **Legajo**, escribí los cinco dígitos, incluidos los ceros iniciales. Ingresá la contraseña de esa cuenta.
2. Completá la casilla de hCaptcha y, si aparece un desafío, seguí lo que indica el widget. Esperá a que termine la comprobación.
3. Pulsá **Ingresar**. El **Menú principal** muestra el nombre y legajo de la sesión. Las tarjetas habilitadas abren las tareas de tu rol. Las grises indican acceso restringido. Si abriste la ficha desde un QR de máquina, el ingreso puede devolverte directamente a esa ficha.
4. En una pantalla de trabajo, usá **Menú principal** en la navegación para elegir otra tarea. Para cambiar de persona o de rol, pulsá **Cerrar sesión** en el encabezado e ingresá con la otra cuenta.

<a name="fig-ingreso"></a>

![Formulario de ingreso con legajo, contraseña y widget de hCaptcha](manual/capturas/01-ingreso.png)

*Figura 1. Formulario antes de ingresar. La leyenda roja de hCaptcha identifica el par de claves de prueba usado en esta demo.*

| Legajo demo | Rol | Contraseña de la demo |
| --- | --- | --- |
| `00001` | Operario | `Demo1234` |
| `00002` | Mantenimiento | `Demo1234` |
| `00003` | Encargado | `Demo1234` |
| `00004` | Gerencia | `Demo1234` |

Las cuatro cuentas se comprobaron con el formulario y el widget en una instalación nueva. Si ves **Legajo o contraseña incorrectos**, revisá el legajo completo, mayúsculas y minúsculas. Una cuenta inhabilitada también recibe un rechazo de ingreso. Gerencia puede verificar su estado. Si la aplicación pierde la sesión, recargá e ingresá de nuevo. Una sesión vencida o revocada deja de autorizar operaciones. Después de un restablecimiento hay que usar la contraseña nueva. [Problemas de acceso](#problemas)

<a name="permisos"></a>

## 4. Roles y permisos

El **Operario** informa lo que observa en la máquina. **Mantenimiento** interviene en la falla y ejecuta los trabajos. El **Encargado** decide qué incorporar al catálogo, qué comprar y cuándo dejar una reserva disponible. **Gerencia** consulta el estado de la planta y administra las cuentas. Sobre los registros del negocio conserva acceso de solo lectura.

La matriz distingue el control del servidor de los accesos que ofrece la aplicación. **Sí** indica operación disponible en pantalla. **API** indica permiso de consulta o escritura en el servidor sin pantalla propia para esa tarea en ese rol. **—** indica que el rol carece del permiso. Las notificaciones siempre corresponden al usuario conectado.

| Funcionalidad | Operario | Mantenimiento | Encargado | Gerencia |
| --- | --- | --- | --- | --- |
| Consultar máquinas, ficha, QR y repuestos compatibles | Sí, al reportar o abrir ficha | Sí | Sí | API |
| Consultar catálogo y ficha de repuesto, stock, ubicación y QR de repuesto | API¹ | Sí | Sí | API |
| Consultar incidencias, fotos e informe existente | API, propias | Sí | API | API |
| Consultar lista o detalle de reparaciones | API | Sí | API | API |
| Consultar trabajos preventivos, sus máquinas y reservas | — | Sí | Sí | — |
| Consultar lista de compras y solicitudes pendientes | — | — | Sí | — |
| Consultar pedido por ID y sus saldos | — | — | Sí | — |
| Consultar estadísticas de planta | — | — | — | Sí |
| Consultar cuentas, buscar y filtrar | — | — | — | Sí |
| Consultar avisos propios y marcar lectura | Sí | Sí | Sí | Sí |
| Reportar incidencia y adjuntar fotos | Sí | — | — | — |
| Iniciar reparación, guardar informe y cerrar | — | Sí | — | — |
| Registrar uso correctivo en reparación activa | — | Sí | API | — |
| Solicitar compra cuando la cantidad necesaria supera el disponible | — | Sí | Sí | — |
| Solicitar por previsión con stock suficiente | — | — | Sí | — |
| Generar pedido normal o urgente | — | — | Sí | — |
| Registrar recepción parcial o completa y ubicación | — | — | Sí | — |
| Dar de alta máquina, agregar asociaciones y crear repuesto asociado | — | — | Sí | — |
| Planificar un mantenimiento preventivo | — | — | Sí | — |
| Crear reserva para trabajo planificado | — | Sí | Sí | — |
| Autorizar liberación de reserva activa | — | — | Sí | — |
| Iniciar preventivo, utilizar su reserva y finalizarlo | — | Sí | — | — |
| Alta, edición, rol, restablecimiento y estado de cuentas | — | — | — | Sí |

¹ El Operario sí ve los repuestos **asociados a la máquina** desde su ficha o reporte. La ficha detallada del lector de repuestos y su botón de descarga pertenecen a las pantallas de uso y recepción. El servidor permite consultar reparaciones a cualquier cuenta autenticada. En cambio, para un Operario limita incidencias, fotos e informes a sus propios reportes.

**Gestión de usuarios** es una ampliación administrativa específica de Gerencia. Marcar un aviso como leído actualiza la bandeja personal. Ninguna de esas acciones habilita a Gerencia a recibir mercadería, operar reservas, generar pedidos o cerrar incidencias. [Rutas de la interfaz](../frontend/src/App.tsx) · [Controles del backend](../backend/app/controllers)

<a name="operario"></a>

## 5. Operario · De la máquina al reporte

### 5.1 Encontrar la máquina

1. En **Menú principal**, elegí **Incidencias**. En **Código de la máquina**, pulsá **Seleccionar máquina**. Escribí el código o parte del nombre en el buscador y elegí el resultado. En la demo podés buscar `DEMO-BOMBA`. Es necesario seleccionar la coincidencia para que el sistema identifique la máquina.
2. Si estás junto al ejemplar, podés optar por **Escanear QR** y permitir el acceso a la cámara. Encuadrá toda la etiqueta. Si usaste la cámara externa del teléfono y el QR abre una ficha web, iniciá sesión y pulsá **Reportar incidencia** desde esa ficha.
3. Contrastá el código, TAG, línea y área de **Máquina identificada** con el equipo que tenés delante. Dos bombas del mismo tipo pueden tener identificadores distintos. Si el ejemplar no coincide, volvé a seleccionar o escanear.

![Menú del Operario con la opción Incidencias disponible y otras tareas restringidas](manual/capturas/02-menu-operario.png)

*Figura 2. En el menú del Operario, Incidencias abre el formulario de reporte. Notificaciones aparece más abajo.*

<a name="fig-maquina-reportada"></a>

![Reporte de Operario con la bomba dosificadora identificada](manual/capturas/03-reporte-maquina.png)

*Figura 3. El código selecciona el ejemplar. El nombre, el TAG y la ubicación en planta permiten corroborarlo.*

### 5.2 Describir y enviar la incidencia

1. Si conocés las piezas afectadas, abrí **Seleccionar repuestos**, elegí las compatibles y pulsá **Confirmar selección**. También podés reportar sin indicar un repuesto. Esta selección orienta al técnico y conserva el stock.
2. En **¿Qué problema detectaste?**, describí qué observaste y en qué condición ocurrió. Por ejemplo, «Pérdida en el sello sanitario de la bomba durante el trasvase». Escribí entre 5 y 250 caracteres y elegí el **Turno de trabajo** correspondiente.
3. En **Seleccionar fotografías**, adjuntá hasta tres archivos JPG, PNG o WebP de hasta 5 MB cada uno. Podés revisar la selección y pulsar **Eliminar** sobre un archivo antes del envío. Las fotos son opcionales.
4. Revisá máquina, descripción y turno. Pulsá **Reportar incidencia** una vez. La confirmación indica el ID, la máquina, el turno, el estado, la cantidad de fotografías guardadas y la fecha. Anotá el ID para poder comunicarlo al técnico.

<a name="fig-reporte"></a>

![Confirmación del reporte con estado, identificador, descripción y una fotografía guardada](manual/capturas/04-reporte-confirmado.png)

*Figura 4. La confirmación acredita el alta del reporte. La fotografía utilizada en la demo era una etiqueta de prueba.*

### 5.3 Seguir el reporte

Al cerrar la reparación, el sistema envía un aviso al operario que reportó la falla. Abrí **Notificaciones**, elegí **Todas** o **No leídas** y buscá la referencia a la incidencia. **Marcar como leída** cambia el estado de ese aviso. **Marcar todas como leídas** lo hace para tu bandeja. La interfaz del Operario ofrece la confirmación y estos avisos. La consulta técnica de incidencias propias, fotos e informe también está protegida por la identidad del reportante.

<a name="fig-aviso-operario"></a>

![Notificación del Operario con el informe y la referencia de la incidencia](manual/capturas/08-aviso-operario.png)

*Figura 5. El Operario que hizo el reporte puede leer el resultado en su propia bandeja.*

<a name="mantenimiento"></a>

## 6. Mantenimiento · Reparar y ejecutar trabajos programados

Desde el menú, **Incidencias** abre la gestión de reportes y **Repuestos** abre el registro de uso. **Maquinaria** permite consultar fichas y compatibilidades. **Compras**, **Reservas**, **Mantenimientos preventivos** y **Notificaciones** completan las tareas del perfil.

### 6.1 Tomar una incidencia y abrir una reparación

1. Entrá en **Incidencias**. En **Buscar incidencias** escribí el código, máquina, repuesto, parte de la descripción, turno o estado. **Limpiar** recupera el listado.
2. Abrí los datos de la tarjeta correspondiente. Si hay adjuntos, **Ver fotografías** los carga y **Ampliar imagen** permite examinarlos. El repuesto que señaló el Operario es una observación inicial.
3. Cuando tomes el trabajo, pulsá **Iniciar reparación** sobre una incidencia **Reportada**. El estado pasa a **En reparación** y se crea la reparación vinculada. Usá su ID al cargar piezas. Si otro técnico ya la inició, consultá el estado actualizado antes de actuar.

<a name="identificar"></a>

### 6.2 Identificar un repuesto y leer su ficha

1. Entrá en **Repuestos**. Si vas a registrar un cambio, elegí primero la reparación en **Seleccionar reparación**. También podés consultar una etiqueta para conocer el stock.
2. Elegí un método. **Escanear etiqueta** lee en vivo un QR o un código de barras Code 128. **Tomar foto** solicita una imagen desde el dispositivo. **Cargar imagen** abre un archivo JPG, PNG o WebP. La foto debe mostrar la **etiqueta completa y enfocada**, con márgenes visibles. La cámara ofrecida por **Tomar foto** depende del dispositivo y del navegador.
3. Para ingreso manual, escribí por ejemplo `DEMO-SEL-01` en **Código del repuesto** y pulsá **Validar repuesto**. Cuando hay selector de catálogo, también podés buscar por código o por nombre. Una lectura de imagen correcta consulta la ficha automáticamente.
4. Leé nombre y código, **Stock disponible**, **Stock físico**, **Stock reservado**, **Umbral mínimo**, **Ubicación** y **Máquinas compatibles**. **Descargar QR** guarda la etiqueta del repuesto en PNG. El QR de una máquina conduce a la ficha del ejemplar. Para una pieza, usá su propia etiqueta.

<a name="fig-repuesto"></a>

![Ficha del sello sanitario con cantidades, ubicación y lista de máquinas compatibles](manual/capturas/05-ficha-repuesto.png)

*Figura 6. Sello sanitario encontrado a partir de una etiqueta Code 128. Sirve tanto para la bomba como para la envasadora.*

### 6.3 Registrar el uso y resolver la falla

1. En **Repuestos**, corroborá la reparación activa, la máquina y la ficha de la pieza. En **Cantidad de unidades**, escribí un entero positivo o ajustalo con los botones. El máximo permitido es el disponible en ese momento.
2. Leé el resumen de la reparación y pulsá **Registrar uso**. El comprobante indica el código, la cantidad y el stock resultante. Si se alcanza el mínimo, aparece la alerta. El descuento se produce al confirmar el uso.
3. Si falta material, entrá a **Compras**, seleccioná y validá el repuesto. Indicá en **Cantidad solicitada** la cantidad necesaria y en **Motivo** el trabajo que la requiere. Pulsá **Registrar solicitud de compra**. Para Mantenimiento la cantidad solicitada debe superar el disponible. El Encargado transformará la solicitud pendiente en pedido.
4. Cuando el trabajo esté terminado, volvé a **Incidencias**. En la tarjeta **En reparación**, completá **Informe de resolución** con cinco caracteres como mínimo. Describí lo que hiciste y el resultado de la comprobación. Pulsá **Finalizar reparación**.
5. Comprobá el estado **Resuelta** y pulsá **Ver informe de resolución** para recuperar el texto guardado. El cierre también cierra la reparación. Los usos posteriores se rechazan.

<a name="fig-uso"></a>

![Comprobante de uso de un sello y stock restante en la reparación](manual/capturas/06-uso-confirmado.png)

*Figura 7. Un sello usado en la reparación dejó dos en stock. El mínimo de tres explica la alerta.*

<a name="fig-informe"></a>

![Tarjeta de la incidencia resuelta con su informe de resolución](manual/capturas/07-informe.png)

*Figura 8. La tarjeta conserva máquina, descripción y resolución de la intervención.*

### 6.4 Reservar, utilizar y finalizar un preventivo

1. Abrí **Mantenimientos preventivos**, seleccioná el trabajo por ID, máquina y fecha. Mientras esté **Planificado**, **Reservar repuesto** abre la reserva de ese trabajo. También podés entrar por **Reservas** y seleccionar el preventivo.
2. Elegí un repuesto compatible, pulsá **Validar repuesto** e ingresá **Cantidad a reservar** y **Motivo**. Pulsá **Registrar reserva**. La reserva activa protege esas unidades para el trabajo indicado.
3. Al comenzar la intervención, seleccioná el plan y pulsá **Iniciar mantenimiento**. En **Reservas del mantenimiento**, elegí la reserva activa, pulsá **Utilizar reserva**, revisá código y cantidad y pulsá **Confirmar consumo total**.
4. Conservá el número de movimiento del comprobante. La reserva queda **consumida**. Repetí la operación para cada reserva efectivamente utilizada. Si alguna ya no se necesita, pedí al Encargado que evalúe su liberación.
5. Cuando el plan en curso quede sin reservas activas, pulsá **Finalizar mantenimiento**. Si el botón sigue deshabilitado, usá **Actualizar** y revisá todas las reservas del detalle.

<a name="fig-reserva"></a>

![Reserva registrada con cantidad y existencias actualizadas](manual/capturas/10-reserva.png)

*Figura 9. La reserva de tres válvulas aparta unidades del disponible sin retirarlas físicamente.*

<a name="fig-consumo-reserva"></a>

![Comprobante de consumo preventivo con número de movimiento y saldos 7, 0 y 7](manual/capturas/11-consumo-reserva.png)

*Figura 10. Comprobante del uso preventivo de las tres válvulas. El disponible sigue en siete.*

Los avisos de nuevas incidencias y de liberaciones que afectan planes se consultan en **Notificaciones**. El cuadro de [destinatarios](#avisos) indica quién recibe los demás eventos.

<a name="encargado"></a>

## 7. Encargado · Organizar el almacén y la planta

El menú habilita **Carga de stock**, **Compras**, **Reservas**, **Mantenimientos preventivos**, **Maquinaria** y **Notificaciones**. Para conocer existencias partiendo de una máquina, entrá por **Maquinaria**. Para una orden que llega al depósito, empezá por **Carga de stock**.

### 7.1 Alta de máquina, repuestos y etiquetas

1. En **Maquinaria**, abrí **Gestionar máquinas** y elegí **Registrar máquina**. Indicá **Código**, **TAG del ejemplar**, **Nombre** y **Tipo**. Podés completar línea, área y estado para ayudar a identificarla. El código comienza con una letra o un número y admite letras, números, guiones y guiones bajos.
2. En **Repuestos existentes**, buscá los códigos compatibles, marcá los que correspondan y confirmá la selección. En **Repuestos nuevos**, ingresá código, nombre, descripción opcional y stock mínimo entero igual o mayor que cero. Pulsá **+ Agregar repuesto nuevo** para incluirlo en la lista. Podés quitarlo antes de guardar.
3. Pulsá el botón **Registrar máquina** al pie del formulario. Abrí su ficha, cotejá TAG y compatibilidades y usá **Descargar QR** para guardar la etiqueta del ejemplar. Los repuestos nuevos asociados nacen con físico y reservado en cero. Un alta de catálogo no equivale a una recepción.
4. Para sumar piezas después, elegí **Gestionar asociaciones**, seleccioná una máquina, revisá **Repuestos ya asociados**, agregá las piezas y pulsá **Guardar asociaciones**. La operación conserva las asociaciones guardadas. La pantalla permite ampliar compatibilidades y crear repuestos en ese contexto. No ofrece eliminación de asociaciones previas ni un editor general de existencias.

<a name="fig-ficha-maquina"></a>

![Ficha de una bomba recién creada con su QR y los repuestos asociados](manual/capturas/16-ficha-maquina.png)

*Figura 11. Ficha del ejemplar MAN-BOMBA-02 tras asociar un sello existente y dar de alta una junta.*

### 7.2 De una alerta o previsión a un pedido

1. En **Compras**, revisá **Solicitudes y alertas de stock**. La lista reúne los repuestos en o por debajo del mínimo y los que tienen solicitudes pendientes. La casilla **Mostrar solo repuestos en umbral o por debajo** oculta las previsiones que tienen suficiente stock. Desmarcala para verlas.
2. Si la pieza necesita reposición, asegurate de tener una solicitud pendiente. Para crearla abrí **Agregar solicitud por previsión**, seleccioná y validá el repuesto, indicá cantidad y motivo, y pulsá **Registrar solicitud de compra**. Podés hacerlo aunque el disponible alcance. Anotá el número de solicitud.
3. Marcá una o varias solicitudes pendientes. Elegí **Urgencia** (**Normal** o **Urgente**) y pulsá **Generar pedido de compra**. Una alerta sola no genera un pedido. El sistema agrupa por repuesto las cantidades seleccionadas y vincula las solicitudes al pedido.
4. Anotá **el ID numérico del pedido** que figura en el comprobante y su código de referencia. El ID es el dato que vas a buscar al recibir. Los Encargados de todos los turnos y Gerencia reciben un aviso con la urgencia. Si falló la actualización de la lista después de crear un pedido, usá **Reintentar consulta** y verificá el comprobante antes de generar otro.

<a name="fig-prevision"></a>

![Confirmación de la solicitud de dos cartuchos filtrantes por previsión](manual/capturas/12-prevision.png)

*Figura 12. El Encargado pidió dos cartuchos para una parada futura con stock suficiente.*

### 7.3 Recepción parcial o completa y ubicación

1. Entrá en **Carga de stock**. En **ID de orden de compra**, escribí el número y pulsá **Buscar orden**. En una demo nueva el ID `1` corresponde a `DEMO-PC-01`.
2. En **Identificación del repuesto**, seleccioná un repuesto del pedido o leé su etiqueta. Si escribís el código, pulsá **Validar repuesto**. Compará las cantidades solicitadas, ya recibidas y **Pendientes**.
3. En **Cantidad recibida**, indicá las unidades efectivamente entregadas. Completá **Código de ubicación**, por ejemplo `DEMO-A01`, y pulsá **Confirmar recepción**. Si el código de ubicación es nuevo, el sistema registra esa ubicación. Revisá la escritura antes de confirmar.
4. Verificá el mensaje de recepción y el nuevo saldo. Si faltan unidades en alguna línea, el pedido sigue **pendiente**. Cuando todas llegan a su cantidad solicitada, pasa a **completado**. Para una segunda entrega, buscá la misma orden. La ficha del repuesto muestra la ubicación registrada en la recepción más reciente.

<a name="fig-recepcion"></a>

![Confirmación de la entrada parcial de dos unidades en la orden de demostración](manual/capturas/13-recepcion.png)

*Figura 13. El Encargado registró dos sellos contra el pedido inicial. Una segunda recepción puede completar la orden.*

### 7.4 Planificar, reservar y autorizar la liberación

1. En **Mantenimientos preventivos**, completá **Planificar mantenimiento** con máquina, **Fecha programada** y **Descripción**. Pulsá **Planificar** y seleccioná el trabajo de la lista para verificarlo.
2. Desde el detalle, usá **Reservar repuesto**. Elegí la pieza compatible, validala, completá cantidad y motivo y confirmá con **Registrar reserva**. Mantenimiento también puede reservar para un plan en estado planificado.
3. Si hace falta usar esas unidades para otro trabajo, revisá primero la máquina, la fecha y el motivo de la reserva. Desde el detalle del preventivo, pulsá **Liberar reserva** y **Confirmar liberación**. Al crear una reserva también está disponible **Liberar esta reserva** en el comprobante del Encargado.
4. Comprobá el estado **liberada**. Aumenta el disponible sin modificar el físico. El aviso identifica la reserva y el plan afectado para que se pueda revisar el abastecimiento. El inicio, el uso de la reserva y la finalización del trabajo quedan a cargo de Mantenimiento.

<a name="fig-planificar"></a>

![Formulario de planificación con la bomba, fecha y descripción del trabajo](manual/capturas/09-planificar.png)

*Figura 14. La máquina y la finalidad de la intervención permiten seleccionar luego los repuestos correctos.*

### 7.5 Consultar trazabilidad

Guardá el ID y el código de cada pedido, el código del repuesto, la ubicación y el ID de reparación o de preventivo. Podés volver a consultar el pedido por ID, las compatibilidades en la ficha, las reservas en el detalle del preventivo y los avisos en **Notificaciones**. El sistema conserva movimientos, cantidades y responsables de las operaciones. La interfaz carece de una pantalla única que liste todo el historial de movimientos de una pieza. El [ejemplo de trazabilidad](#reglas) indica cómo relacionar las referencias.

<a name="gerencia"></a>

## 8. Gerencia · Interpretar el tablero y administrar usuarios

### 8.1 Estadísticas de la planta

1. En **Menú principal**, abrí **Estadísticas**. La vista inicial presenta el total histórico y el estado actual de inventario.
2. Elegí **Desde** y **Hasta** y pulsá **Aplicar filtro**. Completá ambas fechas en orden cronológico. **Ver total** quita el período. Si falla la carga, pulsá **Volver a consultar**.
3. Leé los indicadores con el criterio de la tabla. Para stock y compras, Gerencia recibe cifras agregadas y avisos. El detalle por ID de la orden se consulta con Encargado.
4. Bajá a **Evolución de incidencias** para comparar las reportadas y cerradas. Con fechas, la agrupación es diaria hasta 31 días, semanal de 32 a 91 y mensual para intervalos mayores. Sin filtro es mensual. **Incidencias reportadas por turno** muestra cuántas se informaron en mañana, tarde y noche.

| Indicador | Cómo leerlo |
| --- | --- |
| Incidencias abiertas | Reportes que siguen reportados o en reparación. Con período se considera su fecha de reporte. |
| Incidencias cerradas | Incidencias resueltas por fecha de cierre. Un reporte antiguo puede cerrarse dentro del período. |
| Repuestos bajo umbral | Cantidad **actual** de códigos con disponible menor o igual al mínimo. |
| Reservas activas | Número **actual** de reservas activas. Ambos indicadores de inventario conservan ese criterio al filtrar fechas. |
| Pedidos pendientes | Pedidos aún pendientes por fecha de creación. Un pedido parcialmente recibido sigue pendiente. |
| Pedidos completados | Pedidos completados por fecha de la última recepción. |
| Unidades consumidas | Suma de cantidades de los registros de uso por fecha, en unidades de repuesto. |

<a name="fig-estadisticas"></a>

![Tablero de Gerencia con período aplicado y tarjetas de indicadores](manual/capturas/17-estadisticas.png)

*Figura 15. El período figura debajo del filtro. Los repuestos bajo umbral y las reservas activas reflejan el inventario actual.*

![Gráfico real de evolución diaria de incidencias reportadas y cerradas](manual/capturas/18-evolucion.png)

*Figura 16. Ambas series pueden coincidir cuando una incidencia se reporta y se resuelve en el mismo día.*

### 8.2 Gestión de usuarios

1. Abrí **Gestión de usuarios**. Podés combinar **Legajo o nombre**, **Rol** y **Estado**. Pulsá **Buscar** para aplicar los filtros. Para volver a todos, vaciá la búsqueda, elegí todos los roles y estados y pulsá **Buscar**.
2. Para incorporar a alguien, pulsá **Nuevo usuario**. Completá legajo de cinco dígitos, nombre y apellido, correo, rol, contraseña inicial y su repetición. Elegí **Crear usuario**. Comprobá que su fila figure **Activo**. El legajo y el correo deben estar disponibles.
3. Para cambiar nombre, correo o rol, elegí **Editar** en la fila. Al cambiar de rol aparece una casilla de confirmación. Marcala y pulsá **Guardar cambios**. El legajo identifica la cuenta durante toda su vida. El servidor aplica los permisos actuales en la siguiente petición. Si aún se ve el menú anterior, recargá la interfaz.
4. Si la persona olvidó su clave, elegí **Restablecer contraseña**, escribí la nueva dos veces y confirmá. Todas las sesiones anteriores de esa cuenta se revocan. Si restablecés tu propia contraseña, volvé a ingresar con la nueva.
5. Para suspender el acceso, elegí **Inhabilitar**, verificá legajo y nombre en la confirmación y pulsá **Inhabilitar cuenta**. Se conserva el historial y se cierran las sesiones de esa persona. **Habilitar** y **Habilitar cuenta** permiten un nuevo ingreso. Una sesión previa a la inhabilitación continúa revocada.
6. Tu propia fila está identificada como **Tu cuenta**. Podés actualizar tus datos personales. El sistema protege tu rol y tu estado activo, incluso ante cambios simultáneos, para conservar una Gerencia habilitada.

<a name="fig-alta-usuario"></a>

![Alta de un empleado ficticio, con legajo, correo de demo y rol de Mantenimiento](manual/capturas/14-alta-usuario.png)

*Figura 17. El legajo mantiene sus ceros iniciales. La captura se tomó antes de introducir la contraseña.*

<a name="fig-inhabilitar"></a>

![Diálogo de confirmación para inhabilitar una cuenta ficticia](manual/capturas/15-inhabilitar.png)

*Figura 18. La confirmación identifica a quién se suspenderá e indica qué sucede con su acceso e historial.*

### 8.3 Consultar avisos de compra

Abrí **Notificaciones**. La tarjeta indica categoría, asunto, fecha, referencia y estado de lectura. Los pedidos urgentes tienen un distintivo propio. El aviso normal también identifica su prioridad. Usá **No leídas** para preparar el seguimiento y **Marcar como leída** después de revisar cada referencia.

<a name="fig-notificaciones"></a>

![Bandeja de Gerencia con avisos de compra de la demostración](manual/capturas/19-notificaciones.png)

*Figura 19. El panel permite seguir la urgencia y la referencia de un pedido sin conceder permisos de compra a Gerencia.*

<a name="reglas"></a>

## 9. Reglas de negocio y ejemplos

Leé las cantidades en este orden: **físico / reservado / disponible**. El disponible se calcula como **físico menos reservado**. Es la cantidad libre para un uso nuevo en ese momento. El mínimo es un punto de reposición, no una cantidad bloqueada.

| Regla | Cómo se aplica en planta |
| --- | --- |
| **RN-01 · Descuento por uso** | Con 10 unidades físicas y 3 reservadas, se pueden usar 2 libres en una reparación compatible. El saldo pasa de 10/3/7 a 8/3/5. Pedir 8 antes de ese uso supera las 7 libres y se rechaza. Un filtro de envasadora también se rechaza si la reparación es de la bomba, aunque sobren filtros. |
| **RN-02 · Umbral** | Con físico 10 y mínimo 3, reservar 6 deja 4 disponibles, por encima del mínimo. Reservar 7 desde el mismo punto inicial deja 3 y activa la alerta. Reservar 8 deja 2 y también la activa. Son tres escenarios independientes. Compras incluye el código mientras el disponible sea menor o igual al mínimo. |
| **RN-03 · Faltante y compra** | Si se necesitan 5 sellos y quedan 2 disponibles, Mantenimiento puede solicitar 5 e indicar el motivo. El Encargado selecciona la solicitud pendiente para crear un pedido. La solicitud por previsión también está disponible para Encargado cuando el stock alcanza. |
| **RN-04 · Urgencia del pedido** | El Encargado elige Normal para una reposición programada o Urgente para una intervención que no puede esperar. Ambas se comunican a los Encargados de todos los turnos y a Gerencia con la urgencia elegida. |
| **RN-05 · Reserva protegida** | Tres válvulas reservadas para un preventivo siguen en el estante, pero no están disponibles para otra reparación. Si cambia la prioridad, un Encargado puede liberar la reserva. El reservado baja en 3 y el disponible sube en 3. El físico se conserva y se avisa del impacto sobre lo planificado. |
| **RN-06 · Trazabilidad interna** | Para un sello, partí del ID de pedido y su línea, identificá la recepción y ubicación y relacioná el mismo código con el uso en una reparación. Los registros guardan cantidades, referencias y responsables. Permiten reconstruir la historia **por código**, sin identificar qué unidad física individual de una partida se instaló. |
| **RN-07 · Nueva maquinaria** | Al registrar una bomba se puede incluir un sello existente y una junta nueva. Su ficha muestra la lista de repuestos a mantener y el QR del ejemplar. La junta parte de cero hasta que se reciba stock. |
| **RN-08 · Recepción de compra** | Con 4 sellos pedidos, recibir 2 suma 2 al físico y registra el estante. El pedido sigue pendiente de 2. Recibir los 2 restantes completa el pedido si todas las líneas están cubiertas. El sistema rechaza recibir 3 cuando solo faltan 2. La pantalla y la autorización de recepción corresponden al Encargado. |
| **RN-09 · Notificación** | Al reportar una falla se crea un aviso. Al cerrar la intervención queda un informe para el reportante y los Encargados. Los eventos implementados se simulan y los avisos se guardan en los paneles de sus destinatarios. |
| **RN-10 · Consumo de reserva** | Al ejecutar el preventivo, **Confirmar consumo total** descuenta la cantidad del físico y del reservado en una sola operación. Registra un uso y un movimiento y deja la reserva consumida. Un segundo intento sobre esa reserva se rechaza. |

**Por qué el disponible sigue en siete en RN-10**

| Momento | Físico | Reservado | Disponible |
| --- | ---: | ---: | ---: |
| Antes de apartar las válvulas | 10 | 0 | 10 |
| Antes de utilizar la reserva de tres | **10** | **3** | **7** |
| Después de utilizar la reserva | **7** | **0** | **7** |

Las tres válvulas ya habían dejado de estar disponibles cuando se reservaron. Al instalarlas, salen de la estantería y se cancela su compromiso. Por eso **7 − 0 = 7**. Registrarlas además como uso correctivo descontaría otras tres por un único trabajo. [Comprobante real del preventivo](#fig-consumo-reserva)

<a name="avisos"></a>

### 9.1 Quién recibe cada aviso

| Evento | Destinatarios del panel |
| --- | --- |
| Nueva incidencia | Mantenimiento y Encargado |
| Cambio de parte correctivo o preventivo | Encargado |
| Solicitud de compra creada | Encargado y Gerencia |
| Pedido normal o urgente | Encargados de todos los turnos y Gerencia |
| Alerta de umbral mínimo | Encargado |
| Liberación de reserva | Mantenimiento, Encargado y Gerencia |
| Informe de resolución | Operario reportante y Encargado |

Una confirmación en pantalla acredita el registro. Cuando la operación se guardó y hubo un problema al preparar el aviso, revisá su ID y su estado antes de repetirla. [Reglas del dominio](dominio/dominio.md) · [Evidencias de notificaciones y compras](cierre/LD-04.md)

<a name="recorridos"></a>

## 10. Recorridos de principio a fin

Los números de los tres casos principales siguen los diagramas de M1: **CU-01** uso, **CU-02** reporte y **CU-03** recepción. Los recorridos siguientes permiten practicarlos por separado o encadenarlos. Usá una cuenta por rol y anotá los ID que te devuelve tu propia demo. [Casos y diagramas de M1](m1/documentacion-funcional.md)

| Para practicar | Recorrido |
| --- | --- |
| El trabajo correctivo | [CU-02 · Reportar](#cu02) → [CU-01 · Consumir](#cu01) → [Resolver y notificar](#caso-resolver) |
| El aprovisionamiento | [Comprar por previsión](#caso-prevision) → [Recibir la compra nueva](#caso-recibir-compra), o [CU-03 · Recibir la orden inicial](#cu03) |
| La parada programada | [Planificar y ejecutar](#caso-preventivo) → [Reservar y consumir](#caso-reserva) |
| Preparar el equipo y al personal | [Alta de máquina](#caso-maquina) · [Leer una etiqueta](#caso-etiqueta) · [Alta de empleado](#caso-usuario) |

<a name="cu01"></a>

### 10.1 CU-01 · Registrar uso de repuesto

**Objetivo y rol.** Mantenimiento registra la pieza efectivamente usada en una reparación. **Antes de empezar**, debe existir una incidencia de la bomba en reparación. Necesitás el ID de la reparación, `DEMO-SEL-01` y una unidad libre. Podés preparar la incidencia con [CU-02](#cu02).

1. En **Incidencias**, si aparece **Reportada**, pulsá **Iniciar reparación**. En **Repuestos**, seleccioná la reparación asociada a esa incidencia.
2. Escribí `DEMO-SEL-01` y pulsá **Validar repuesto**, o cargá la etiqueta. Comprobá la compatibilidad con `DEMO-BOMBA`.
3. Ingresá **1** y pulsá **Registrar uso**. Leé el stock resultante y cualquier alerta.

**Resultado esperado.** Con los tres sellos iniciales sin reservas, quedan dos físicos y dos disponibles. El uso queda asociado a la reparación. **Si falla**, comprobá que siga activa y que la pieza corresponda a la máquina. Ante un faltante, registrá una solicitud en Compras. [Figura 6 · Ficha](#fig-repuesto) · [Figura 7 · Comprobante](#fig-uso)

<a name="cu02"></a>

### 10.2 CU-02 · Reportar incidencia

**Objetivo y rol.** El Operario deja constancia de una falla en el ejemplar correcto. **Antes de empezar**, identificá el equipo registrado y conocé el turno. Usá `DEMO-BOMBA`, turno tarde y una descripción concreta. Podés adjuntar una fotografía.

1. En **Incidencias**, escaneá el QR o buscá y seleccioná `DEMO-BOMBA`. Corroborá el TAG.
2. Describí la pérdida observada, elegí **Tarde** y, si corresponde, seleccioná el sello afectado y adjuntá la foto.
3. Pulsá **Reportar incidencia**, anotá el ID y comprobá el número de fotos guardadas.

**Resultado esperado.** El reporte queda en estado **reportada** y Mantenimiento puede encontrarlo. **Si falla**, revisá que se haya identificado la máquina, que la descripción tenga al menos cinco caracteres y que cada imagen cumpla el tamaño y formato admitidos. El buscador permite completar el recorrido sin cámara. [Figura 3 · Identificación](#fig-maquina-reportada) · [Figura 4 · Alta](#fig-reporte)

<a name="cu03"></a>

### 10.3 CU-03 · Registrar stock recibido

**Objetivo y rol.** El Encargado registra una entrega en su ubicación. **Antes de empezar**, debe haber una orden con saldo pendiente. En la demo inicial usá ID `1`, sello `DEMO-SEL-01`, cantidad `2` y estante `DEMO-A01`.

1. En **Carga de stock**, buscá la orden 1. Validá el sello y comprobá que haya al menos dos pendientes.
2. Completá cantidad y ubicación y pulsá **Confirmar recepción**.
3. Volvé a buscar la orden y verificá el saldo de la línea y el estado general.

**Resultado esperado.** En una demo intacta el físico pasa de 3 a 5 y la orden sigue pendiente de 2. Si antes hiciste CU-01 con un sello, pasa de 2 a 4. **Si falla**, comprobá el ID numérico, que el código pertenezca al pedido y que la cantidad no supere el saldo. [Figura 13 · Confirmación parcial](#fig-recepcion)

<a name="caso-resolver"></a>

### 10.4 Desde la incidencia hasta su resolución

**Objetivo y roles.** Operario y Mantenimiento documentan el problema, la intervención y su comunicación. **Antes de empezar**, la bomba debe existir. Prepará la descripción, el turno, una foto opcional y el texto que explicará la solución.

1. Como Operario, completá [CU-02](#cu02), anotá el ID y cerrá sesión.
2. Como Mantenimiento, buscá el reporte, consultá los adjuntos e iniciá la reparación. Si reemplazaste el sello, registrá una unidad siguiendo [CU-01](#cu01).
3. En **Incidencias**, escribí «Se sustituyó un sello sanitario y se verificó la estanqueidad de la bomba» en **Informe de resolución**. Pulsá **Finalizar reparación** y abrí el informe guardado.
4. Ingresá con el Operario que lo reportó. En **Notificaciones**, comprobá la referencia y marcá el aviso como leído.

**Resultado esperado.** La incidencia está resuelta, la reparación está cerrada y el reportante puede leer la solución. **Si falta el aviso**, revisá el ID, la cuenta y el filtro **Todas**. Si falta el botón de cierre, comprobá si la reparación llegó a iniciarse o ya fue cerrada. [Figura 8 · Resolución](#fig-informe) · [Figura 5 · Bandeja del reportante](#fig-aviso-operario)

<a name="caso-preventivo"></a>

### 10.5 Planificar y ejecutar un mantenimiento preventivo

**Objetivo y roles.** El Encargado programa una intervención y Mantenimiento la ejecuta. **Antes de empezar**, identificá la máquina, fecha y objetivo, por ejemplo `DEMO-BOMBA`, 16/12/2026 y «Revisión programada de válvulas».

1. Como Encargado, en **Mantenimientos preventivos**, seleccioná la bomba, completá fecha y descripción y pulsá **Planificar**. Anotá el ID del trabajo.
2. Si el trabajo requiere material, reservá las piezas **mientras esté planificado** siguiendo [el recorrido de reserva](#caso-reserva).
3. Como Mantenimiento, seleccioná el mismo ID, pulsá **Iniciar mantenimiento** y consultá sus reservas. Consumí las utilizadas o solicitá liberar las sobrantes.
4. Pulsá **Finalizar mantenimiento** y revisá el estado del plan.

**Resultado esperado.** El trabajo pasa de planificado a en curso y luego a finalizado. **Si no se puede finalizar**, revisá si queda una reserva activa. El Encargado puede liberarla si corresponde. [Figura 14 · Planificación](#fig-planificar) · [Figura 10 · Comprobante de material](#fig-consumo-reserva)

<a name="caso-reserva"></a>

### 10.6 Reservar tres válvulas y consumirlas

**Objetivo y roles.** Mantenimiento o Encargado aparta material. Mantenimiento confirma el uso real. **Antes de empezar**, elegí un preventivo planificado para la bomba. Para reproducir el ejemplo numérico, partí de 10 válvulas físicas y 0 reservadas. Usá `DEMO-VAL-01`, cantidad 3 y como motivo «Revisión de válvulas».

1. En **Reservas**, seleccioná el preventivo y la válvula, validá, completá cantidad y motivo y pulsá **Registrar reserva**. Verificá 10/3/7.
2. Como Mantenimiento, entrá al detalle del plan e iniciá el trabajo. En la reserva activa, elegí **Utilizar reserva** y **Confirmar consumo total**.
3. Leé el comprobante del movimiento y verificá 7/0/7. La reserva debe figurar consumida. Si era la última activa, ya podés finalizar el trabajo.

**Resultado esperado.** Un único consumo explica la salida física de tres unidades. **Alternativa si el plan cambia antes de usarlas:** el Encargado puede confirmar la liberación y verificar 10/0/10. Una reserva consumida o liberada no puede utilizarse otra vez. [Figura 9 · Reserva](#fig-reserva) · [Figura 10 · Consumo](#fig-consumo-reserva)

<a name="caso-prevision"></a>

### 10.7 Comprar por previsión y emitir el pedido

**Objetivo y rol.** El Encargado anticipa una reposición para una parada futura. **Antes de empezar**, consultá `DEMO-FIL-01`, con 12 disponibles en la demo inicial. Prepará cantidad 2, motivo y prioridad Normal.

1. En **Compras**, abrí **Agregar solicitud por previsión**. Seleccioná el cartucho, validá, completá los datos y pulsá **Registrar solicitud de compra**.
2. Desmarcá el filtro de umbral si está activo. Marcá la solicitud pendiente, elegí **Normal** y pulsá **Generar pedido de compra**.
3. Anotá ID y código del pedido. En **Notificaciones**, localizá la referencia. Para verificar el aviso urgente con otra solicitud pendiente, elegí **Urgente** al armar ese segundo pedido.

**Resultado esperado.** Pedido pendiente con la urgencia elegida. El físico sigue igual hasta la recepción. **Si no aparece la solicitud**, revisá el filtro y si alguien ya la procesó. Una solicitud de Mantenimiento con stock suficiente se rechaza. [Figura 12 · Previsión](#fig-prevision) · [Figura 19 · Aviso de compra](#fig-notificaciones)

<a name="fig-generar-pedido"></a>

![Selección de una solicitud pendiente y prioridad antes de emitir un pedido](manual/capturas/22-generar-pedido.png)

*Figura 20. El pedido se forma a partir de solicitudes marcadas. Revisá las unidades y la urgencia antes de generarlo.*

<a name="caso-recibir-compra"></a>

### 10.8 Recibir en dos entregas una compra nueva

**Objetivo y rol.** El Encargado sigue el pedido generado en la práctica anterior hasta su recepción completa. **Antes de empezar**, recuperá su ID numérico, el código `DEMO-FIL-01`, las dos unidades pedidas y la ubicación `DEMO-B01`.

1. En **Carga de stock**, buscá el ID de ese pedido de cartuchos. Identificá el repuesto y revisá el saldo de 2.
2. Confirmá una recepción de **1** en `DEMO-B01`. Verificá que quede 1 pendiente y que el pedido siga abierto con estado **pendiente**.
3. Buscá de nuevo el pedido. Registrá la otra unidad y volvé a consultar su estado.

**Resultado esperado.** El pedido queda **completado**. Partiendo de 12 cartuchos y sin otros movimientos, quedan 14 físicos. **Si dos personas trabajan sobre el pedido**, consultá la cantidad ya recibida antes de confirmar. Si ya no hay saldo, revisá el comprobante anterior. [Figura 13 · Pantalla de recepción](#fig-recepcion) · [Figura 20 · Pedido de origen](#fig-generar-pedido)

<a name="caso-maquina"></a>

### 10.9 Dar de alta un ejemplar y ampliar sus compatibilidades

**Objetivo y rol.** El Encargado deja una máquina identificable por QR y una lista de repuestos para abastecerla. **Antes de empezar**, prepará código libre `MAN-BOMBA-02`, TAG `B-02`, nombre «Bomba de recirculación», tipo «Bomba» y sello `DEMO-SEL-01`.

1. En **Maquinaria → Gestionar máquinas**, completá los datos del ejemplar. Seleccioná el sello existente y confirmá la selección.
2. Agregá la junta nueva `MAN-JUN-02`, nombre «Junta sanitaria» y mínimo 2. Pulsá **+ Agregar repuesto nuevo** y después **Registrar máquina**.
3. Abrí la ficha, verificá los dos repuestos y descargá el QR. Para practicar una modificación, en **Gestionar asociaciones** agregá `DEMO-VAL-01`, guardá y volvé a la ficha.

**Resultado esperado.** La máquina tiene su etiqueta y conserva los tres repuestos tras ampliar la lista. La junta figura con stock cero hasta una recepción. **Si el código ya existe**, consultá el ejemplar existente o usá otro código libre para el ejercicio. Para una pieza ya creada, elegila en **Repuestos existentes**. [Figura 11 · Ficha y QR](#fig-ficha-maquina)

<a name="caso-etiqueta"></a>

### 10.10 Identificar un repuesto por etiqueta o fotografía

**Objetivo y roles.** Mantenimiento desde **Repuestos** o Encargado desde **Carga de stock** consulta stock, ubicación y compatibilidades. **Antes de empezar**, necesitás un código registrado y una imagen nítida. Para hacer el ejercicio en una computadora sin cámara podés descargar la [etiqueta Code 128 de prueba del sello](cierre/capturas/LD-06-repuesto-etiqueta-code128.png).

1. Abrí el lector y elegí **Cargar imagen**. Seleccioná el archivo de la etiqueta. Con un dispositivo compatible, podés usar **Tomar foto** o **Escanear etiqueta** apuntando al código impreso.
2. Verificá que se muestre **Sello sanitario**, código `DEMO-SEL-01`, su ubicación y la lista de máquinas compatibles.
3. Pulsá **Descargar QR**, volvé a **Cargar imagen** y seleccioná el PNG descargado para identificar el mismo repuesto por QR.

**Resultado esperado.** La identificación por Code 128 y por QR llega a la misma ficha sin modificar el stock. **Si la imagen falla**, incluí márgenes, evitá reflejos y probá con el código escrito y **Validar repuesto**. [Figura 6 · Ficha identificada](#fig-repuesto)

![Controles reales para escanear, tomar una foto, cargar una imagen o ingresar el código](manual/capturas/21-lector.png)

*Figura 21. El lector ofrece alternativas para trabajar tanto al lado del equipo como desde un puesto sin cámara.*

![Ficha del sello sanitario vista con el ancho de un teléfono](manual/capturas/20-ficha-movil.png)

*Figura 22. En pantalla angosta, la ficha conserva los saldos, el estante y las compatibilidades. Esta captura corresponde a una etapa posterior de la demo.*

<a name="caso-usuario"></a>

### 10.11 Dar de alta un empleado y comprobar su acceso

**Objetivo y rol.** Gerencia crea una cuenta de trabajo y comprueba el ciclo de acceso. **Antes de empezar**, prepará un legajo libre de cinco dígitos, nombre, correo único, contraseña inicial y rol. Para una demo independiente sirven `00921`, «Técnica de demostración» y `tecnica.manual@pharmaplant.demo`.

1. En **Gestión de usuarios**, pulsá **Nuevo usuario**, completá los datos, elegí **Mantenimiento**, repetí la contraseña y pulsá **Crear usuario**.
2. Buscá el legajo y comprobá el estado **Activo**. En otra ventana privada, ingresá con esa cuenta y verificá el menú.
3. Para evaluar los permisos, desde Gerencia editá la cuenta de prueba, elegí **Operario**, aceptá la confirmación y guardá. Recargá la ventana del empleado. Probá después **Restablecer contraseña**: el acceso requiere un nuevo ingreso con la clave nueva.
4. Desde Gerencia, inhabilitá la cuenta y verificá la pérdida de acceso. Habilitala y comprobá que pueda iniciar una sesión nueva.

**Resultado esperado.** La cuenta conserva el legajo y el historial. Cada nuevo ingreso recibe los permisos vigentes. **Si se rechaza el alta**, revisá duplicados y las dos contraseñas. Para suspender o cambiar el rol de alguien, comprobá que no sea tu propia cuenta de Gerencia. [Figura 17 · Alta](#fig-alta-usuario) · [Figura 18 · Confirmación](#fig-inhabilitar)

<a name="problemas"></a>

## 11. Solución de problemas

| Qué ocurre | Qué hacer |
| --- | --- |
| Docker no inicia o indica que no puede conectarse al motor | Abrí Docker Desktop o iniciá el servicio Docker. Esperá a que `docker version` muestre el servidor. Volvé a ejecutar el comando de arranque del capítulo 2. |
| Compose informa que un puerto está ocupado | Consultá `docker compose -p pharmaplant-demo ps` para ese proyecto. Elegí un puerto libre en su `.env`. Si cambiaste los de interfaz o API y definiste las URLs explícitamente, actualizalas también. Repetí el arranque y abrí la nueva dirección. |
| La interfaz carga, pero no recupera datos | Abrí la URL de salud desde el mismo navegador. Si no responde, verificá el puerto, el estado de PostgreSQL y backend y sus logs del capítulo 2. Si responde, comprobá que `VITE_API_URL` sea accesible desde ese equipo y que `FRONTEND_ORIGIN` coincida con el origen de la barra de direcciones, incluido el puerto. |
| Un celular no llega al sistema | En el teléfono, `localhost` designa al propio teléfono. Usá el nombre del servidor accesible desde esa red, con interfaz y API configuradas para ese acceso. Para cámara en vivo, usá HTTPS. |
| Legajo o contraseña incorrectos | Conservá los ceros a la izquierda, revisá las mayúsculas y comprobá que estés en la demo correcta. Si el seed estaba desactivado o la cuenta fue modificada, consultá a Gerencia. |
| El widget no carga o hCaptcha rechaza la verificación | Recargá el ingreso y completá nuevamente el widget. Comprobá Internet en el navegador y el backend, el par de claves y el dominio configurado. La plantilla de demo contiene el par de prueba. Reiniciá con el comando de Compose tras editar la configuración. |
| La cámara no se abre o no pide permiso | Revisá el permiso de cámara del sitio y del sistema, elegí la cámara correcta y cerrá otras aplicaciones que la estén utilizando. La cámara en vivo requiere un contexto seguro, como HTTPS o `localhost` en el equipo que tiene la cámara. Podés continuar por código. |
| El QR es inválido o abre el objeto equivocado | Verificá si la etiqueta pertenece a una máquina o a un repuesto y usá el lector correspondiente. Encuadrá las cuatro esquinas. Contrastá el código escrito con el catálogo. Para un QR que abre una dirección inaccesible desde un celular, descargalo desde la ficha en el origen accesible. |
| El código de barras no se lee | Revisá que sea Code 128, incluí los márgenes laterales, iluminá toda la etiqueta sin reflejos e intentá otra distancia. Si persiste, escribí el código. |
| La foto no identifica ninguna pieza | Usá una imagen JPG, PNG o WebP con un QR o Code 128 visible y legible. El lector admite hasta 15 MB. Una foto de la pieza sin etiqueta no sirve para esta identificación. Para adjuntar evidencia de una falla rige el límite distinto de 5 MB por foto. |
| El repuesto no existe o no sirve para esa máquina | Consultá el código exacto y las compatibilidades de la ficha. Encargado puede incorporar el repuesto o agregar la asociación cuando corresponda. El técnico debe verificar la pieza antes de consumirla. |
| Hay unidades en el estante pero el sistema dice stock insuficiente | Compará físico, reservado y disponible. Bajá la cantidad solo si realmente usaste menos unidades. Ante faltante, solicitá compra. Si hay una reserva que dejó de ser necesaria, pedí al Encargado que revise el plan y evalúe su liberación. |
| No aparece el pedido o no se acepta la recepción | Usá el **ID numérico para Carga de stock**, comprobá el repuesto y el saldo pendiente. Una solicitud pendiente todavía necesita convertirse en pedido. Volvé a consultar si otra persona acaba de recibir parte de la entrega. |
| Una opción está gris o aparece acceso denegado | Revisá nombre, legajo y rol y consultá la matriz. Elegí el circuito del rol autorizado. Si Gerencia acaba de cambiar permisos, recargá. |
| La sesión venció o fue revocada | Volvé a ingresar. Si Gerencia restableció la contraseña, usá la nueva. Tras una interrupción al guardar, consultá el estado, el ID o el saldo antes de reenviar la operación. |
| La cuenta está inactiva | Pedí a Gerencia que busque el legajo con el filtro **Inactivos** y revise si corresponde habilitarlo. Una cuenta rehabilitada necesita un ingreso nuevo. |
| El segundo arranque parece vacío | Revisá carpeta, nombre de proyecto y puertos. Usá el mismo proyecto y el mismo archivo de configuración del primer arranque. Los volúmenes del proyecto anterior contienen sus datos y fotografías. |

<a name="alcance"></a>

## 12. Alcance y limitaciones

- **Reconocimiento visual.** La aplicación decodifica un QR o Code 128 visible en la fotografía o en el video de la cámara. No reconoce una pieza sin etiqueta por su forma o apariencia. La verificación de video se realizó en navegador con cámara virtual y la vista móvil se comprobó con un ancho de teléfono. Queda pendiente la prueba con el dispositivo físico de la defensa. No consta autorización escrita de la cátedra que acepte el recorte del reconocimiento por apariencia. [Alcance de LD-06](cierre/LD-06-identificacion-repuestos.md)
- **Comunicación.** RN-09 emplea el mecanismo de notificación simulado implementado y guarda avisos por destinatario. La comprobación operativa se hace en el panel. No hay entrega de correo real por SMTP. [Evidencia de avisos](cierre/LD-05.md)
- **Inventario y compras.** Las devoluciones, ajustes por conteo físico y logística externa con proveedores quedan fuera del MVP. La ficha muestra una ubicación vigente por repuesto. La interfaz no distribuye el saldo de una pieza entre varios estantes ni ofrece un historial global de movimientos. La recepción se autoriza a Encargado. El circuito de delegación y supervisión mencionado en el dominio carece de una pantalla propia. [Dominio](dominio/dominio.md)
- **Alcance del equipo.** El núcleo para tres integrantes comprende reporte por QR, uso correctivo con umbral y trazabilidad, recepción con ubicación y autenticación de tres roles. La entrega incorpora además el cuarto rol, estadísticas, gestión administrativa de cuentas, preventivos con ciclo de reservas, compras con urgencia y avisos, y alta de maquinaria con compatibilidades y QR. [Cronograma y alcance](cronograma_alumnos.md) · [Informe consolidado](cierre/informe_final.md)

<a name="glosario"></a>

## 13. Glosario

| Término | Significado en esta aplicación |
| --- | --- |
| Máquina y TAG | La máquina es el ejemplar físico que se mantiene. Su TAG identifica el equipo en planta. Su código permite buscarlo en el sistema. |
| Repuesto | Pieza catalogada por código que puede ser compatible con una o varias máquinas. |
| Incidencia | Reporte de una falla observada, con máquina, descripción y turno. Puede tener fotografías. |
| Reparación | Intervención correctiva vinculada a una incidencia. Permite registrar usos y documentar la solución. |
| Mantenimiento preventivo | Trabajo programado para una máquina, que puede tener piezas reservadas antes de comenzar. |
| Stock físico | Total de unidades registradas en el almacén, incluidas las reservadas. |
| Stock reservado | Unidades comprometidas en reservas activas. |
| Stock disponible | Unidades libres para nuevas operaciones. Se calcula restando el reservado al físico. |
| Umbral mínimo | Nivel de disponible a partir del cual se alerta de reposición. La igualdad ya activa la regla. |
| Reserva | Compromiso de una cantidad de una pieza para un preventivo determinado. Puede estar activa, liberada o consumida. |
| Solicitud de compra | Necesidad de material registrada con su cantidad y motivo, pendiente de incorporarse a un pedido. |
| Pedido u orden de compra | Documento interno con ID, código, prioridad y cantidades por recibir. Puede reunir varias solicitudes. |
| Recepción | Registro de una entrega efectiva contra una línea de pedido y una ubicación de almacén. |
| Movimiento | Registro que explica un cambio de inventario y lo relaciona con una operación y su responsable. |
| Trazabilidad | Posibilidad de relacionar operaciones, códigos, cantidades, fechas y responsables para reconstruir la historia interna de un repuesto. |
| QR | Código bidimensional. El QR de la máquina identifica su ficha. El del repuesto identifica la pieza del catálogo. |
| Code 128 | Formato de código de barras lineal que el lector admite para identificar un repuesto. |

<a name="version"></a>

## 14. Versión, evolución y evidencias

| Referencia | Identificación |
| --- | --- |
| Manual | Versión 1.0 · 11/12/2026 |
| Sistema utilizado | Edición funcional de entrega. FastAPI declara versión **0.1.0**. El SHA identifica el conjunto completo reproducido. |
| SHA funcional de referencia | `f2628d9af70ef31f52a8bde8cdf4d089d4589d75` |
| Cierre documental integrado en la base del manual | `abd46ff4761460c4fd422aad12b74dc954bada61` · PR #83 · 11/12/2026 |
| SHA definitivo de entrega | Se obtendrá después de revisar e integrar el PR del manual, previsto como último cambio en `main`. |

| Etapa | Qué incorporó al producto entregado |
| --- | --- |
| M1 | Dominio, actores, estados y circuitos de uso, reporte y recepción. [Documentación funcional](m1/documentacion-funcional.md) |
| M2–M3 | Contrato OpenAPI, prototipos, simulador y primera integración de interfaz. [Contrato y prototipos](m2/README.md) · [Planificación por muestra](cronograma_alumnos.md) |
| M4 | Persistencia, reglas de stock, protección de reservas y tratamiento de concurrencia. [Evidencias de pruebas](m4/evidencias-test.md) · [Decisión sobre concurrencia](m4/ADR-concurrencia.md) |
| M5–M6 y cierre | Autenticación e integración con la API real, cuatro roles, demo reproducible, resolución con fotos, pedidos y recepciones, preventivos, etiquetas y administración de cuentas. [Planificación del equipo](planificacion.md) · [Informe final consolidado](cierre/informe_final.md) |

**Para reproducir la evaluación.** El informe de cierre registra 118 pruebas aprobadas en el SHA funcional, con 30 unitarias y 88 de integración. Las pruebas individuales corresponden a Luca Díaz Guevara (consumo y reservas), María Constanza Nosetti (compras y recepción) y Zoe Valentina Puebla (incidencias, fotografías y trazabilidad), diez por integrante. [Pruebas de Luca](cierre/test_unitarios_consumo_reservas.md) · [Pruebas de Constanza](cierre/test_unitarios_compras_recepcion.md) · [Pruebas de Zoe](../backend/tests/unit/test_incidencias_trazabilidad.py) · [Resultados consolidados](cierre/informe_final.md)

| Evidencia | Qué permite contrastar |
| --- | --- |
| [LD-01](cierre/LD-01.md) | Arranque desde datos de demostración, cuentas y persistencia |
| [LD-02](cierre/LD-02.md) y [LD-03](cierre/LD-03.md) | Consumo único de la reserva y alerta por umbral |
| [LD-04](cierre/LD-04.md) y [LD-05](cierre/LD-05.md) | Compra normal o urgente, recepciones, incidencias con fotos y trazabilidad |
| [LD-06 · Maquinaria](cierre/LD-06-maquinaria.md) y [LD-06 · Identificación](cierre/LD-06-identificacion-repuestos.md) | Alta, QR, compatibilidad y lectura de etiquetas |
| [Gestión de usuarios](cierre/gestion-usuarios.md) | Permisos gerenciales, protección de cuentas y revocación de sesiones |

[Volver al índice](#indice)
