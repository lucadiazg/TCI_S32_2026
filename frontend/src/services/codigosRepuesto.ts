import { Html5QrcodeSupportedFormats } from 'html5-qrcode'

export const FORMATOS_REPUESTO = [
  Html5QrcodeSupportedFormats.QR_CODE,
  Html5QrcodeSupportedFormats.CODE_128,
]

export function extraerCodigoRepuesto(texto: string): string | null {
  let codigo = texto.trim()
  if (/^https?:\/\//i.test(codigo)) {
    try {
      const partes = new URL(codigo).pathname.split('/')
      const segmento = partes.at(-1)
      if (partes.at(-2) !== 'repuestos' || !segmento) return null
      codigo = decodeURIComponent(segmento)
    } catch {
      return null
    }
  }

  if (!codigo || codigo === '.' || codigo === '..' || codigo.includes('/')) return null
  if ([...codigo].some((caracter) => caracter.charCodeAt(0) < 32)) return null
  return codigo
}
