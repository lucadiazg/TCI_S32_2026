import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'

import {
  HttpError,
  listarReparaciones,
  obtenerReparacion,
  registrarUsoRepuesto,
  listarRepuestosMaquina,
  type OpcionCatalogo,
} from '../services/repuestosApi'

import FichaRepuesto from '../components/FichaRepuesto'
import LectorRepuestos from '../components/LectorRepuestos'
import { useIdentificarRepuesto } from '../services/useIdentificarRepuesto'

import type {
  Reparacion,
  UsoRepuestoResponse,
} from '../types/repuestos'

function mensajeDeError(error: unknown) {
  if (error instanceof HttpError) {
    if (error.status === 400) {
      return 'Los datos ingresados no son válidos.'
    }

    if (error.status === 404) {
      return 'No se encontró la reparación o el repuesto solicitado.'
    }

    if (error.status === 409) {
      return 'No hay stock disponible suficiente o la reparación no admite consumos.'
    }

    return error.message
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'Ocurrió un error inesperado.'
}

export default function RegistrarUsoRepuesto() {
  const [reparaciones, setReparaciones] = useState<Reparacion[]>([])
  const [reparacionId, setReparacionId] = useState('')
  const [reparacion, setReparacion] = useState<Reparacion | null>(null)

  const { codigo, repuesto, setRepuesto, consultando, errorConsulta, cambiarCodigo, identificar } =
    useIdentificarRepuesto()
  const [repuestosCompatibles, setRepuestosCompatibles] = useState<OpcionCatalogo[]>([])

  const [cantidad, setCantidad] = useState('')

  const [cargando, setCargando] = useState(false)
  const [guardando, setGuardando] = useState(false)

  const [error, setError] = useState('')
  const [resultado, setResultado] =
    useState<UsoRepuestoResponse | null>(null)

  const repuestoValidado = reparacion !== null && repuesto !== null &&
    repuesto.maquinasCompatibles.some((maquina) => maquina.codigo === reparacion.codigoMaquina)

  const cantidadNumerica = Number(cantidad)

  const cantidadValida =
    cantidad.trim() !== '' &&
    Number.isInteger(cantidadNumerica) &&
    cantidadNumerica > 0

  const superaStock =
    repuestoValidado && repuesto !== null &&
    cantidadValida &&
    cantidadNumerica > repuesto.stockDisponible

  useEffect(() => {
    async function cargarReparaciones() {
      try {
        setCargando(true)
        setError('')

        const datos = await listarReparaciones()
        setReparaciones(datos)
      } catch (errorDesconocido) {
        setError(mensajeDeError(errorDesconocido))
      } finally {
        setCargando(false)
      }
    }

    cargarReparaciones()
  }, [])

  async function cambiarReparacion(valor: string) {
    setReparacionId(valor)
    setReparacion(null)
    setRepuestosCompatibles([])
    actualizarIdentificacion('')

    if (!valor) return

    try {
      setCargando(true)
      const datos = await obtenerReparacion(Number(valor))
      const compatibles = await listarRepuestosMaquina(datos.codigoMaquina)
      setReparacion(datos)
      setRepuestosCompatibles(compatibles)
    } catch (errorDesconocido) {
      setError(mensajeDeError(errorDesconocido))
    } finally {
      setCargando(false)
    }
  }

  function actualizarIdentificacion(texto: string, consultar = false) {
    setCantidad('')
    setResultado(null)
    setError('')
    if (consultar) void identificar(texto)
    else cambiarCodigo(texto)
  }

  async function enviarFormulario(
    evento: FormEvent<HTMLFormElement>,
  ) {
    evento.preventDefault()
    if (guardando) return

    if (!reparacion) {
      setError('Seleccioná una reparación.')
      return
    }

    if (!repuesto || !repuestoValidado) {
      setError('Primero tenés que validar el repuesto actual.')
      return
    }

    if (!cantidadValida) {
      setError('La cantidad debe ser un número entero mayor que cero.')
      return
    }

    if (superaStock) {
      setError('La cantidad supera el stock disponible del repuesto.')
      return
    }

    try {
      setGuardando(true)
      setError('')
      setResultado(null)

      const datos = await registrarUsoRepuesto(
        reparacion.id,
        {
          codigoRepuesto: repuesto.codigo,
          cantidad: cantidadNumerica,
        },
      )

      setResultado(datos)
      setCantidad('')

      setRepuesto((actual) =>
        actual
          ? {
            ...actual,
            stockFisico: datos.stockFisico,
            stockReservado: datos.stockFisico - datos.stockDisponible,
            stockDisponible: datos.stockDisponible,
          }
          : actual,
      )
    } catch (errorDesconocido) {
      setError(mensajeDeError(errorDesconocido))
    } finally {
      setGuardando(false)
    }
  }

  return (
    <main className="min-h-screen bg-surface px-3 py-6 text-on-surface sm:px-6 sm:py-8">
      <div className="mx-auto max-w-5xl space-y-5">

        <header className="rounded-xl border border-[#D5E2EF] border-l-4 border-l-primary bg-white p-5 shadow-sm sm:p-6">
          <p className="text-sm font-bold uppercase tracking-wide text-primary">
            Mantenimiento · Consumo de repuestos
          </p>

          <h1 className="mt-2 text-2xl font-bold text-on-surface sm:text-3xl">
            Registrar uso de repuesto
          </h1>

          <p className="mt-2 text-base text-on-surface-variant">
            Seleccioná una reparación, identificá el repuesto
            y registrá la cantidad utilizada.
          </p>
        </header>

        {error && (
          <div role="alert" className="rounded-lg border border-red-300 bg-red-50 p-4 text-red-700">
            {error}
          </div>
        )}

        <form
          onSubmit={enviarFormulario}
          className="space-y-5"
        >
          <section className="rounded-xl bg-white p-6 shadow-sm">
            <h2 className="mb-5 text-lg font-bold text-slate-800">
              REPARACIÓN EN CURSO
            </h2>

            <label
              htmlFor="reparacion"
              className="mb-2 block font-semibold"
            >
              Seleccionar reparación
            </label>

            <select
              id="reparacion"
              value={reparacionId}
              onChange={(evento) =>
                cambiarReparacion(evento.target.value)
              }
              disabled={cargando || guardando}
              className="w-full rounded-lg border border-slate-300 bg-white p-3"
            >
              <option value="">
                Seleccionar una reparación
              </option>

              {reparaciones.map((item) => (
                <option
                  key={item.id}
                  value={item.id}
                >
                  Reparación #{item.id} - {item.codigoIncidencia}
                </option>
              ))}
            </select>

            {cargando && (
              <p className="mt-3 text-sm text-slate-500">
                Consultando reparación...
              </p>
            )}

            {reparacion && (
              <div className="mt-5 rounded-xl bg-blue-50 p-5">
                <p className="text-sm font-bold text-sky-700">
                  REPARACIÓN SELECCIONADA
                </p>

                <h3 className="mt-2 text-xl font-bold">
                  Reparación #{reparacion.id}
                </h3>

                <p className="mt-2 text-slate-700">
                  <strong>Incidencia asociada:</strong>{' '}
                  {reparacion.codigoIncidencia}
                </p>

                <p className="mt-1 text-slate-700">
                  <strong>Máquina:</strong>{' '}
                  {reparacion.codigoMaquina}
                </p>

                <p className="mt-1 text-slate-700">
                  <strong>Estado:</strong>{' '}
                  {reparacion.estado}
                </p>
              </div>
            )}
          </section>

          <section className="rounded-xl bg-white p-6 shadow-sm">
            <h2 className="mb-5 text-lg font-bold text-slate-800">
              IDENTIFICACIÓN DEL REPUESTO
            </h2>

            <LectorRepuestos
              key={reparacionId}
              codigo={codigo}
              deshabilitado={guardando}
              consultando={consultando}
              catalogo={reparacion && repuestosCompatibles.length > 0 ? {
                opciones: repuestosCompatibles,
                codigo,
                seleccionar: actualizarIdentificacion,
                placeholder: "Seleccionar repuesto compatible",
              } : undefined}
              onCambiar={actualizarIdentificacion}
              onIdentificar={(texto) => actualizarIdentificacion(texto, true)}
            />
            {errorConsulta && <p role="alert" className="mt-3 font-medium text-red-700">{errorConsulta}</p>}
            {repuesto && <FichaRepuesto key={repuesto.codigo} repuesto={repuesto} />}
            {repuesto && reparacion && !repuestoValidado && (
              <p role="status" className="mt-3 font-medium text-red-700">
                El repuesto no es compatible con la máquina de esta reparación.
              </p>
            )}
            {repuesto && !reparacion && (
              <p role="status" className="mt-3 text-sm">Seleccioná una reparación para registrar el uso.</p>
            )}
          </section>


          <section className="rounded-xl bg-white p-5 shadow-sm sm:p-6">
            <h2 className="mb-5 text-lg font-bold text-on-surface">
              CANTIDAD UTILIZADA
            </h2>

            <label
              htmlFor="cantidad"
              className="mb-3 block text-base font-semibold"
            >
              Cantidad de unidades
            </label>

            <div className="flex items-center gap-3">
              <button
                type="button"
                aria-label="Restar una unidad"
                onClick={() => {
                  setCantidad(String(Math.max(1, cantidadNumerica - 1)))
                  setError('')
                }}
                disabled={
                  !repuestoValidado ||
                  !cantidadValida ||
                  cantidadNumerica <= 1 ||
                  guardando
                }
                className="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg border-2 border-primary bg-white text-2xl font-bold text-primary hover:bg-surface-container focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:opacity-40"
              >
                −
              </button>

              <input
                id="cantidad"
                type="number"
                min="1"
                max={repuesto?.stockDisponible}
                step="1"
                inputMode="numeric"
                value={cantidad}
                onChange={(evento) => {
                  setCantidad(evento.target.value)
                  setError('')
                }}
                disabled={!repuestoValidado || guardando}
                aria-invalid={
                  cantidad.trim() !== '' &&
                  (!cantidadValida || superaStock)
                }
                aria-describedby="cantidad-ayuda"
                placeholder="0"
                className="h-14 min-w-0 flex-1 rounded-lg border border-outline bg-surface-container-low px-2 text-center text-3xl font-bold tabular-nums text-on-surface focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-60"
              />

              <button
                type="button"
                aria-label="Sumar una unidad"
                onClick={() => {
                  setCantidad(String((cantidadValida ? cantidadNumerica : 0) + 1))
                  setError('')
                }}
                disabled={
                  !repuestoValidado ||
                  guardando ||
                  (cantidad.trim() !== '' && !cantidadValida) ||
                  (repuesto !== null &&
                    cantidadNumerica >= repuesto.stockDisponible)
                }
                className="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg border-2 border-primary bg-white text-2xl font-bold text-primary hover:bg-surface-container focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:opacity-40"
              >
                +
              </button>
            </div>

            {repuestoValidado && repuesto?.stockDisponible === 0 ? (
              <p
                id="cantidad-ayuda"
                role="status"
                className="mt-3 font-semibold text-[#A61B1B]"
              >
                No hay unidades disponibles para registrar otro consumo.
              </p>
            ) : superaStock ? (
              <p
                id="cantidad-ayuda"
                role="alert"
                className="mt-3 font-semibold text-[#A61B1B]"
              >
                La cantidad ingresada supera el stock disponible.
              </p>
            ) : cantidad.trim() !== '' && !cantidadValida ? (
              <p
                id="cantidad-ayuda"
                className="mt-3 font-semibold text-[#A61B1B]"
              >
                Ingresá un número entero mayor que cero.
              </p>
            ) : (
              <p id="cantidad-ayuda" className="mt-3 text-sm text-on-surface-variant">
                Podés usar los botones o escribir la cantidad manualmente.
              </p>
            )}
          </section>

          {reparacion &&
            repuesto &&
            repuestoValidado &&
            cantidadValida &&
            !superaStock && (
              <div className="rounded-xl border border-[#B8D7EB] bg-surface-container-low p-5">
                <h3 className="font-bold text-primary">
                  RESUMEN DEL CONSUMO
                </h3>

                <p className="mt-3">
                  <strong>Reparación:</strong> #{reparacion.id}
                </p>

                <p className="mt-1">
                  <strong>Repuesto:</strong> {repuesto.codigo}
                </p>

                <p className="mt-1">
                  <strong>Cantidad:</strong> {cantidadNumerica} unidades
                </p>

                <p className="mt-1">
                  <strong>Disponible estimado después del consumo:</strong>{' '}
                  {repuesto.stockDisponible - cantidadNumerica}
                </p>

                <p className="mt-3 text-sm text-on-surface-variant">
                  El stock será verificado nuevamente al registrar.
                </p>
              </div>
            )}

          <button
            type="submit"
            disabled={
              !reparacion ||
              !repuestoValidado ||
              !cantidadValida ||
              superaStock ||
              guardando
            }
            className="min-h-14 w-full rounded-lg bg-primary px-5 py-3 text-lg font-bold text-white shadow-sm hover:bg-[#004B76] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:bg-slate-400"
          >
            {guardando
              ? 'Registrando uso...'
              : 'Registrar uso'}
          </button>
        </form>

        {resultado && (
          <section className="rounded-xl border border-green-300 bg-green-50 p-6">
            <h2 className="text-xl font-bold text-green-800">
              Uso registrado correctamente
            </h2>

            <div className="mt-4 space-y-2 text-green-900">
              <p>
                <strong>Repuesto:</strong>{' '}
                {resultado.codigoRepuesto}
              </p>

              <p>
                <strong>Cantidad utilizada:</strong>{' '}
                {resultado.cantidad}
              </p>

              <p>
                <strong>Stock físico:</strong>{' '}
                {resultado.stockFisico}
              </p>

              <p>
                <strong>Stock disponible:</strong>{' '}
                {resultado.stockDisponible}
              </p>
            </div>

            {resultado.alertaUmbral && (
              <div className="mt-5 rounded-lg border border-amber-300 bg-amber-50 p-4 text-amber-800">
                <strong>Advertencia:</strong> el stock disponible
                alcanzó o quedó por debajo del umbral mínimo.
              </div>
            )}
          </section>
        )}
      </div>
    </main>
  )
}