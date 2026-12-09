import { useEffect, useEffectEvent, useId, useState } from 'react'
import { Html5Qrcode } from 'html5-qrcode'
import { extraerCodigoRepuesto, FORMATOS_REPUESTO } from '../services/codigosRepuesto'

interface EscanerQRProps {
  tipo?: 'maquina' | 'repuesto'
  onDetectar: (codigo: string) => void
  onCerrar: () => void
}

function extraerCodigoMaquina(contenido: string): string | null {
  const valor = contenido.trim()
  if (!valor) return null
  if (/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(valor)) return valor

  try {
    const url = new URL(valor)
    const partes = url.pathname.split('/').filter(Boolean)
    if (['http:', 'https:'].includes(url.protocol) && partes.at(-2) === 'maquinas') {
      const codigo = decodeURIComponent(partes.at(-1) ?? '')
      return codigo && !codigo.includes('/') ? codigo : null
    }
  } catch {
    return null
  }
  return null
}

export default function EscanerQR({ tipo = 'maquina', onDetectar, onCerrar }: EscanerQRProps) {
  const id = useId()
  const alDetectar = useEffectEvent(onDetectar)
  const [error, setError] = useState('')
  const [iniciando, setIniciando] = useState(true)

  useEffect(() => {
    let desmontado = false
    let detectado = false
    let lector: Html5Qrcode | undefined

    async function iniciar() {
      // Evita abrir la cámara durante el primer montaje de prueba de React.
      await Promise.resolve()
      if (desmontado) return

      try {
        lector = new Html5Qrcode(id, tipo === 'repuesto'
          ? { formatsToSupport: FORMATOS_REPUESTO, verbose: false }
          : undefined)
        await lector.start(
          { facingMode: 'environment' },
          { fps: 10 },
          (texto) => {
            if (desmontado || detectado) return
            const codigo = tipo === 'maquina' ? extraerCodigoMaquina(texto) : extraerCodigoRepuesto(texto)
            if (!codigo) {
              setError(tipo === 'maquina'
                ? 'El QR no corresponde a una máquina válida.'
                : 'La etiqueta no contiene un código de repuesto válido.')
              return
            }
            detectado = true
            alDetectar(codigo)
          },
          () => {},
        )
      } catch {
        if (!desmontado) setError('No se pudo abrir la cámara. Verificá los permisos del navegador.')
      } finally {
        if (!desmontado) setIniciando(false)
      }
    }

    const inicio = iniciar()
    return () => {
      desmontado = true
      void inicio.then(async () => {
        if (lector?.isScanning) await lector.stop()
      }).catch(() => {})
    }
  }, [id, tipo])

  return (
    <section className="rounded-xl border border-[#D5E2EF] bg-white p-4 sm:p-5">
      <h2 className="text-xl font-bold">
        {tipo === 'maquina' ? 'Escanear QR de máquina' : 'Escanear etiqueta del repuesto'}
      </h2>
      <p className="mt-2 text-sm text-on-surface-variant">
        {tipo === 'maquina'
          ? 'Apuntá la cámara al código QR pegado en la máquina.'
          : 'Encuadrá el QR o el código de barras completo y mantené la cámara quieta.'}
      </p>
      <div
        id={id}
        className={`mx-auto mt-4 overflow-hidden rounded-lg ${tipo === 'maquina' ? 'max-w-md' : 'max-w-2xl'}`}
      />
      {iniciando && <p role="status" className="mt-3 text-center">Iniciando cámara…</p>}
      {error && <p role="alert" className="mt-3 text-sm text-red-700">{error}</p>}
      <button
        type="button"
        onClick={onCerrar}
        className="mt-4 min-h-12 w-full rounded-lg border border-primary px-4 font-bold text-primary hover:bg-surface-container focus-visible:outline-2 focus-visible:outline-primary"
      >
        Cancelar escaneo
      </button>
    </section>
  )
}
