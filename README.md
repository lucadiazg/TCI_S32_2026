# 🌱 TCI_S32_2026

> **Trabajo de Campo Integrador · Desarrollo de Software 2026 · Comisión S32 · UTN FR La Plata**

📘 **[Manual de usuario de PharmaPlant CORE](docs/manual_usuario.md)** · Instalación de la demo, guías por rol y recorridos paso a paso con capturas de la aplicación.

Este repo es la **base de operaciones** de tu TCI. Acá la cátedra va a publicar el **dominio**, la **spec** y las **actividades**. Tu equipo **no trabaja acá**: hace un **fork** de este repo y labura en el suyo, recibiendo las actualizaciones de acá al toque.

---

## 👋 ¿De qué va esto?

Vas a construir, en equipo, **un sistema informático completo** (frontend + backend + base de datos + seguridad + pruebas) con impacto real en la comunidad. No es un TP más: es EL proyecto del cuatrimestre, y empieza hoy.

> Y sí: el encuadre da un poquito de cagazo. **Perfecto.** Es señal de que va en serio. Del cagazo se sale laburando — en equipo, con método, y paso a paso. Por algo arrancamos por **Git y GitHub**: la herramienta que te deja equivocarte sin romper nada.

---

## 🎯 Cómo arrancar (en 3 pasos)

Todo el detalle paso a paso **te llega por mail**. Acá va la versión corta:

1. **Formá tu equipo** (3–5 personas) y elegí al **primer representante (integrador)**.
2. El representante hace el **fork** de este repo → listo, tienen su repo grupal.
3. Cada integrante se registra en el **README del equipo** (legajo · nombre · email) por **Pull Request** con revisión de un compañero.

> 📬 **El detalle (fork, clone, `upstream`, TEAM_CHARTER, CONTRIBUTING, práctica de feature branch flow) está en el mail que te acaba de llegar.** No te saltes la lectura: es la que te prepara para el Multiple Choice del **lunes 31/08**.

---

## 🗂️ Estructura del repo (qué va a haber acá)

| Ruta | Qué es |
|---|---|
| `README.md` | Esta portada |
| `docs/dominio/` | El **dominio** del TCI (cuando la cátedra lo publique) |
| `docs/spec/` | La **spec** (requerimientos y criterios) |
| Actividades | Consignas y material de cada etapa |

> ⚠️ **Ojo:** esta estructura crece a medida que avanza el cuatrimestre. Mantené tu fork **al día** con:
>
> ```bash
> git pull upstream main
> ```

---

## 🔀 Una decisión de diseño (para que la tengas clara)

Trabajamos con **forks + `upstream`** (el flujo de colaboración real del open source):

```
   TÚ (cátedra) ──pushea──►  desasoftfrlptn/TCI_S32_2026   (este repo)
        ▲                            │
        │  solo recibís (pull)       ▼
        │                  cada equipo: TU_USUARIO/TCI_S32_2026  (tu fork)
```

- Los PR de tu equipo van **siempre al `main` de tu fork**, **nunca** acá.
- Este repo es de **dónde recibís**, no a dónde mandás.

> Es el mismo flujo que usan millones de proyectos open source. Aprendélo bien: no te va a servir solo para esta cursada.

---

## ✨ La filosofía detrás (en serio)

- **Leer se hace en casa; hacer se hace en equipo.** La actividad asincrónica ES lectura — no hay atajo.
- **La IA asiste, el humano dirige y revisa.** Un PR bien revisado es el control de calidad que la IA no reemplaza.
- **Equivocarse es parte del método.** Por eso Git te deja volver atrás. La madurez está en revisar, corregir y seguir.
- **El respeto se construye en el código y en la gente.** Contrato de equipo, review entre pares, y cero entregas al voleo.

---

## 🧩 Alcance académico

| Resultado de aprendizaje | Qué toca |
|---|---|
| **RA03** | Uso de herramientas de desarrollo (Git, GitHub) |
| **RA04** | Administración del seguimiento (PR, review) |
| **RA07** | Asistencia entre pares (revisión de código) |

*Comisión S32 · Desarrollo de Software 2026 · UTN FR La Plata · Aula invertida + TCI.*

## Integrantes

| Legajo | Nombre y Apellido | Email |
|---|---|---|
| 33136 | Maria Constanza Nosetti | cotinosetti@gmail.com |
| 33716 | Luca Diaz Guevara | lucadiazguevara@gmail.com |
| 33784 | Zoe Valentina Puebla | zoevalen2003@gmail.com |

## Mantenimiento preventivo

El [circuito de HU-008](docs/hu-008.md) documenta los roles, endpoints, migración y pasos para probar el consumo de una reserva.

## Ejecutar PharmaPlant CORE

Necesitás Docker con Compose v2, un navegador y conexión a internet para descargar las imágenes y verificar hCaptcha. Ejecutá los comandos desde la raíz del repositorio.

