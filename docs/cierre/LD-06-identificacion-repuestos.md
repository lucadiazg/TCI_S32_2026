# LD-06 · Identificación de repuestos por etiqueta

Pruebas del 09/12/2026 sobre `feat/identificacion-repuestos`, desde `37707908a8755b1467e95efe03ec001e85184010`. Ese commit reúne el arranque reproducible, los avisos de Compras y el panel de notificaciones de los PR #74 a #76. [Commit base](https://github.com/lucadiazg/TCI_S32_2026/commit/37707908a8755b1467e95efe03ec001e85184010)

## Especificación y prototipo

El dominio pide identificar repuestos por QR, código de barras y fotografía. Para la consulta por fotografía enumera nombre, código, máquinas compatibles, stock y ubicación. [Dominio, líneas 24 y 94](../dominio/dominio.md)

En **Registrar uso de repuesto**, Stitch mostraba una reparación seleccionada, un botón de escaneo QR o código de barras, un campo manual con **Validar** y una ficha previa a la cantidad y a **Registrar uso**. **Cargar stock recibido** también mostraba escaneo de componentes. Las fotos de **Reportar incidencia** documentaban la falla. El OpenAPI de M2 definió una consulta por código común a QR, barras e ingreso manual. [Mock de uso](../m2/pantallas/02-registrar-uso-repuesto.png) · [Mock de recepción](../m2/pantallas/03-cargar-stock-recibido.png) · [Mock de incidencia](../m2/pantallas/01-reportar-incidencia.png) · [OpenAPI M2](../spec/openapi.yaml)

## Flujo implementado

- **Escanear etiqueta** abre la cámara para QR y Code 128. **Tomar foto** solicita la cámara posterior en dispositivos compatibles. **Cargar imagen** permite escoger JPG, PNG o WebP. El campo manual y el selector del catálogo siguen disponibles.
- React decodifica la imagen en el dispositivo con `html5-qrcode` 2.3.8, ya instalado. Reutiliza `EscanerQR` para operar la cámara. Code 128 admite los códigos alfanuméricos existentes, como `DEMO-SEL-01`. Se aceptan tanto el código directo como los QR históricos con URL `/repuestos/{codigo}`.
- La consulta autenticada `GET /repuestos/{codigo}` devuelve nombre, código, descripción, máquinas compatibles, físico, reservado, disponible, umbral y ubicación desde PostgreSQL. Se amplió el endpoint vigente mediante la relación `maquinas_repuestos`. FastAPI recibe el código decodificado. La imagen se procesa en el navegador.
- La ficha permite descargar el PNG real del endpoint de QR. El formato por defecto contiene el código del repuesto. La opción `base_url` conserva el formato previo con URL.
- En **Registrar uso de repuesto**, solo una reparación con máquina compatible habilita la cantidad. En **Cargar stock recibido**, la etiqueta debe corresponder a un ítem del pedido. Registrar un consumo o una recepción sigue siendo una acción explícita con el rol correspondiente.
- Una búsqueda nueva cancela la consulta anterior y limpia la ficha. Si falla la imagen, el catálogo o la red, se puede reintentar desde el mismo lector. Cancelar el escaneo detiene la cámara.

