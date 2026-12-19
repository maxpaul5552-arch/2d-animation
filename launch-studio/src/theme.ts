// Everything a client revision touches lives here: product, copy, numbers, colours, fonts and the scene ranges.
// (The skill's rule: "keep numbers, copy and colors in one config file so client revisions are one-line changes".)

export const FPS = 60;
export const W = 1920;
export const H = 1080;
export const TOTAL = 1800; // 30.0 s

export const BRAND = {
  name: 'Handoff',
  domain: 'handoff.ai',
  tagline: 'AI agents for the work nobody wants to do.',
  cta: 'Live on Product Hunt · handoff.ai',
  prompt: "Hand off today's busywork",
};

export const COUNT = 200; // open tasks at the start

export const COLOR = {
  bg: '#090D19',
  bg2: '#0F1630',
  panel: '#141B33',
  panel2: '#1B2444',
  line: '#2A3558',
  text: '#F2F5FF',
  mute: '#8D99BD',
  accent: '#7C5CFF',
  accent2: '#A996FF',
  ok: '#2DD4A7',
  red: '#FF4D5E',
  amber: '#FFB547',
  blue: '#4DA3FF',
};

export const FONT = {
  head: '"Space Grotesk", sans-serif',
  ui: '"Inter", sans-serif',
};

// storyboard frame ranges (60 fps)
export const SCENE = {
  s1: [0, 240],
  s2: [240, 660],
  s3: [660, 1140],
  s4: [1140, 1500],
  s5: [1500, 1800],
} as const;

export const TASKS = [
  'Update CRM', 'Export leads', 'Weekly report', 'Sync invoices', 'Chase approvals', 'Tag contacts', 'Merge duplicates',
  'Log call notes', 'Send reminders', 'Reconcile Stripe', 'Clean the sheet', 'File receipts', 'Book follow-ups', 'Update pipeline',
];

export const AGENTS = [
  { name: 'CRM Agent', color: COLOR.accent, count: 64 },
  { name: 'Data Agent', color: COLOR.blue, count: 52 },
  { name: 'Inbox Agent', color: COLOR.amber, count: 47 },
  { name: 'Report Agent', color: COLOR.ok, count: 37 },
];