1. Si todavía no tenés `.env`, copiá `.env.example` a `.env`. En PowerShell usá `Copy-Item .env.example .env` y en Bash, `cp .env.example .env`. Si ya existe, editá solamente las variables que necesites.
2. Completá `POSTGRES_PASSWORD` y `JWT_SECRET_KEY` con valores aleatorios diferentes. Usá una clave JWT de al menos 32 bytes. Para un volumen PostgreSQL existente, conservá la contraseña con la que se inicializó. Git excluye `.env`.
3. Para una demo dejá `PHARMAPLANT_SEED_DEMO=true` y el par oficial de hCaptcha de prueba de `.env.example`. Abrí la interfaz en el origen configurado y completá el widget al ingresar. [Claves de prueba y desarrollo local de hCaptcha](https://docs.hcaptcha.com/#integration-testing-test-keys)
4. Levantá el proyecto.

   ```sh
   docker compose up --build
   ```

5. Abrí la interfaz en [localhost:5176](http://localhost:5176). FastAPI publica [Swagger](http://localhost:8001/docs) y el [estado del backend](http://localhost:8001/api/health).

Compose espera a que PostgreSQL esté disponible. El backend aplica `alembic upgrade head`, ejecuta el seed si está habilitado e inicia FastAPI. Cuando FastAPI está saludable, inicia React. Para detener el proyecto conservando PostgreSQL y las fotos, usá `docker compose stop`. Repetí `docker compose up --build` para retomarlo.

### Variables de Compose

| Variable | Uso |
|---|---|
| `POSTGRES_PASSWORD` | Contraseña privada del usuario `postgres`. Compose le pasa la contraseña al backend por `PGPASSWORD` y configura internamente `DATABASE_URL` para la base `pharmaplant`. |
| `JWT_SECRET_KEY` | Clave privada de firma. Compose usa `HS256` y una validez de 60 minutos. Los ejemplos de ejecución fuera de Compose están en `backend/.env.example`. |
| `HCAPTCHA_SECRET` y `VITE_HCAPTCHA_SITEKEY` | Secreto del servidor y clave pública del widget. Deben pertenecer al mismo par. La validación requiere acceso a hCaptcha desde el navegador y el backend. |
| `PHARMAPLANT_SEED_DEMO` | `true` habilita la carga de demostración inicial. El valor por defecto es `false`. |
| `POSTGRES_PORT`, `BACKEND_PORT`, `FRONTEND_PORT`, `PRISM_PORT` | Puertos del host. Los valores por defecto son `5433`, `8001`, `5176` y `4010`. |
| `VITE_API_URL`, `FRONTEND_ORIGIN` | URL de FastAPI desde el navegador y origen exacto del frontend para CORS. Si quedan vacíos, Compose los arma con `localhost` y los puertos publicados. |

Prism sigue disponible como mock en [localhost:4010](http://localhost:4010). React usa FastAPI. Para levantar un segundo entorno, usá otro nombre de proyecto con `docker compose -p <nombre>` y elegí cuatro puertos libres en su propio `.env`. Cada proyecto tiene sus propios contenedores y volúmenes.

Este Compose está pensado para desarrollo y demo. En producción usá `PHARMAPLANT_SEED_DEMO=false`, credenciales propias, un par real de hCaptcha y HTTPS para la interfaz y la API.

### Cuentas y datos demo

En un PostgreSQL recién creado, los cuatro usuarios tienen la contraseña **`Demo1234`**.

| Legajo | Rol |
|---|---|
| `00001` | Operario |
| `00002` | Mantenimiento |
| `00003` | Encargado |
| `00004` | Gerencia |

El catálogo trae la bomba `DEMO-BOMBA` y la envasadora `DEMO-ENVASADORA`. Ambas usan el sello sanitario. La bomba también usa la válvula y la envasadora, el cartucho filtrante.

| Repuesto | Físico inicial | Mínimo | Ubicación | Demostración |
|---|---:|---:|---|---|
| `DEMO-VAL-01` Válvula dosificadora | 10 | 3 | `DEMO-A01` | Consumo correctivo o reserva del preventivo de la bomba |
| `DEMO-SEL-01` Sello sanitario | 3 | 3 | `DEMO-A01` | Aparece en Compras al alcanzar el umbral. La orden pendiente `DEMO-PC-01` tiene 4 unidades por recibir |
| `DEMO-FIL-01` Cartucho filtrante | 12 | 2 | `DEMO-B01` | Compra por previsión con stock disponible |

En una demo nueva, el pedido `DEMO-PC-01` tiene ID `1`. Como Encargado, buscá ese ID en **Registrar stock recibido** y recibí 2 sellos en `DEMO-A01`. El físico pasa de 3 a 5. El seed también deja un preventivo planificado para la bomba. Mantenimiento puede reservar repuestos allí. Para el circuito correctivo, reportá una incidencia en la bomba como Operario y abrí la reparación como Mantenimiento. Gerencia puede ver el pedido inicial y las incidencias y consumos que se registren durante el recorrido.

Los datos iniciales se identifican por el prefijo `DEMO-` y los correos `@pharmaplant.demo`. La carga deja el reservado en cero. Las recepciones, reservas, usos y movimientos aparecen al operar el sistema. La marca `ld01` en `cargas_demo` registra la primera evaluación del seed en ese volumen. Si ya hay datos de dominio, se conserva esa base. Si una instalación anterior solo tiene cuentas, se conserva cada cuenta y se completa el catálogo. Los reinicios posteriores respetan las modificaciones y bajas realizadas durante la demo. Deshabilitar el seed solo impide futuras cargas.

La prueba de ambos arranques y las instrucciones de verificación están en [la evidencia de LD-01](docs/cierre/LD-01.md).
