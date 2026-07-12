import pin0 from '../assets/pin-0.jpg'
import pin1 from '../assets/pin-1.jpg'
import pin2 from '../assets/pin-2.jpg'
import pin3 from '../assets/pin-3.jpg'
import pin4 from '../assets/pin-4.jpg'
import pin5 from '../assets/pin-5.jpg'
import pin6 from '../assets/pin-6.jpg'
import pin7 from '../assets/pin-7.jpg'

export interface PinMeta {
  id: string
  heightClass: string
  image: string
  clickable: boolean
}

// Only "pin-1" is a real, clickable pin wired up to the backend comments
// API -- the rest are inert filler cards (no link, no click handler) just
// to make the board look like a real Pinterest-style feed. Same layout as
// Pirentest's board on purpose -- this is the same vulnerability class,
// just with a second, chained sink (see the Profile page).
export const pins: PinMeta[] = [
  { id: 'pin-0', heightClass: 'h-56', image: pin0, clickable: false },
  { id: 'pin-1', heightClass: 'h-72', image: pin1, clickable: true },
  { id: 'pin-2', heightClass: 'h-44', image: pin2, clickable: false },
  { id: 'pin-3', heightClass: 'h-64', image: pin3, clickable: false },
  { id: 'pin-4', heightClass: 'h-52', image: pin4, clickable: false },
  { id: 'pin-5', heightClass: 'h-60', image: pin5, clickable: false },
  { id: 'pin-6', heightClass: 'h-48', image: pin6, clickable: false },
  { id: 'pin-7', heightClass: 'h-68', image: pin7, clickable: false },
]
