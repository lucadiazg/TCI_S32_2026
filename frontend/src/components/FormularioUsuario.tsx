import { useEffect, useId, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import type { RolUsuario, Usuario } from '../services/authApi'
import {
  cambiarEstadoUsuario, crearUsuario, editarUsuario, ErrorUsuarios, restablecerContrasenaUsuario, rolesUsuario,
} from '../services/usuariosApi'

export type AccionUsuario =
  | { tipo: 'alta' }
  | { tipo: 'editar' | 'contrasena' | 'estado'; usuario: Usuario }

const campo = 'min-h-12 w-full rounded-lg border border-outline bg-white px-3 py-2 text-base focus-visible:outline-2 focus-visible:outline-primary disabled:bg-slate-100'
const boton = 'min-h-12 rounded-lg px-4 font-semibold focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:opacity-60'

export default function FormularioUsuario({
  accion, usuarioActual, onCerrar, onGuardado, onSesionInvalida,
}: {
  accion: AccionUsuario
  usuarioActual: number
  onCerrar: () => void
  onGuardado: (usuario: Usuario, accion: AccionUsuario) => void
  onSesionInvalida: () => void
}) {
  const usuario = accion.tipo === 'alta' ? null : accion.usuario
  const datosPersonales = accion.tipo === 'alta' || accion.tipo === 'editar'
  const pideContrasena = accion.tipo === 'alta' || accion.tipo === 'contrasena'
  const [rol, setRol] = useState<RolUsuario>(usuario?.rol ?? 'operario')
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState('')
  const dialogo = useRef<HTMLDialogElement>(null)
  const tituloId = useId()
  const cambioRol = accion.tipo === 'editar' && rol !== usuario?.rol
  const accionEstado = usuario?.activo ? 'Inhabilitar' : 'Habilitar'
  const titulo = {
    alta: 'Nuevo usuario',
    editar: 'Editar usuario',
    contrasena: 'Restablecer contraseña',
    estado: `${accionEstado} cuenta`,
  }[accion.tipo]

  useEffect(() => {
    const elemento = dialogo.current
    elemento?.showModal()
    return () => elemento?.close()
  }, [])

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    if (guardando) return

    const formulario = new FormData(evento.currentTarget)
    const datos = {
      nombre: String(formulario.get('nombre') ?? '').trim(),
      email: String(formulario.get('email') ?? '').trim(),
      rol,
    }
    const password = String(formulario.get('password') ?? '')
    if (pideContrasena && (!password.trim() || password !== formulario.get('confirmacion'))) {
      setError('Ingresá la misma contraseña en ambos campos.')
      return
    }

    setError('')
    setGuardando(true)
    try {
      let respuesta: Usuario
      switch (accion.tipo) {
        case 'alta':
          respuesta = await crearUsuario({ ...datos, legajo: String(formulario.get('legajo')), password })
          break
        case 'editar':
          respuesta = await editarUsuario(accion.usuario.id, datos)
          break
        case 'contrasena':
          respuesta = await restablecerContrasenaUsuario(accion.usuario.id, password)
          break
        case 'estado':
          respuesta = await cambiarEstadoUsuario(accion.usuario.id, !accion.usuario.activo)
          break
      }
      onGuardado(respuesta, accion)
    } catch (fallo) {
      if (fallo instanceof ErrorUsuarios && fallo.status === 401) onSesionInvalida()
      else setError(fallo instanceof Error ? fallo.message : 'No se pudo guardar el cambio.')
    } finally {
      setGuardando(false)
    }
  }

  return (
    <dialog
      ref={dialogo}
      aria-labelledby={tituloId}
      onCancel={(evento) => {
        evento.preventDefault()
        if (!guardando) onCerrar()
      }}
      className="m-auto max-h-[90dvh] w-[calc(100%_-_2rem)] max-w-lg overflow-auto rounded-xl bg-white p-5 text-on-surface shadow-xl backdrop:bg-slate-950/55 sm:p-6"
    >
      <h2 id={tituloId} className="text-xl font-bold">{titulo}</h2>
      {usuario && (
        <p className="mt-2 break-words text-on-surface-variant">{usuario.nombre} · Legajo {usuario.legajo}</p>
      )}

      <form onSubmit={guardar} className="mt-5 space-y-4">
        <fieldset disabled={guardando} className="min-w-0 space-y-4">
          {accion.tipo === 'alta' && (
            <label className="block space-y-1 font-semibold">
              Legajo
              <input name="legajo" required inputMode="numeric" pattern="[0-9]{5}" maxLength={5} className={campo} />
              <span className="block text-sm font-normal text-on-surface-variant">Ingresá los cinco dígitos del legajo.</span>
            </label>
          )}
          {datosPersonales && (
            <>
              <label className="block space-y-1 font-semibold">
                Nombre y apellido
                <input name="nombre" required maxLength={120} autoComplete="off" defaultValue={usuario?.nombre} className={campo} />
              </label>
              <label className="block space-y-1 font-semibold">
                Correo electrónico
                <input name="email" type="email" required maxLength={254} autoComplete="off" defaultValue={usuario?.email} className={campo} />
              </label>
              <div className="space-y-1 font-semibold">
                <label htmlFor="usuario-form-rol" className="block">Rol</label>
                <select
                  id="usuario-form-rol"
                  name="rol"
                  value={rol}
                  onChange={(evento) => setRol(evento.target.value as RolUsuario)}
                  disabled={usuario?.id === usuarioActual}
                  className={campo}
                >
                  {Object.entries(rolesUsuario).map(([valor, etiqueta]) => (
                    <option key={valor} value={valor}>{etiqueta}</option>
                  ))}
                </select>
              </div>
              {cambioRol && (
                <label className="flex items-start gap-3 rounded-lg bg-blue-50 p-3">
                  <input key={rol} type="checkbox" required className="mt-1 size-4 accent-primary" />
                  Confirmo cambiar el rol a {rolesUsuario[rol]}. Los permisos cambian de inmediato.
                </label>
              )}
            </>
          )}
          {pideContrasena && (
            <>
              {accion.tipo === 'contrasena' && (
                <p className="text-on-surface-variant">Al confirmar, se cerrarán las sesiones de esta cuenta.</p>
              )}
              <label className="block space-y-1 font-semibold">
                {accion.tipo === 'alta' ? 'Contraseña inicial' : 'Nueva contraseña'}
                <input name="password" type="password" autoComplete="new-password" required maxLength={128} className={campo} />
              </label>
              <label className="block space-y-1 font-semibold">
                Repetir contraseña
                <input name="confirmacion" type="password" autoComplete="new-password" required maxLength={128} className={campo} />
              </label>
            </>
          )}
          {accion.tipo === 'estado' && (
            <p className="text-on-surface-variant">
              {usuario?.activo
                ? 'Se cerrarán las sesiones de esta cuenta y quedará sin acceso. Su historial se conservará.'
                : 'La cuenta podrá volver a ingresar con su contraseña.'}
            </p>
          )}
        </fieldset>
        {error && <p role="alert" className="rounded-lg bg-red-50 p-3 text-red-800">{error}</p>}
        <div className="grid gap-2 sm:flex sm:justify-end">
          <button type="button" className={`${boton} border border-outline hover:bg-slate-50`} disabled={guardando} onClick={onCerrar}>
            Cancelar
          </button>
          <button
            type="submit"
            disabled={guardando}
            className={`${boton} text-white ${accion.tipo === 'estado' && usuario?.activo ? 'bg-red-700 hover:bg-red-800' : 'bg-primary hover:bg-[#004B76]'}`}
          >
            {guardando ? 'Guardando…' : accion.tipo === 'editar' ? 'Guardar cambios' : accion.tipo === 'alta' ? 'Crear usuario' : titulo}
          </button>
        </div>
      </form>
    </dialog>
  )
}
