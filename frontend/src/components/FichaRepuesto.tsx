import { useState } from 'react'
import { obtenerQrRepuesto } from '../services/repuestosApi'
import type { Repuesto } from '../types/repuestos'

export default function FichaRepuesto({ repuesto }: { repuesto: Repuesto }) {
  const [descargando, setDescargando] = useState(false)
  const [error, setError] = useState('')

  async function descargarEtiqueta() {
    setDescargando(true)
    setError('')
    try {
      const imagen = await obtenerQrRepuesto(repuesto.codigo)
      const url = URL.createObjectURL(imagen)
      const enlace = document.createElement('a')
      enlace.href = url
      enlace.download = `qr-repuesto-${repuesto.codigo}.png`
      enlace.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch {
      setError('No se pudo descargar la etiqueta. Revisá la conexión e intentá de nuevo.')
    } finally {
      setDescargando(false)
    }
  }

  return (
    <section aria-label="Repuesto identificado" className="mt-5 rounded-xl bg-blue-50 p-4 sm:p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="text-xl font-bold break-words">{repuesto.nombre}</h3>
          <p className="mt-1 break-all font-mono text-sm text-slate-700">{repuesto.codigo}</p>
        </div>
        <button
          type="button"
          onClick={descargarEtiqueta}
          disabled={descargando}
          className="min-h-12 rounded-lg border border-primary px-3 text-sm font-bold text-primary hover:bg-white focus-visible:outline-2 focus-visible:outline-primary disabled:opacity-60"
        >
          {descargando ? 'Descargando…' : 'Descargar QR'}
        </button>
      </div>
      {error && <p role="alert" className="mt-2 text-sm text-red-700">{error}</p>}
      <p className="mt-3 break-words text-slate-700">{repuesto.descripcion || 'Sin descripción'}</p>
      <dl className="mt-4 grid grid-cols-2 gap-x-4 gap-y-3 border-y border-[#B8D7EB] py-3 sm:grid-cols-4">
        {[
          ['Stock disponible', repuesto.stockDisponible],
          ['Stock físico', repuesto.stockFisico],
          ['Stock reservado', repuesto.stockReservado],
          ['Umbral mínimo', repuesto.umbralMinimo],
        ].map(([etiqueta, valor]) => (
          <div key={etiqueta}>
            <dt className="text-sm font-semibold text-slate-700">{etiqueta}</dt>
            <dd className="text-xl font-bold tabular-nums">{valor}</dd>
          </div>
        ))}
      </dl>
      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        <div>
          <h4 className="font-semibold">Ubicación</h4>
          <p className="break-words text-slate-700">{repuesto.ubicacion?.codigo ?? 'Sin ubicación'}</p>
          {repuesto.ubicacion?.descripcion && (
            <p className="break-words text-slate-700">{repuesto.ubicacion.descripcion}</p>
          )}
        </div>
        <div>
          <h4 className="font-semibold">Máquinas compatibles</h4>
          {repuesto.maquinasCompatibles.length === 0 ? (
            <p className="text-slate-700">Sin máquinas asociadas</p>
          ) : (
            <ul className="space-y-1 text-slate-700">
              {repuesto.maquinasCompatibles.map((maquina) => (
                <li className="break-words" key={maquina.codigo}>
                  {maquina.nombre} <span className="inline-block max-w-full break-words text-sm">({maquina.codigo})</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  )
}
