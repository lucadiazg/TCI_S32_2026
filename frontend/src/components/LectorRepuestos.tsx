import { useEffect, useId, useRef, useState } from 'react'
import type { ChangeEvent, KeyboardEvent } from 'react'
import { Html5Qrcode } from 'html5-qrcode'
import { Camera, ImagePlus, ScanLine } from 'lucide-react'
import EscanerQR from './EscanerQR'
import SelectorCatalogo from './SelectorCatalogo'
import { FORMATOS_REPUESTO } from '../services/codigosRepuesto'
import type { OpcionCatalogo } from '../services/repuestosApi'

const boton = 'inline-flex min-h-12 items-center justify-center gap-2 rounded-lg border border-primary px-3 py-2 text-sm font-bold text-primary hover:bg-surface-container focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:opacity-50'
const tiposImagen = ['image/jpeg', 'image/png', 'image/webp']

interface LectorRepuestosProps {
  codigo: string
  deshabilitado: boolean
  consultando: boolean
  onCambiar: (codigo: string) => void
  onIdentificar: (codigo: string) => void
  catalogo?: {
    opciones: OpcionCatalogo[]
    codigo: string
    seleccionar: (codigo: string) => void
    placeholder: string
  }
}

async function prepararImagen(archivo: File): Promise<File> {
  if ((archivo.type && !tiposImagen.includes(archivo.type)) || archivo.size === 0) {
    throw new Error('Elegí una imagen válida en formato JPG, PNG o WebP.')
  }
  if (archivo.size > 15 * 1024 * 1024) {
    throw new Error('La imagen supera los 15 MB. Elegí una más liviana.')
  }

  const url = URL.createObjectURL(archivo)
  const imagen = new Image()
  try {
    imagen.src = url
    await imagen.decode()
  } catch {
    throw new Error('El archivo no se pudo abrir como imagen.')
  } finally {
    URL.revokeObjectURL(url)
  }

  const ladoMayor = Math.max(imagen.naturalWidth, imagen.naturalHeight)
  if (ladoMayor <= 2400) return archivo

  const escala = 2400 / ladoMayor
  const lienzo = document.createElement('canvas')
  lienzo.width = Math.max(1, Math.round(imagen.naturalWidth * escala))
  lienzo.height = Math.max(1, Math.round(imagen.naturalHeight * escala))
  const contexto = lienzo.getContext('2d')
  if (!contexto) throw new Error('No se pudo preparar la imagen. Probá con una foto más chica.')
  contexto.drawImage(imagen, 0, 0, lienzo.width, lienzo.height)
  const imagenReducida = await new Promise<Blob | null>((resolver) => lienzo.toBlob(resolver, 'image/png'))
  if (!imagenReducida) throw new Error('No se pudo preparar la imagen. Probá con una foto más chica.')
  return new File([imagenReducida], 'etiqueta.png', { type: 'image/png' })
}

