import backgroundSetImage from '../assets/products/background-set.jpg'
import lightKitImage from '../assets/products/light-kit.jpg'
import memoryCardImage from '../assets/products/memory-card.jpg'
import mirrorlessCameraImage from '../assets/products/mirrorless-camera.jpg'
import primeLensImage from '../assets/products/prime-lens.jpg'
import reflectorImage from '../assets/products/reflector.jpg'
import speedlightImage from '../assets/products/speedlight.jpg'
import tripodImage from '../assets/products/tripod.jpg'
import zoomLensImage from '../assets/products/zoom-lens.jpg'

const productImages = {
  'background-set': backgroundSetImage,
  'light-kit': lightKitImage,
  'memory-card': memoryCardImage,
  'mirrorless-camera': mirrorlessCameraImage,
  'prime-lens': primeLensImage,
  reflector: reflectorImage,
  speedlight: speedlightImage,
  tripod: tripodImage,
  'zoom-lens': zoomLensImage,
}

export const productCategories = [
  { id: 'all', label: { en: 'All gear', bg: 'Всички продукти' } },
  { id: 'cameras', label: { en: 'Cameras', bg: 'Фотоапарати' } },
  { id: 'lenses', label: { en: 'Lenses', bg: 'Обективи' } },
  { id: 'lighting', label: { en: 'Lighting', bg: 'Осветление' } },
  { id: 'accessories', label: { en: 'Accessories', bg: 'Аксесоари' } },
]

export function prepareProduct(product, language) {
  const category = productCategories.find(
    (candidate) => candidate.id === product.category,
  )

  return {
    ...product,
    image: productImages[product.image_key] ?? backgroundSetImage,
    categoryLabel: category?.label[language] ?? product.category,
  }
}
