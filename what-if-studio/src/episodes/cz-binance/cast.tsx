import { Look, LOOKS } from '../../engine';
export { Me, Cam, MORGAN, BANKER_A, BANKER_B, BANKER_C, LAWYER, KID_B, KID_C, TEACHER } from '../morgan-full/cast';

// The Binance cast: all on the one rig. A living person is drawn as a simple, respectful cartoon figure (round head, dot
// eyes, plain clothes), not a caricature: short dark hair, a dark blue jacket.
const suit = LOOKS.suit;
export const CZ: Look = { ...suit, skin: '#E3C4A6', skinShade: '#CCAC8E', hand: '#E3C4A6', hair: '#1A1416', jacket: '#2F4A6A', jacketShade: '#243A54', accent: '#C9940A' };
export const CZ_KID: Look = { ...LOOKS.pip, skin: '#E3C4A6', skinShade: '#CCAC8E', hand: '#E3C4A6', hair: '#1A1416', jacket: '#4A6A8A', jacketShade: '#3A5470', accent: '#E9C46A' };
export const TENG: Look = { ...suit, skin: '#D9B898', skinShade: '#C2A280', hand: '#D9B898', hair: '#2A2430', jacket: '#3A3A4E', jacketShade: '#2E2E40', accent: '#2F6E69' };
export const JUDGE: Look = { ...suit, skin: '#C9A07A', skinShade: '#B08860', hand: '#C9A07A', hair: '#8E8A84', jacket: '#14101C', jacketShade: '#0C0A12', accent: '#14101C' };
export const GUARD: Look = { ...suit, skin: '#E6CDB4', skinShade: '#CFB69C', hand: '#E6CDB4', hair: '#3A3030', jacket: '#3A5A8A', jacketShade: '#2E4870', accent: '#E9C46A' };
export const SHOPPER_A: Look = { ...LOOKS.mom, jacket: '#B0503A', jacketShade: '#8C4030' };
export const SHOPPER_B: Look = { ...LOOKS.mo, jacket: '#6A4A8A', jacketShade: '#523870' };
export const THIEF: Look = { ...suit, skin: '#6A5A5A', skinShade: '#4A3A3A', hand: '#6A5A5A', hair: '#14101C', jacket: '#1A1626', jacketShade: '#100C1A', accent: '#1A1626' };