export default function LectorRepuestos({
  codigo, deshabilitado, consultando, onCambiar, onIdentificar, catalogo,
}: LectorRepuestosProps) {
  const id = useId()
  const idImagen = `lector-imagen-${id}`
  const archivoRef = useRef<HTMLInputElement>(null)
  const fotoRef = useRef<HTMLInputElement>(null)
  const camaraRef = useRef<HTMLButtonElement>(null)
  const lectorImagen = useRef<Html5Qrcode | null>(null)
  const vigente = useRef(false)
  const [camara, setCamara] = useState(false)
  const [leyendo, setLeyendo] = useState(false)
  const [error, setError] = useState('')
  const ocupado = deshabilitado || leyendo || camara

  useEffect(() => {
    vigente.current = true
    return () => { vigente.current = false }
  }, [])

  function enviar(texto: string) {
    setError('')
    onIdentificar(texto)
  }

  function validarConEnter(evento: KeyboardEvent<HTMLInputElement>) {
    if (evento.key === 'Enter') {
      evento.preventDefault()
      if (!ocupado && !consultando && codigo.trim()) enviar(codigo)
    }
  }

  async function leerImagen(evento: ChangeEvent<HTMLInputElement>) {
    const archivo = evento.currentTarget.files?.[0]
    evento.currentTarget.value = ''
    if (!archivo) return

    onCambiar('')
    setError('')
    setLeyendo(true)
    try {
      const imagen = await prepararImagen(archivo)
      if (!vigente.current) return

      // El lector busca este elemento durante la decodificación, aunque la pantalla cambie.
      const contenedor = document.createElement('div')
      contenedor.id = idImagen
      contenedor.hidden = true
      document.body.append(contenedor)
      let texto: string
      try {
        lectorImagen.current ??= new Html5Qrcode(idImagen, { formatsToSupport: FORMATOS_REPUESTO, verbose: false })
        texto = await lectorImagen.current.scanFile(imagen, false)
      } catch {
        throw new Error('No pudimos leer un QR o Code 128. Probá con la etiqueta completa, enfocada y con buena luz.')
      } finally {
        contenedor.remove()
      }
      if (vigente.current) enviar(texto)
    } catch (fallo) {
      if (vigente.current && fallo instanceof Error) setError(fallo.message)
    } finally {
      if (vigente.current) setLeyendo(false)
    }
  }

  return (
    <div className="mt-4 space-y-3">
      {catalogo && (
        <SelectorCatalogo
          opciones={catalogo.opciones}
          seleccionados={catalogo.codigo ? [catalogo.codigo] : []}
          onChange={(codigos) => {
            setError('')
            catalogo.seleccionar(codigos[0] ?? '')
          }}
          disabled={ocupado}
          placeholder={catalogo.placeholder}
        />
      )}
      <div className="grid gap-2 sm:grid-cols-3">
        <button
          ref={camaraRef}
          className={boton}
          type="button"
          disabled={ocupado}
          onClick={() => {
            onCambiar('')
            setError('')
            setCamara(true)
          }}
        >
          <ScanLine aria-hidden="true" size={18} /> Escanear etiqueta
        </button>
        <button className={boton} type="button" disabled={ocupado} onClick={() => fotoRef.current?.click()}>
          <Camera aria-hidden="true" size={18} /> Tomar foto
        </button>
        <button className={boton} type="button" disabled={ocupado} onClick={() => archivoRef.current?.click()}>
          <ImagePlus aria-hidden="true" size={18} /> Cargar imagen
        </button>
      </div>
      <input ref={fotoRef} hidden type="file" capture="environment" accept="image/jpeg,image/png,image/webp" onChange={leerImagen} />
      <input ref={archivoRef} hidden type="file" accept="image/jpeg,image/png,image/webp" onChange={leerImagen} />
      {camara && (
        <EscanerQR
          tipo="repuesto"
          onDetectar={(detectado) => {
            setCamara(false)
            enviar(detectado)
          }}
          onCerrar={() => {
            setCamara(false)
            requestAnimationFrame(() => camaraRef.current?.focus())
          }}
        />
      )}
      <label htmlFor={id} className="block font-semibold">Código del repuesto</label>
      <div className="grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto]">
        <input
          id={id}
          value={codigo}
          type="text"
          autoComplete="off"
          autoCapitalize="none"
          spellCheck={false}
          disabled={ocupado}
          onKeyDown={validarConEnter}
          onChange={(evento) => {
            setError('')
            onCambiar(evento.target.value)
          }}
          className="min-h-12 min-w-0 rounded-lg border border-outline bg-white px-3 text-base focus-visible:outline-2 focus-visible:outline-primary"
        />
        <button
          type="button"
          onClick={() => enviar(codigo)}
          disabled={ocupado || consultando || !codigo.trim()}
          className="min-h-12 rounded-lg bg-primary px-5 text-base font-bold text-white hover:bg-[#004B76] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          Validar repuesto
        </button>
      </div>
      {leyendo && <p role="status" className="text-sm">Leyendo la etiqueta en la imagen…</p>}
      {consultando && <p role="status" className="text-sm">Consultando el catálogo…</p>}
      {error && <p role="alert" className="font-medium text-red-700">{error}</p>}
    </div>
  )
}
