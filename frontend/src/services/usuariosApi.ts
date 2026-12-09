import { obtenerToken, type RolUsuario, type Usuario } from './authApi'

const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8001').replace(/\/$/, '')
const rutaUsuarios = '/api/usuarios'

export const rolesUsuario: Record<RolUsuario, string> = {
  operario: 'Operario',
  mantenimiento: 'Mantenimiento',
  encargado: 'Encargado',
  gerencia: 'Gerencia',
}

export type FiltrosUsuarios = { q: string; rol: RolUsuario | ''; activo: 'true' | 'false' | '' }
type PerfilUsuario = Pick<Usuario, 'nombre' | 'email' | 'rol'>

export class ErrorUsuarios extends Error {
  status: number

  constructor(status: number, mensaje: string) {
    super(mensaje)
    this.status = status
  }
}

async function solicitar<T>(ruta: string, opciones: RequestInit = {}): Promise<T> {
  const token = obtenerToken()
  if (!token) throw new ErrorUsuarios(401, 'Volvé a iniciar sesión.')

  let respuesta: Response
  try {
    respuesta = await fetch(`${API_URL}${rutaUsuarios}${ruta}`, {
      ...opciones,
      headers: {
        Authorization: `Bearer ${token}`,
        ...(opciones.body ? { 'Content-Type': 'application/json' } : {}),
      },
    })
  } catch (error) {
    if (opciones.signal?.aborted) throw error
    throw new Error('No se pudo conectar con la API. Revisá la conexión y reintentá.')
  }

  if (!respuesta.ok) {
    const datos = await respuesta.json().catch(() => null)
    const mensajesValidacion: Record<string, string> = {
      legajo: 'El legajo debe tener cinco dígitos.',
      nombre: 'Ingresá un nombre de hasta 120 caracteres.',
      email: 'Ingresá un correo electrónico válido.',
      password: 'Ingresá una contraseña de hasta 128 caracteres.',
    }
    const campo = Array.isArray(datos?.detail) ? datos.detail[0]?.loc?.at(-1) : undefined
    const mensaje = respuesta.status === 422
      ? mensajesValidacion[campo] ?? 'Revisá los campos del formulario.'
      : typeof datos?.detail === 'string' ? datos.detail : 'No se pudo completar la operación.'
    throw new ErrorUsuarios(respuesta.status, mensaje)
  }
  return respuesta.json()
}

export function listarUsuarios(filtros: FiltrosUsuarios, signal: AbortSignal) {
  const parametros = new URLSearchParams()
  if (filtros.q.trim()) parametros.set('q', filtros.q.trim())
  if (filtros.rol) parametros.set('rol', filtros.rol)
  if (filtros.activo) parametros.set('activo', filtros.activo)
  return solicitar<Usuario[]>(parametros.size ? `?${parametros}` : '', { signal })
}

export function crearUsuario(datos: PerfilUsuario & { legajo: string; password: string }) {
  return solicitar<Usuario>('', { method: 'POST', body: JSON.stringify(datos) })
}

export function editarUsuario(id: number, datos: PerfilUsuario) {
  return solicitar<Usuario>(`/${id}`, { method: 'PATCH', body: JSON.stringify(datos) })
}

export function cambiarEstadoUsuario(id: number, activo: boolean) {
  return solicitar<Usuario>(`/${id}/estado`, { method: 'PATCH', body: JSON.stringify({ activo }) })
}

export function restablecerContrasenaUsuario(id: number, password: string) {
  return solicitar<Usuario>(`/${id}/contrasena`, { method: 'PATCH', body: JSON.stringify({ password }) })
}