El contrato vigente está en Swagger de FastAPI. La lectura de etiquetas usa las dependencias existentes y el esquema de datos actual. [API del lector](https://scanapp.org/html5-qrcode-docs/docs/apis/classes/Html5Qrcode) · [Formatos de etiquetas](https://scanapp.org/html5-qrcode-docs/docs/apis/enums/Html5QrcodeSupportedFormats)

## Ensayo con PostgreSQL y Chromium

Se levantó el proyecto aislado `pharma-ld06-repuestos` sobre PostgreSQL 16.15. Se usó la carga demo, con una descripción de ensayo, una reserva de una unidad y una reparación de `DEMO-BOMBA`. La etiqueta QR se descargó de FastAPI y la Code 128 se generó temporalmente a partir del código leído de la API. La cámara virtual reprodujo esas etiquetas. El JPEG inclinado es una composición de ensayo con el QR real, cargada mediante el selector de archivos. Las consultas y los POST se ejecutaron contra el backend real.

| Caso | Resultado |
|---|---|
| QR directo, QR histórico, PNG Code 128 y JPEG con etiqueta visible | La imagen cargada identificó `DEMO-SEL-01` en los cuatro casos. El control **Tomar foto** abrió un selector con captura posterior en la emulación móvil |
| Cámara virtual con QR y Code 128 | Ambos formatos identificaron el sello. También se leyó el QR de máquina en el flujo de incidencias |
| Ficha de catálogo | Sello sanitario, descripción de ensayo, `DEMO-BOMBA` y `DEMO-ENVASADORA`, físico 3, reservado 1, disponible 2, mínimo 3 y ubicación `DEMO-A01` |
| Sin etiqueta, desenfoque fuerte o archivo inválido | Mensaje de recuperación y ficha anterior ausente |
| Código inexistente e interrupción de red | `404` para el código inexistente y mensaje de conexión al simular un corte de red. El reintento recuperó la ficha |
| Cancelar cámara | Pista de video detenida y ficha anterior ausente |
| Permisos | Consulta y QR sin JWT devolvieron `401`. Mantenimiento y Encargado consultaron con `200`. Un POST de consumo como Operario devolvió `403`. La interfaz rechazó el acceso de Operario a Mantenimiento |
| Repuesto incompatible | La ficha permitió consultar el repuesto de otra máquina. La cantidad quedó deshabilitada para esa reparación |
| Tamaños probados | Chromium a 1366 y 390 px, sin desplazamiento horizontal |

**Persistencia.** La identificación dejó el inventario en **3 físicas, 1 reservada, 2 disponibles**. El POST de uso de una unidad, confirmado en React, devolvió `201` y dejó **2/1/1**. La recepción de una unidad en el pedido `1`, también confirmada en React, devolvió `201` y dejó **3/1/2**. PostgreSQL registró la reserva original como movimiento `1`, una salida `2` ligada a la reparación `1` y una entrada `3` ligada a la recepción `1`.

- [Ficha y datos de catálogo](capturas/LD-06-repuesto-ficha.png)
- [Ficha después de cargar el JPEG en vista móvil](capturas/LD-06-repuesto-movil.png)
- [Comprobante de consumo explícito](capturas/LD-06-repuesto-consumo.png)
- [Etiqueta Code 128 de prueba](capturas/LD-06-repuesto-etiqueta-code128.png) · [JPEG inclinado con QR de prueba](capturas/LD-06-repuesto-etiqueta-qr.jpg)

**Regresión técnica.** Pasaron 74 casos de pytest sobre PostgreSQL, incluido el caso de API agregado, que también pasó por separado. El único head de Alembic es `6ff364ae9656`. Build, lint y `git diff --check` aprobados. Lint conserva dos avisos de las pantallas de incidencias. El build conserva el aviso de tamaño del bundle y pytest el deprecado de TestClient. [Prueba de detalle, etiqueta y permisos](../../backend/tests/test_maquinas.py)

## Reproducción manual

1. En una copia de prueba, prepará `.env` según el README, habilitá `PHARMAPLANT_SEED_DEMO=true` y elegí puertos libres. Levantá con `docker compose -p pharma-ld06-demo up --build -d --wait`. [Guía de arranque](../../README.md#ejecutar-pharmaplant-core)
2. Entrá como Mantenimiento (`00002`, `Demo1234`). Desde **Registrar uso de repuesto**, ingresá `DEMO-SEL-01` y elegí **Validar repuesto**. Revisá la ficha y descargá el QR. Usá el PNG descargado o una de las etiquetas de prueba con **Cargar imagen**. Para la cámara en vivo, mostrale una etiqueta desde otro dispositivo o en papel.
3. Para probar el consumo, reportá una incidencia de `DEMO-BOMBA` como Operario, iniciá su reparación como Mantenimiento y seleccionala en **Registrar uso de repuesto**. Identificá el sello, comprobá el stock y confirmá una unidad. En una instalación nueva, el mismo sello forma parte del pedido demo `1`. Encargado (`00003`) puede identificarlo desde **Cargar stock recibido**.
4. Repetí con un código inexistente, una imagen sin etiqueta o una foto borrosa. Verificá que desaparece la ficha anterior y que podés reintentar. Probá también cancelar la cámara y volver al código manual.

Para repetir el caso de API, creá `pharmaplant_test` dentro de un PostgreSQL descartable, aplicá `uv run alembic upgrade head` y ejecutá `uv run python -m pytest tests/test_maquinas.py -k etiqueta -q` desde `backend`. La suite completa se ejecuta con `uv run python -m pytest -q`.

## Alcance de LD-06

Quedan cubiertas la lectura de QR, Code 128, el ingreso manual y la identificación fotográfica **mediante una etiqueta visible y legible**. Una etiqueta Code 128 inclinada o desenfocada puede requerir otra toma. Para cámara en vivo hace falta un contexto seguro y permiso del navegador. La verificación de móvil se hizo por emulación y la de video, con cámara virtual.

El reconocimiento visual de piezas sin etiqueta queda fuera de la implementación actual. Sigue sin constar una autorización escrita de recorte o de aceptación de la lectura de etiquetas para el criterio completo de fotografía.

## Cierre del 11/12/2026

**Implementado, falta evidencia.** El [PR #77](https://github.com/lucadiazg/TCI_S32_2026/pull/77) integró el commit [`66f7812`](https://github.com/lucadiazg/TCI_S32_2026/commit/66f78125979d604f00ceaabe22c137addc7d7b73) mediante el [merge `37f2986`](https://github.com/lucadiazg/TCI_S32_2026/commit/37f2986a96aec80c8ec66608ee244ed2b0ba4bd1). La auditoría de `f2628d9af70ef31f52a8bde8cdf4d089d4589d75` verificó QR y Code 128 con cámara virtual en Chromium. Esa evidencia corresponde al lector en navegador con un flujo de video de ensayo.

Para el cierre documental se repitió la **carga de imágenes** en una nueva demo PostgreSQL con el mismo SHA. El QR PNG descargado de FastAPI, una etiqueta Code 128 en PNG y el JPEG con QR visible dieron `200` en `GET /repuestos/DEMO-SEL-01`. La ficha mostró nombre, código, las dos máquinas compatibles, stock y la ubicación `EVID-A01` registrada en esa demo. Se comprobó que **Tomar foto** abre el selector con `capture="environment"` y se seleccionó el JPEG de ensayo en el selector. La toma con una cámara física queda pendiente. [Ficha después de cargar el JPEG](capturas/LD-06-ficha-etiqueta-final.png) · [Terminal de los tres formatos y selector](capturas/LD-06-terminal-etiquetas-final.png) · [CI del SHA funcional](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643)

## Prueba física antes de la defensa

1. Abrí la demo desde el dispositivo de la defensa en `localhost` o HTTPS. Entrá como Mantenimiento y abrí **Registrar uso de repuesto**.
2. Mostrá una etiqueta impresa o en otra pantalla. Con **Escanear etiqueta**, leé el QR y luego el Code 128 de `DEMO-SEL-01`. En ambos casos verificá que la ficha muestre el mismo sello y el stock y ubicación actuales.
3. Con **Tomar foto**, fotografiá una etiqueta visible con la cámara del dispositivo. Repetí con **Cargar imagen** usando la foto guardada. Guardá una captura de la ficha y registrá dispositivo, navegador y resultado de cada opción.
