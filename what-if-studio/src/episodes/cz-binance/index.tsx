import { defineEpisode, Timeline, INSERTS, TEXTS } from '../../engine';
import timeline from './timeline.json';
import * as A from './shotsA';
import * as B from './shotsB';
import * as C from './shotsC';

// "Changpeng Zhao and Binance explained like you're 5": 60 beats, shots C01 to C60. The timeline here is a placeholder
// (90 frames a shot) until the narration is synced with Whisper.
export const czBinance = defineEpisode('CzBinance', {
  timeline: timeline as Timeline,
  inserts: INSERTS,
  texts: TEXTS,
  shots: { ...A, ...B, ...C },
});
