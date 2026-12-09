import { useEffect, useState } from 'react'
import FormularioUsuario, { type AccionUsuario } from '../components/FormularioUsuario'
import type { Usuario } from '../services/authApi'
import { ErrorUsuarios, listarUsuarios, rolesUsuario, type FiltrosUsuarios } from '../services/usuariosApi'

const filtrosIniciales: FiltrosUsuarios = { q: '', rol: '', activo: '' }
const campo = 'min-h-12 w-full min-w-0 rounded-lg border border-outline bg-white px-3 py-2 text-base focus-visible:outline-2 focus-visible:outline-primary'
const boton = 'inline-flex min-h-11 items-center justify-center rounded-lg px-3 text-sm font-semibold focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary'
const acciones: { tipo: 'editar' | 'contrasena'; texto: string }[] = [
  { tipo: 'editar', texto: 'Editar' },
  { tipo: 'contrasena', texto: 'Restablecer contraseña' },
]
type EstadoListado =
  | { tipo: 'cargando' }
  | { tipo: 'error'; mensaje: string }
  | { tipo: 'listo'; usuarios: Usuario[] }

export default function GestionUsuarios({
  usuarioActual, onActualizarPerfil, onSesionInvalida,
}: {
  usuarioActual: Usuario
  onActualizarPerfil: (usuario: Usuario) => void
  onSesionInvalida: () => void
}) {
  const [campos, setCampos] = useState<FiltrosUsuarios>(filtrosIniciales)
  const [filtros, setFiltros] = useState<FiltrosUsuarios>(filtrosIniciales)
  const [estado, setEstado] = useState<EstadoListado>({ tipo: 'cargando' })
  const [mensaje, setMensaje] = useState('')
  const [accion, setAccion] = useState<AccionUsuario | null>(null)

  useEffect(() => {
    const controlador = new AbortController()
    const { signal } = controlador
    listarUsuarios(filtros, signal)
      .then((usuarios) => {
        if (!signal.aborted) setEstado({ tipo: 'listo', usuarios })
      })
      .catch((error: unknown) => {
        if (signal.aborted) return
        if (error instanceof ErrorUsuarios && error.status === 401) {
          onSesionInvalida()
        } else {
          setEstado({
            tipo: 'error',
            mensaje: error instanceof Error ? error.message : 'No se pudo cargar la lista.',
          })
        }
      })
    return () => controlador.abort()
  }, [filtros, onSesionInvalida])

  function consultar(filtro: FiltrosUsuarios) {
    setEstado({ tipo: 'cargando' })
    setFiltros({ ...filtro })
  }

  function guardar(usuario: Usuario, realizada: AccionUsuario) {
    setAccion(null)
    if (usuario.id === usuarioActual.id) {
      if (realizada.tipo === 'contrasena') {
        onSesionInvalida()
        return
      }
      onActualizarPerfil(usuario)
    }
    const etiqueta = {
      alta: 'Usuario creado.',
      editar: 'Datos guardados.',
      contrasena: 'Contraseña restablecida.',
      estado: usuario.activo ? 'Cuenta habilitada.' : 'Cuenta inhabilitada.',
    }[realizada.tipo]
    setMensaje(`${etiqueta} Legajo ${usuario.legajo}.`)
    consultar(filtros)
  }

  return (
    <main className="mx-auto max-w-6xl space-y-5 px-4 py-6 text-on-surface sm:px-6 sm:py-8">
      <header className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-bold sm:text-3xl">Gestión de usuarios</h1>
        <button
          type="button"
          onClick={() => { setMensaje(''); setAccion({ tipo: 'alta' }) }}
          className={`${boton} min-h-12 bg-primary px-4 text-base text-white hover:bg-[#004B76]`}
        >
          Nuevo usuario
        </button>
      </header>

      <form
        onSubmit={(evento) => { evento.preventDefault(); consultar(campos) }}
        className="grid gap-3 rounded-xl bg-white p-4 sm:grid-cols-2 lg:grid-cols-[minmax(0,2fr)_1fr_1fr_auto] lg:items-end"
      >
        <label className="block space-y-1 font-semibold">
          Legajo o nombre
          <input
            type="search"
            value={campos.q}
            maxLength={120}
            onChange={(evento) => setCampos({ ...campos, q: evento.target.value })}
            className={campo}
          />
        </label>
        <div className="space-y-1 font-semibold">
          <label htmlFor="usuarios-filtro-rol" className="block">Rol</label>
          <select
            id="usuarios-filtro-rol"
            value={campos.rol}
            onChange={(evento) => setCampos({ ...campos, rol: evento.target.value as FiltrosUsuarios['rol'] })}
            className={campo}
          >
            <option value="">Todos los roles</option>
            {Object.entries(rolesUsuario).map(([valor, nombre]) => <option key={valor} value={valor}>{nombre}</option>)}
          </select>
        </div>
        <div className="space-y-1 font-semibold">
          <label htmlFor="usuarios-filtro-estado" className="block">Estado</label>
          <select
            id="usuarios-filtro-estado"
            value={campos.activo}
            onChange={(evento) => setCampos({ ...campos, activo: evento.target.value as FiltrosUsuarios['activo'] })}
            className={campo}
          >
            <option value="">Todos los estados</option>
            <option value="true">Activos</option>
            <option value="false">Inactivos</option>
          </select>
        </div>
        <button type="submit" className={`${boton} min-h-12 bg-primary px-5 text-base text-white hover:bg-[#004B76]`}>
          Buscar
        </button>
      </form>

      {mensaje && <p role="status" className="rounded-lg bg-green-50 p-4 text-green-900">{mensaje}</p>}
      {estado.tipo === 'cargando' && <p role="status" className="rounded-xl bg-white p-5">Cargando usuarios…</p>}
      {estado.tipo === 'error' && (
        <div className="rounded-xl bg-white p-5">
          <p role="alert" className="text-red-800">{estado.mensaje}</p>
          <button type="button" className={`${boton} mt-2 border border-primary text-primary`} onClick={() => consultar(filtros)}>
            Reintentar
          </button>
        </div>
      )}
      {estado.tipo === 'listo' && (estado.usuarios.length === 0 ? (
        <p role="status" className="rounded-xl bg-white p-5">No hay usuarios para esos filtros.</p>
      ) : (
        <div className="rounded-xl bg-white">
          <table aria-label="Usuarios" className="block w-full text-left lg:table lg:table-fixed">
            <thead className="sr-only lg:not-sr-only lg:table-header-group">
              <tr className="border-b border-slate-200 text-sm text-on-surface-variant">
                <th scope="col" className="w-24 px-4 py-3">Legajo</th>
                <th scope="col" className="w-[32%] px-4 py-3">Nombre y correo</th>
                <th scope="col" className="w-36 px-4 py-3">Rol</th>
                <th scope="col" className="w-28 px-4 py-3">Estado</th>
                <th scope="col" className="px-4 py-3">Acciones</th>
              </tr>
            </thead>
            <tbody className="block lg:table-row-group">
              {estado.usuarios.map((usuario) => (
                <tr key={usuario.id} className="grid grid-cols-2 gap-x-3 border-b border-slate-200 p-4 last:border-0 lg:table-row lg:p-0">
                  <td className="col-span-2 row-start-2 py-1 text-sm tabular-nums text-on-surface-variant lg:px-4 lg:py-3">
                    <span className="lg:hidden">Legajo </span>{usuario.legajo}
                  </td>
                  <td className="col-span-2 row-start-1 min-w-0 lg:px-4 lg:py-3">
                    <p className="break-words font-semibold">{usuario.nombre}</p>
                    <p className="break-all text-sm text-on-surface-variant">{usuario.email}</p>
                  </td>
                  <td className="py-1 text-sm lg:px-4 lg:py-3">{rolesUsuario[usuario.rol]}</td>
                  <td className="py-1 text-sm lg:px-4 lg:py-3">
                    <span className={`rounded-full px-2 py-1 font-medium ${usuario.activo ? 'bg-green-50 text-green-800' : 'bg-slate-100 text-slate-700'}`}>
                      {usuario.activo ? 'Activo' : 'Inactivo'}
                    </span>
                  </td>
                  <td className="col-span-2 lg:px-4 lg:py-3">
                    <div className="flex flex-wrap gap-1.5">
                      {acciones.map(({ tipo, texto }) => (
                        <button
                          key={tipo}
                          type="button"
                          aria-label={`${texto} · ${usuario.legajo}`}
                          onClick={() => { setMensaje(''); setAccion({ tipo, usuario }) }}
                          className={`${boton} border border-outline text-primary hover:bg-surface-container`}
                        >
                          {texto}
                        </button>
                      ))}
                      {usuario.id === usuarioActual.id ? (
                        <span className="inline-flex min-h-11 items-center px-2 text-sm text-on-surface-variant">Tu cuenta</span>
                      ) : (
                        <button
                          type="button"
                          aria-label={`${usuario.activo ? 'Inhabilitar' : 'Habilitar'} · ${usuario.legajo}`}
                          onClick={() => { setMensaje(''); setAccion({ tipo: 'estado', usuario }) }}
                          className={`${boton} border border-outline hover:bg-surface-container ${usuario.activo ? 'text-red-800' : 'text-primary'}`}
                        >
                          {usuario.activo ? 'Inhabilitar' : 'Habilitar'}
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
      {accion && (
        <FormularioUsuario
          accion={accion}
          usuarioActual={usuarioActual.id}
          onCerrar={() => setAccion(null)}
          onGuardado={guardar}
          onSesionInvalida={onSesionInvalida}
        />
      )}
    </main>
  )
}
