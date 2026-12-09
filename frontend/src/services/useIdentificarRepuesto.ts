import { useEffect, useRef, useState } from 'react'
import { extraerCodigoRepuesto } from './codigosRepuesto'
import { HttpError, obtenerRepuesto } from './repuestosApi'
import type { Repuesto } from '../types/repuestos'

export function useIdentificarRepuesto() {
  const [codigo, setCodigo] = useState('')
  const [repuesto, setRepuesto] = useState<Repuesto | null>(null)
  const [consultando, setConsultando] = useState(false)
  const [errorConsulta, setErrorConsulta] = useState('')
  const solicitud = useRef<AbortController | null>(null)

  useEffect(() => () => solicitud.current?.abort(), [])

  function cambiarCodigo(texto: string) {
    solicitud.current?.abort()
    setCodigo(texto)
    setRepuesto(null)
    setErrorConsulta('')
    setConsultando(false)
  }

  async function identificar(texto: string) {
    const codigoLeido = extraerCodigoRepuesto(texto)
    cambiarCodigo(codigoLeido ?? texto)
    if (!codigoLeido) {
      setErrorConsulta('Ingresá un código de repuesto válido o volvé a leer la etiqueta.')
      return
    }

    const peticion = new AbortController()
    solicitud.current = peticion
    setConsultando(true)
    try {
      const detalle = await obtenerRepuesto(codigoLeido, peticion.signal)
      if (!peticion.signal.aborted) setRepuesto(detalle)
    } catch (fallo) {
      if (peticion.signal.aborted) return
      if (fallo instanceof HttpError) {
        setErrorConsulta(fallo.status === 404 ? 'No se encontró un repuesto con ese código.' : fallo.message)
      } else {
        setErrorConsulta('No se pudo consultar el catálogo. Revisá la conexión y volvé a validar.')
      }
    } finally {
      if (!peticion.signal.aborted) setConsultando(false)
    }
  }

  return { codigo, repuesto, setRepuesto, consultando, errorConsulta, cambiarCodigo, identificar }
}
