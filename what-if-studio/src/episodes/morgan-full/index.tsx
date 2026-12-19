import { defineEpisode, Timeline, INSERTS, TEXTS } from '../../engine';
import timeline from './timeline.json';
import { S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12 } from '../morgan/shots';
import * as A from './shotsA';
import * as B from './shotsB';
import * as C from './shotsC';

// "J.P. Morgan explained like you're 5": the long cut. The twelve shots built for the short cut are reused as they
// are (S1 to S12); every other beat of the script has its own shot (B01 to B76).
export const morganFull = defineEpisode('MorganFull', {
  timeline: timeline as Timeline,
  inserts: INSERTS,
  texts: TEXTS,
  shots: { S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, ...A, ...B, ...C },
});
