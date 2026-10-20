// Compression avant envoi : une photo de téléphone (3-5 Mo) passe à ~100-400 Ko.
const COMPRESSION = { maxSizeMB: 0.4, maxWidthOrHeight: 1600, useWebWorker: true, fileType: 'image/jpeg' }

/** Renvoie { file, url, sizeKb } ; la bibliothèque n'est chargée qu'au premier usage. */
export async function compressPhoto(original, name = 'photo.jpg') {
  const { default: imageCompression } = await import('browser-image-compression')
  const blob = await imageCompression(original, COMPRESSION)
  const file = new File([blob], name, { type: 'image/jpeg' })
  return { file, url: URL.createObjectURL(file), sizeKb: Math.round(file.size / 1024) }
}
