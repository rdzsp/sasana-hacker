import bromo from '../assets/bromo.jpg'
import bali from '../assets/bali.jpg'
import rajaAmpat from '../assets/raja-ampat.jpg'
import yogyakarta from '../assets/yogyakarta.jpg'
import lombok from '../assets/lombok.jpg'
import tokyo from '../assets/tokyo.jpg'
import bandung from '../assets/bandung.jpg'
import labuanBajo from '../assets/labuan-bajo.jpg'

export interface TripMeta {
  id: string
  image: string
  heightClass: string
  clickable: boolean
}

// Only "bromo" is a real, clickable trip with a working detail page — the
// rest are inert filler cards (no link, no click handler) just to make the
// dashboard look like a real travel-planning app.
export const trips: TripMeta[] = [
  { id: 'bromo', image: bromo, heightClass: 'h-72', clickable: true },
  { id: 'bali', image: bali, heightClass: 'h-56', clickable: false },
  { id: 'raja-ampat', image: rajaAmpat, heightClass: 'h-64', clickable: false },
  { id: 'yogyakarta', image: yogyakarta, heightClass: 'h-48', clickable: false },
  { id: 'lombok', image: lombok, heightClass: 'h-60', clickable: false },
  { id: 'tokyo', image: tokyo, heightClass: 'h-68', clickable: false },
  { id: 'bandung', image: bandung, heightClass: 'h-52', clickable: false },
  { id: 'labuan-bajo', image: labuanBajo, heightClass: 'h-56', clickable: false },
]
