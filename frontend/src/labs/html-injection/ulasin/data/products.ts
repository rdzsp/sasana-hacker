export interface Product {
  id: string
  price: string
  emoji: string
}

// Names/descriptions live in the "ulasin" i18n namespace (products[] array,
// same index order as here) so the catalog is bilingual like the rest of
// the site — this array only holds the language-neutral fields.
export const products: Product[] = [
  { id: 'kompor-induksi', price: 'Rp 349.000', emoji: '🍳' },
  { id: 'kursi-gaming', price: 'Rp 1.250.000', emoji: '🪑' },
  { id: 'blender-portable', price: 'Rp 129.000', emoji: '🥤' },
  { id: 'sepatu-lari', price: 'Rp 399.000', emoji: '👟' },
]
