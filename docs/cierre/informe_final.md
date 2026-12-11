# PharmaPlant CORE · Informe final de evidencias

**UTN FRLP · Desarrollo de Software · Comisión S32 · 11/12/2026**

| Integrante | Legajo |
| --- | ---: |
| Luca Díaz Guevara | 33716 |
| María Constanza Nosetti | 33136 |
| Zoe Valentina Puebla | 33784 |

La auditoría y las ejecuciones finales corresponden al SHA funcional **`f2628d9af70ef31f52a8bde8cdf4d089d4589d75`**. El SHA definitivo de entrega se fijará después de integrar estas evidencias y de incorporar el manual como último commit de `main`. [Commit auditado](https://github.com/lucadiazg/TCI_S32_2026/commit/f2628d9af70ef31f52a8bde8cdf4d089d4589d75)

El informe oficial del 27/11/2026 no estuvo disponible para la revisión. El [SHA de referencia de la devolución](https://github.com/lucadiazg/TCI_S32_2026/commit/f28ce8a1c9413e00cde7e6ad2e7e7c24ed15b5f7) está en el historial. Los criterios se cotejaron con la consigna, el [dominio](../dominio/dominio.md) y el [cronograma](../cronograma_alumnos.md#5-escalamiento-por-tama%C3%B1o-de-equipo). Sigue sin constar autorización escrita de recorte.

## Matriz de hallazgos

| Hallazgo | Prioridad | Estado | Integración en main | Evidencia |
| --- | --- | --- | --- | --- |
| LD-01 · Arranque reproducible | P1 | **Verificado.** Dos arranques, cuatro roles, recepción real y persistencia sin duplicación. | [PR #74](https://github.com/lucadiazg/TCI_S32_2026/pull/74) · [e869225](https://github.com/lucadiazg/TCI_S32_2026/commit/e869225) · [merge 235702a](https://github.com/lucadiazg/TCI_S32_2026/commit/235702a4ceafc4f595f219a3b0a5d2311236e17c) | [LD-01](LD-01.md) |
| LD-02 · Consumo RN-10 | P1 | **Verificado.** 10/3/7 → 7/0/7, un movimiento con autor, segundo intento rechazado, rollback y concurrencia cubiertos. | [PR #65](https://github.com/lucadiazg/TCI_S32_2026/pull/65) · [PR #66](https://github.com/lucadiazg/TCI_S32_2026/pull/66) · [3002893](https://github.com/lucadiazg/TCI_S32_2026/commit/3002893) · [merge caa47f1](https://github.com/lucadiazg/TCI_S32_2026/commit/caa47f19321ef14423e4fb03fc4b41b20ce26d10) | [LD-02](LD-02.md) |
| LD-03 · Alerta al reservar | P2 | **Verificado.** Reservas de 7, 6 y 8 con físico 10 y mínimo 3. Aviso y Compras coinciden en los tres casos. | [PR #66](https://github.com/lucadiazg/TCI_S32_2026/pull/66) · [3002893](https://github.com/lucadiazg/TCI_S32_2026/commit/3002893) · [merge caa47f1](https://github.com/lucadiazg/TCI_S32_2026/commit/caa47f19321ef14423e4fb03fc4b41b20ce26d10) | [LD-03](LD-03.md) |
| LD-04 · Compras y avisos | P2 | **Verificado.** Previsión, requerimiento por faltante, urgencias, panel de destinatarios y recepción parcial y completa. | [PR #75](https://github.com/lucadiazg/TCI_S32_2026/pull/75) · [ccc8325](https://github.com/lucadiazg/TCI_S32_2026/commit/ccc8325) · [merge d563b7a](https://github.com/lucadiazg/TCI_S32_2026/commit/d563b7a5fddb748886745c6bbd48a322d94cfd60) · [PR #76](https://github.com/lucadiazg/TCI_S32_2026/pull/76) | [LD-04](LD-04.md) |
| LD-05 · Fotos y trazabilidad | P2 | **Verificado.** Incidencia con foto, recuperación tras reinicio, cambio de repuesto, solicitud, informe, cierre, avisos e historia de stock con autores. | [PR #72](https://github.com/lucadiazg/TCI_S32_2026/pull/72) · [merge 3b32cf6](https://github.com/lucadiazg/TCI_S32_2026/commit/3b32cf60abe9c5f7b57d91bd22fe214e187db6db) · [PR #81](https://github.com/lucadiazg/TCI_S32_2026/pull/81) · [24ce95a](https://github.com/lucadiazg/TCI_S32_2026/commit/24ce95a) · [merge 1acac89](https://github.com/lucadiazg/TCI_S32_2026/commit/1acac89c66e6d949a64aadedf3a48a702eaf9176) | [LD-05 y capturas](LD-05.md#verificaci%C3%B3n-final-del-c%C3%B3digo-integrado) |
| LD-06 · CI, permisos, maquinaria e identificación | P2 | **Implementado, falta evidencia.** CI, 401/403, RN-07 y lectura de etiquetas verificados con API real. Quedan la prueba física y la aceptación del alcance fotográfico. | [PR #71](https://github.com/lucadiazg/TCI_S32_2026/pull/71) · [e44d830](https://github.com/lucadiazg/TCI_S32_2026/commit/e44d830) · [PR #73](https://github.com/lucadiazg/TCI_S32_2026/pull/73) · [PR #77](https://github.com/lucadiazg/TCI_S32_2026/pull/77) · [66f7812](https://github.com/lucadiazg/TCI_S32_2026/commit/66f78125979d604f00ceaabe22c137addc7d7b73) | [Maquinaria](LD-06-maquinaria.md) · [Etiquetas](LD-06-identificacion-repuestos.md) |

**Cinco de seis hallazgos verificados.** La auditoría del código integrado no reprodujo bloqueos técnicos en el alcance comprobado.

## Pruebas, CI y migraciones

| Comprobación | Ejecución del 11/12/2026 |
| --- | --- |
| Suite completa | **118 aprobados, 0 fallidos, 0 omitidos**, 18,80 s. Incluye **30 unitarios y 88 pruebas de integración**. [Terminal de pytest](capturas/Test_suite_completa_final.png) |
| Módulos unitarios | **10 de Luca, 10 de Constanza y 10 de Zoe** aprobados por separado. La ejecución conjunta dio **30 aprobados en 2,12 s**. [Terminal de los 30](capturas/Test_unitarios_30_final.png) |
| PostgreSQL y Alembic | PostgreSQL **16.15** descartable, migración desde vacío y único head **`48a7c2e19f63`**. `alembic current` y `alembic heads` coinciden. [Terminal de Alembic](capturas/Test_suite_completa_final.png) |
| GitHub Actions | **Backend y frontend aprobados** para el push del SHA funcional. [Ejecución](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643) · [Backend](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643/job/149632703365) · [Frontend](https://github.com/lucadiazg/TCI_S32_2026/actions/runs/48681341643/job/149632703914) |
| Repositorio en la auditoría | 0 PR abiertos, 0 issues abiertos y árbol de trabajo limpio antes del cierre documental. |

| Integrante | Resultado aislado | Documentación y evidencia |
| --- | --- | --- |
| Luca · consumo y reservas | **10/10**, 0,25 s | [Ficha y captura original](test_unitarios_consumo_reservas.md) · [PR #80](https://github.com/lucadiazg/TCI_S32_2026/pull/80) |
| Constanza · compras y recepción | **10/10**, 0,42 s | [Ficha y captura original](test_unitarios_compras_recepcion.md) · [PR #79](https://github.com/lucadiazg/TCI_S32_2026/pull/79) · [PR #82](https://github.com/lucadiazg/TCI_S32_2026/pull/82) |
| Zoe · incidencias, fotografías y trazabilidad | **10/10**, 2,12 s | [Ficha en LD-05](LD-05.md#pruebas-unitarias) · [Terminal individual](capturas/Test_unitarios_incidencias_trazabilidad.png) · [PR #81](https://github.com/lucadiazg/TCI_S32_2026/pull/81) |

Cada módulo se ejecutó en un proceso de pytest independiente con `.env` deshabilitado. Se usó un DSN inactivo y una clave JWT de prueba para importar los controladores en los módulos de Constanza y Zoe. La prueba conjunta se obtuvo del mismo código y los unitarios ya se cuentan dentro de los 118. Los resultados históricos se mantienen en las fichas con su contexto de ejecución.

## Alcance y limitaciones

- El núcleo del equipo de tres integrantes incluye uso de repuestos, umbral y trazabilidad, recepción con ubicación, incidencia por QR y autenticación de tres roles. También quedaron integrados el cuarto rol, reservas y consumo RN-10, compras con urgencia y maquinaria RN-07. [Cronograma](../cronograma_alumnos.md#5-escalamiento-por-tama%C3%B1o-de-equipo)
- La gestión de usuarios desde Gerencia es una ampliación puntual. Incluye altas, edición, cambios de rol, estado y revocación de sesiones. Los permisos de Gerencia sobre las escrituras del negocio siguen restringidos. [Evidencia de gestión de usuarios](gestion-usuarios.md) · [PR #78](https://github.com/lucadiazg/TCI_S32_2026/pull/78)
- La identificación mediante foto sigue el flujo de Stitch y requiere una etiqueta QR o Code 128 visible. La identificación por apariencia de piezas sin etiqueta queda fuera de la implementación actual. La cámara virtual corresponde a la auditoría de navegador. La prueba física sigue abierta. [Límites y prueba física](LD-06-identificacion-repuestos.md#prueba-f%C3%ADsica-antes-de-la-defensa)
- RN-09 usa avisos simulados y registros persistidos en los paneles. La deprecación de Starlette TestClient en pytest, los avisos de lint y el aviso de tamaño de bundle observados en la auditoría fueron no bloqueantes.

## Pendientes de entrega

1. Hacer la prueba con el dispositivo de la defensa y dejar asentado el alcance de LD-06. Si se recupera la devolución oficial, cotejar los criterios con ese documento.
2. Revisar e integrar el cierre documental. Incorporar el manual como último commit de main, verificar la CI de ese SHA y registrarlo como SHA definitivo de entrega.
3. Grabar la defensa, comprobar su duración y preparar el correo formal con el SHA definitivo y los enlaces de entrega.
