import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { COLOR, FONT } from './theme';
import { arc, enter, exit, inOut, lerp, press, prog, sway } from './motion';
import { At, Bg, Camera, CursorArrow, Row, Window } from './ui';

// Scene 2 · Copy-paste grind (problem), local frames 0-420.
// Three windows side by side (spreadsheet, CRM, inbox). The cursor copies a row, arcs over and pastes it into the CRM,
// hesitates for about a second, and moves on to the inbox. Easy-ease pan left -> right follows it.

const WIN_W = 780;
const WIN_H = 560;
const X = { sheet: -900, crm: 0, inbox: 900 };
const rowY = (i: number) => -WIN_H / 2 + 56 + 56 * 1 + 28 + i * 56; // centre of row i (below the window bar and a header row)

export const T = { copy: 40, pasteArrive: 188, paste: 190, hesitateEnd: 270, inboxClick: 362 };

const SHEET = [['Acme Corp', 'Dana Ruiz', '$12,400'], ['Northwind', 'Lee Park', '$8,900'], ['Globex', 'Sam Okafor', '$21,000'], ['Initech', 'Mia Chen', '$5,300'], ['Umbrella', 'Jo Weber', '$17,800'], ['Hooli', 'Ana Silva', '$9,650']];
const MAIL = [['Re: invoice 2291', 'Dana R.'], ['Approval needed', 'Lee P.'], ['Quick question', 'Sam O.'], ['Weekly numbers?', 'Mia C.'], ['Following up', 'Jo W.'], ['Contract draft', 'Ana S.']];

export const Scene2: React.FC = () => {
  const f = useCurrentFrame();
  const out = exit(f, 396, 24);
  const cam = (t: number) => {
    const a = inOut(prog(t, 110, 80));
    const b = inOut(prog(t, 290, 80));
    return lerp(lerp(X.sheet, X.crm, a), X.inbox, b);
  };
  const px = cam(f) + sway(f, 6, 200);
  const z = 1 + 0.03 * inOut(prog(f, 0, 420));

  // cursor on arcs: in -> sheet row 2 -> CRM drop row -> hesitate -> inbox row 2
  const rowSheet: [number, number] = [X.sheet - 120, rowY(2)];
  const dropCrm: [number, number] = [X.crm - 60, rowY(3)];
  const mailRow: [number, number] = [X.inbox - 60, rowY(2)];
  let cur: [number, number];
  if (f < T.copy) cur = arc([X.sheet - 480, 260], rowSheet, inOut(prog(f, 0, T.copy)));
  else if (f < T.pasteArrive) cur = arc(rowSheet, dropCrm, inOut(prog(f, T.copy + 24, T.pasteArrive - T.copy - 24)), 0.2);
  else if (f < T.hesitateEnd) {
    const k = (f - T.paste) / 80;
    cur = [dropCrm[0] + Math.sin(k * Math.PI * 2) * 34 + 14 * k, dropCrm[1] + Math.sin(k * Math.PI * 3) * 20 + 30 * Math.sin(k * Math.PI)];
  } else cur = arc([dropCrm[0] + 14, dropCrm[1]], mailRow, inOut(prog(f, T.hesitateEnd, T.inboxClick - T.hesitateEnd - 6)), 0.18);
  const clickScale = Math.min(press(f, T.copy), press(f, T.paste), press(f, T.inboxClick));
  const pasted = enter(f, T.paste + 2, 24);
  const words = [['Copy.', 60], ['Paste.', 150], ['Repeat.', 250]] as const;

  return (
    <AbsoluteFill>
      <Bg v={2} shift={-px * 0.15} />
      <AbsoluteFill style={{ opacity: out, transform: `translateY(${(1 - out) * 50}px)` }}>
        <Camera px={px} z={z}>
          <At cx={X.sheet} cy={0}>
            <Window w={WIN_W} h={WIN_H} title="Leads.xlsx" hot={f >= T.copy && f < T.paste}>
              <Row w={WIN_W} head cells={['Company', 'Contact', 'Value']} />
              {SHEET.map((r, i) => <Row key={i} w={WIN_W} cells={r} hot={i === 2 && f >= T.copy && f < T.paste + 20} />)}
            </Window>
          </At>
          <At cx={X.crm} cy={0}>
            <Window w={WIN_W} h={WIN_H} title="CRM · Contacts" hot={f >= T.paste}>
              <Row w={WIN_W} head cells={['Company', 'Contact', 'Value']} />
              {SHEET.slice(0, 3).map((r, i) => <Row key={i} w={WIN_W} tone={COLOR.accent} cells={[r[0], r[1], 'Lead']} />)}
              <div style={{ transform: `scaleY(${pasted})`, transformOrigin: 'top', opacity: pasted }}>
                <Row w={WIN_W} hot tone={COLOR.ok} cells={SHEET[2]} />
              </div>
            </Window>
          </At>
          <At cx={X.inbox} cy={0}>
            <Window w={WIN_W} h={WIN_H} title="Inbox · 48 unread" hot={f >= T.inboxClick}>
              {MAIL.map((r, i) => <Row key={i} w={WIN_W} tone={COLOR.amber} hot={i === 2 && f >= T.inboxClick} cells={[r[0], r[1]]} />)}
            </Window>
          </At>
          <At cx={cur[0] - 2} cy={cur[1] - 4} style={{ zIndex: 5 }}>
            <div style={{ transform: `translate(20px, 24px)` }}><CursorArrow s={clickScale} /></div>
          </At>
        </Camera>
        <At cx={0} cy={430}>
          <div style={{ display: 'flex', gap: 28 }}>
            {words.map(([w, at]) => {
              const k = enter(f, at, 30);
              return <span key={w} style={{ display: 'inline-block', fontFamily: FONT.head, fontWeight: 700, fontSize: 104, color: w === 'Repeat.' ? COLOR.accent2 : COLOR.text, opacity: Math.min(1, prog(f, at, 10)), transform: `translateY(${(1 - k) * 44}px)`, textShadow: '0 6px 30px rgba(0,0,0,0.6)' }}>{w}</span>;
            })}
          </div>
        </At>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
