import type { Repuesto as RepuestoStock } from './pedidos'

export interface Repuesto extends Omit<RepuestoStock, 'ubicacion' | 'lote'> {
  descripcion: string | null
  lote: string | null
  ubicacion: { codigo: string; descripcion: string | null } | null
  maquinasCompatibles: { codigo: string; nombre: string; tag: string }[]
}

export interface Reparacion {
  id: number
  incidenciaId: number
  codigoIncidencia: string
  codigoMaquina: string
  estado: string
}

export interface UsoRepuestoRequest {
  codigoRepuesto: string
  cantidad: number
}

export interface UsoRepuestoResponse {
  reparacionId: number
  codigoRepuesto: string
  cantidad: number
  stockFisico: number
  stockDisponible: number
  alertaUmbral: boolean
}

export interface ErrorResponse {
  mensaje: string
}
