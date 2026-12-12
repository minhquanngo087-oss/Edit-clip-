// Vẽ chữ/thẻ thành PNG nền trong suốt -> ov/<name>.png
//   node cards.mjs              tất cả        node cards.mjs b_title hud_k1_d0   chỉ vài thẻ
//   node cards.mjs --memes      mọi ảnh trong ../meme/img -> ov/m_<tên>.png (sticker viền trắng)
import { mkdirSync, existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, extname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const ROOT = dirname(fileURLToPath(import.meta.url));
// fonts go in as data URLs: Chrome blocks file:// fonts on a setContent (about:blank) page
const fsrc = (f) => `data:font/woff2;base64,${readFileSync(join(ROOT, 'node_modules/@fontsource', f)).toString('base64')}`;
const font = (w) => fsrc(`be-vietnam-pro/files/be-vietnam-pro-latin-${w}-normal.woff2`);
mkdirSync(join(ROOT, 'ov'), { recursive: true });

// big = caption on top of footage (yellow + thick black outline, like the OTA sample); key words wrapped in *...* turn red
const tl = (t) => `<div class="tl"><div class="q">?</div><div class="tt">${t}</div></div>`;
const big = (t, size = 92) => `<div class="big" style="font-size:${size}px">${t.replace(/\*(.+?)\*/g, '<b>$1</b>')}</div>`;
const items = {
  one_block: big('One Lucky Block…'),
  dead2s: big('…dead in *2 SECONDS*'),
  again: big('Dead. *AGAIN.*'),
  frost: big('Frost Lucky Block… *AGAIN?!*'),
  dragon: big('Can I kill the Ender Dragon<br>in *21 DAYS?*', 84),
  skull1: '<div class="skull">💀 ×1</div>',
  skull2: '<div class="skull">💀 ×2</div>',
  skull3: '<div class="skull">💀 ×3</div>',
  rules: `<div class="rules"><div class="t">21 DAYS</div>
    <div class="chips"><span>❤ HARDCORE</span><span>🎁 ONLY LUCKY BLOCK LOOT</span><span>☠ INVASION ON DAY 21</span></div></div>`,
  day1: '<div class="day">DAY <b>1</b><i>/21</i></div>',
  // style kit from the OTA sample (Roblox video): reaction stickers, red X, time skip, attempt cards, speed badge
  // stickers stand in for OTA's character expressions (Vui / Sốc / Cay / Khóc / Gian) until the real art arrives
  st_happy: '<div class="st" style="--r:-8deg">😂</div>',
  st_shock: '<div class="st" style="--r:6deg">😱</div>',
  st_angry: '<div class="st" style="--r:-5deg">😡</div>',
  st_cry: '<div class="st" style="--r:7deg">😭</div>',
  st_sly: '<div class="st" style="--r:-6deg">😏</div>',
  xmark: '<div class="x">✕</div>',
  skip5: '<div class="skip">5 minutes later…</div>',
  skip10: '<div class="skip">10 minutes later…</div>',
  att1: big('ATTEMPT <b>#1</b>', 130), att2: big('ATTEMPT <b>#2</b>', 130), att3: big('ATTEMPT <b>#3</b>', 130),
  att4: big('ATTEMPT <b>#4</b>', 130),
  att5: big('ATTEMPT <b>#5</b>: 21 DAYS', 110),
  skull4: '<div class="skull">💀 ×4</div>',
  end4: big('4 attempts. *4 deaths.*', 110),
  // captions for real moments found by OCR
  pig: big('Killed while chasing a *PIG*'),
  sunflowers: big('29 sunflowers… *THANKS*'),
  armor: big('Lucky *ARMOR!*'),
  thor: big("*THOR'S HAMMER?!*"),
  morbin: big("Morbin' *SHEEP?!*"),
  sp2: '<div class="sp">⏩ x2</div>', sp4: '<div class="sp">⏩ x4</div>', sp8: '<div class="sp">⏩ x8</div>',

  // ---- video "Minecraft, But I Can Only Use the LAST Lucky Block's Item" ----
  b_title: big("Minecraft, But<br>I Can Only Use the *LAST*<br>Lucky Block's Item", 110),
  b_rules: `<div class="rl"><div class="px">🎁 <span style="color:#ffaa00">ONLY THE LAST ITEM</span></div>
    <div class="px">⚔️ <span style="color:#55ff55">10 KILLS = WIN</span></div><div class="px">💀 <span style="color:#ff5555">3 DEATHS = LOSE</span></div></div>`,
  b_kill: '<div class="pt" style="font-size:88px;color:#55ff55">+1 KILL</div>',
  b_death1: '<div class="pt" style="font-size:72px;color:#ff5555">💀 DEATH 1/3</div>',
  b_death2: '<div class="pt" style="font-size:72px;color:#ff5555">💀 DEATH 2/3</div>',
  b_death3: '<div class="band"><div class="pt" style="font-size:88px;color:#ff3030">💀 DEATH 3/3 💀</div></div>',
  b_failed: '<div class="band"><div class="pt" style="font-size:72px">CHALLENGE</div><div class="pt" style="font-size:128px;color:#ff3030;margin-top:22px">FAILED</div></div>',
  b_next: big('Next: *ONE* death only?', 110),
  // captions: one line each, *words* turn red (drafts picked with a free LLM; use only the moments confirmed in the footage)
  cap_bob: big('His name is… *BOB*'),
  cap_hermes: big('*HERMES* joins the squad'),
  cap_enraged: big('+100% damage… *CURSED*'),
  cap_hard: big('*HARD* mode on'),
  cap_husk: big('Slain by a *HUSK?!*'),
  cap_frost: big('Frost Lucky Block… *NOT AGAIN*'),
  cap_skeleton: big('Sniped by a *SKELETON*'),
  cap_blood: big('Is this… *BLOOD?*'),
  cap_hound: big('*DREAD HOUND* ends it'),
  cap_hook: big('This is my *3rd* death…', 84), cap_rewind: big('How did we get here?', 84),
  cap_luck0: big('Starting stats: *0 LUCK*', 84), cap_bow: big('A bow… with *0 arrows*', 84),
  cap_stare: big('Quest done by… *staring*', 84), cap_cube: big('*26* Lucky Blocks?!', 84),
  cap_petals: big('…for *4 petals*', 84), cap_byebow: big('Rules are rules. *Bye bow.*', 84),
  cap_fire: big('The fire is doing *all the work*', 80), cap_selfburn: big('…now *I* am on fire', 84),
  cap_bobkill: big('Diamond boss vs *FLOWERS*', 84), cap_noloot: big('His loot? *Nothing.*', 84),
  cap_andesite: big('64 Andesite… *wow*', 84), cap_bigbrain: big('*Big brain* lava fix', 84),
  cap_emerald: big('EMERALDS! …*no pickaxe*', 84), cap_sticks: big('*44* sticks', 84),
  cap_shop: big('He just… *stares*', 84), cap_horse: big('Horse armor. *No horse.*', 84),
  cap_ladder: big('lAAAAAAAAAAAAAA*der*', 84), cap_rulebreak: big('Wait… is he *wearing it?*', 84),
  cap_vanish: big('Curse of *Vanishing*… remember that', 76), cap_karma: big('*KARMA.* Chestplate gone.', 84),
  cap_dream: big('*IN MY DREAMS*', 100), cap_nochange: big('NO *CHANGE*', 100),
  cap_dud: big('…*nothing?*', 96), cap_water: big('Water: *10/10 bodyguard*', 84),
  cap_press_f: big('Press *F*', 96), cap_onlyladder: big('Takes… *only the ladder*', 84),
  cap_hermes_idle: big('Hermes did *NOTHING*', 84), cap_stick: big('Stick damage: *0.83*', 84),
  cap_salvation: big('*SALVATION?*', 96),
  cap_solong: big('OMG so *longgggggggg*', 90), cap_where: big('Where *Lucky Block??*', 90), cap_noob: big('HAHA *NOOB*', 100),
  cap_kitty: big('Ohh yeah, my *kitty* is still waiting for me', 76), cap_leave: big('LEAVE ME ALONE *PLSSS*', 90),
  cap_hermes_end: big('…*Hermes* is still waiting 🐱', 90), cap_ragequit: big('*Rage quit.*', 96),
  // time-skip title cards (own design: lucky-block sunburst + bubble text), full frame -> overlay at x=-30, y=-30
  tl_year: tl('ONE YEAR LATER…'), tl_hours: tl('2 HOURS LATER…'), tl_minutes: tl('A FEW MINUTES LATER…'),
  tl_eternity: tl('ONE ETERNITY LATER…'), tl_seconds: tl('3 SECONDS LATER…'),

  // ---- video "Luffy vs Kaido / Marco Phoenix" ----
  op_title: big("I Got *DESTROYED* by Kaido…<br>So I Became *MARCO*", 96),
  op_hook: big("Wait until you see *THIS*", 88),
  op_gatling: big("Gomu Gomu no… *GATLING!*", 84),
  op_kaido_rip: big("DESTROYED by *KAIDO*", 92),
  op_luffy: big("Spawning *LUFFY*", 88),
  op_phoenix: big("Tori Tori no Mi: *PHOENIX*", 84),
  op_flight: big("*PHOENIX* FLIGHT", 92),
  op_whirlwind: big("*WHIRLWIND!*", 96),
  op_flashbang: big("MY *EYES!*", 96),
  op_hooin: big("*HOO-IN* VORTEX", 92),
  op_zoro: big("*ZORO* joins the fight!", 84),
  op_ashes: big("*FROM ASHES*", 92),
  op_haki: big("*BUSOSHOKU HAKI* UNLOCKED!", 84),
  op_next: big("Kaido *REMATCH* next?", 100),
  hud_op_kaido: `<div class="px hud" style="width:auto;gap:28px;font-size:26px"><span style="color:#ff5555">⚔️ KAIDO</span><span style="color:#ffd60a">LUFFY</span></div>`,
  hud_op_marco: `<div class="px hud" style="width:auto;gap:28px;font-size:26px"><span style="color:#55ffff">🔥 MARCO</span><span style="color:#ffd60a">PHOENIX</span></div>`,
  hud_op_haki: `<div class="px hud" style="width:auto;gap:28px;font-size:26px"><span style="color:#55ffff">🔥 MARCO</span><span style="color:#ff55ff">⚡ HAKI</span></div>`,
  op10_title: big("I Fought *KAIDO* With<br>Gomu Gomu no Mi…", 92),
  op10_round1: big("Attempt #1: *STEVE* vs KAIDO", 84),
  op10_bazooka: big("Gomu Gomu no… *BAZOOKA!*", 84),
  op10_slain: big("*SLAIN* by Kaido… 💀", 92),
  op10_upgrade: big("*NEW SUIT!* Round 2…", 88),
  op10_axe: big("*BATTLE AXE!*", 92),
  op10_rocket: big("*SKY ROCKET!*", 92),
  op10_crater: big("HE MADE A *CRATER?!*", 88),
  op10_closeup: big("Bro… *WHAT?!*", 96),
  op10_round3: big("FINAL TRY: *SNOWY BIOME*", 84),
  op10_enough: big("ENOUGH. Time for *MARCO!*", 88),
  op10_pyreapple: big("*PYREAPPLE!*", 96),
  op10_bluebird: big("*BLUE BIRD* DIVE!", 92),
  op10_ongle: big("*ONGLE* CLAW!", 92),
  hud_op_steve: `<div class="px hud" style="width:auto;gap:28px;font-size:26px"><span style="color:#ff5555">⚔️ KAIDO</span><span style="color:#55ff55">STEVE</span></div>`,
  hud_op_lucci: `<div class="px hud" style="width:auto;gap:28px;font-size:26px"><span style="color:#ff5555">⚔️ KAIDO</span><span style="color:#ffffff">WHITE SUIT</span></div>`,
};
// HUD (top-left): kill/death counter + LUCK meter of the same width, so they stack
for (let k = 0; k <= 5; k++) for (let d = 0; d <= 3; d++)
  items[`hud_k${k}_d${d}`] = `<div class="px hud"><span style="color:#55ff55">⚔️ ${k}/10</span><span style="color:#ff5555">💀 ${d}/3</span></div>`;
for (let n = 0; n <= 5; n++) {
  const c = ['#ff5555', '#ff8c2a', '#ffd23c', '#a8ee3c', '#55ff55'][n - 1];   // red -> yellow -> green as luck rises
  items[`hud_luck${n}`] = `<div class="px hud luck"><span style="color:#ffaa00">LUCK</span>${[0, 1, 2, 3, 4].map(i => `<i${i < n ? ` style="--c:${c}"` : ''}></i>`).join('')}</div>`;
}
for (let n = 1; n <= 10; n++)
  items[`b_rate${n}`] = `<div class="stamp" style="--c:${n <= 4 ? '#ff4040' : n <= 7 ? '#ffd23c' : '#4cdc4c'}"><small>RATING</small><b>${n}</b><i>/10</i></div>`;

const css = `
  @font-face { font-family: F; font-weight: 800; src: url(${font(800)}); }
  @font-face { font-family: F; font-weight: 900; src: url(${font(900)}); }
  html, body { margin: 0; background: transparent; }
  body { font-family: F, 'Segoe UI Emoji', sans-serif; padding: 30px; display: inline-block; }
  .big { font-weight: 900; color: #ffd60a; text-align: center; line-height: 1.08; letter-spacing: -.01em;
         -webkit-text-stroke: 14px #000; paint-order: stroke fill; filter: drop-shadow(0 8px 0 rgba(0,0,0,.55)); }
  .big b { color: #ff3b30; }
  .skull { font-weight: 900; font-size: 64px; color: #fff; background: rgba(0,0,0,.72); border: 4px solid #ff3b30;
           border-radius: 22px; padding: 6px 26px; }
  .rules { text-align: center; }
  .rules .t { font-weight: 900; font-size: 200px; line-height: .95; color: #ffd60a; -webkit-text-stroke: 22px #000; paint-order: stroke fill;
              filter: drop-shadow(0 10px 0 rgba(0,0,0,.55)); }
  .rules .chips { display: flex; gap: 22px; justify-content: center; margin-top: 18px; }
  .rules span { font-weight: 800; font-size: 40px; color: #fff; background: rgba(0,0,0,.78); border: 3px solid #ffd60a;
                border-radius: 16px; padding: 10px 24px; white-space: nowrap; }
  .day { font-weight: 900; font-size: 150px; color: #fff; -webkit-text-stroke: 18px #000; paint-order: stroke fill;
         filter: drop-shadow(0 10px 0 rgba(0,0,0,.55)); }
  .day b { color: #ffd60a; } .day i { font-style: normal; font-size: 90px; color: #ff3b30; }
  .st { font-size: 190px; line-height: 1; width: 250px; height: 250px; display: grid; place-items: center; border-radius: 50%;
        background: #fff; border: 10px solid #111; transform: rotate(var(--r)); box-shadow: 0 12px 0 rgba(0,0,0,.45); margin: 20px; }
  .x { font-weight: 900; font-size: 620px; line-height: .8; color: #ff2d2d; -webkit-text-stroke: 16px #5a0000; paint-order: stroke fill;
       opacity: .9; filter: drop-shadow(0 12px 0 rgba(0,0,0,.4)); }
  .skip { font-weight: 900; font-size: 110px; color: #fff; background: #3a7bd5; padding: 28px 60px; border: 10px solid #111;
          border-radius: 30px; transform: rotate(-3deg); box-shadow: 0 14px 0 rgba(0,0,0,.45); margin: 30px; }
  .sp { font-weight: 900; font-size: 56px; color: #111; background: #ffd60a; border: 6px solid #111; border-radius: 999px; padding: 6px 30px; }

  /* pixel kit: Press Start 2P is an 8x8 grid, so sizes are multiples of 8 and 1 game pixel = size/8 */
  @font-face { font-family: P; src: url(${fsrc('press-start-2p/files/press-start-2p-latin-400-normal.woff2')}); }
  .px, .pt, .stamp { font-family: P, 'Segoe UI Emoji', sans-serif; line-height: 1; white-space: nowrap; }
  /* Minecraft tooltip box: dark edge with the corner pixels missing + purple inner ring */
  .px { color: #fff; font-size: 32px; padding: 18px 24px; background: rgba(16,0,16,.84); background-clip: padding-box;
        border: 4px solid rgba(16,0,16,.84); box-shadow: inset 0 0 0 4px rgba(80,0,255,.5); text-shadow: 4px 4px 0 rgba(0,0,0,.7);
        clip-path: polygon(0 4px, 4px 4px, 4px 0, calc(100% - 4px) 0, calc(100% - 4px) 4px, 100% 4px, 100% calc(100% - 4px),
                           calc(100% - 4px) calc(100% - 4px), calc(100% - 4px) 100%, 4px 100%, 4px calc(100% - 4px), 0 calc(100% - 4px)); }
  .rl { display: flex; flex-direction: column; gap: 14px; }
  .hud { width: 460px; box-sizing: border-box; display: flex; align-items: center; justify-content: space-between; }
  .luck { gap: 8px; padding: 14px 20px; font-size: 24px; }
  .luck i { flex: 1; height: 32px; background: rgba(255,255,255,.1); box-shadow: inset 0 0 0 4px #000; }
  .luck i[style] { background: var(--c); box-shadow: inset 0 0 0 4px #000, inset 8px 8px 0 rgba(255,255,255,.4), inset -8px -8px 0 rgba(0,0,0,.3); }
  /* pixel text with a stepped black outline */
  .pt { color: #fff; text-align: center; text-shadow: 6px 0 #000, -6px 0 #000, 0 6px #000, 0 -6px #000, 6px 6px #000, -6px -6px #000,
        6px -6px #000, -6px 6px #000, 12px 12px 0 rgba(0,0,0,.45); padding: 10px; }
  .band { padding: 36px 160px; background: linear-gradient(90deg, transparent, rgba(120,0,0,.78) 18%, rgba(120,0,0,.78) 82%, transparent); }
  .stamp { width: 300px; box-sizing: border-box; margin: 26px; padding: 22px 0 26px; text-align: center; color: var(--c); transform: rotate(-9deg);
           border: 8px solid var(--c); outline: 4px solid var(--c); outline-offset: -20px; background: rgba(0,0,0,.4);
           text-shadow: 4px 4px 0 rgba(0,0,0,.65); }
  .stamp small { display: block; font-size: 16px; margin-bottom: 14px; }
  .stamp b { font-weight: 400; font-size: 72px; } .stamp i { font-style: normal; font-size: 32px; }
  .tl { width: 1920px; height: 1080px; position: relative; display: grid; place-items: center; overflow: hidden;
        background: repeating-conic-gradient(from 0deg at 50% 55%, #ff5fa2 0 7.5deg, #ffd23c 7.5deg 15deg); }
  .tl::after { content: ''; position: absolute; inset: 0; background: radial-gradient(circle at 50% 55%, rgba(255,255,255,.55), transparent 55%); }
  .tl .tt { position: relative; z-index: 1; font-weight: 900; font-size: 150px; color: #fff; text-align: center; transform: rotate(-4deg);
            -webkit-text-stroke: 20px #2a0a3a; paint-order: stroke fill; filter: drop-shadow(0 14px 0 rgba(42,10,58,.6)); padding: 0 80px; }
  .tl .q { position: absolute; z-index: 1; left: 120px; top: 90px; width: 170px; height: 170px; transform: rotate(-12deg);
           background: #ffd23c; border: 12px solid #2a0a3a; font-family: P; font-size: 96px; color: #fff; display: grid; place-items: center;
           text-shadow: 6px 6px 0 #2a0a3a; box-shadow: inset -14px -14px 0 rgba(0,0,0,.18), 0 14px 0 rgba(42,10,58,.5); }
  /* meme stickers: white frame for photos, white outline for cut-outs; tilt comes from the file name */
  .mm { display: inline-block; margin: 44px; transform: rotate(var(--r)); }
  .mm img { display: block; max-width: 420px; max-height: 480px; }
  .mm.box { background: #fff; padding: 10px; border-radius: 22px; box-shadow: 0 12px 22px rgba(0,0,0,.5); }
  .mm.box img { border-radius: 12px; }
  .mm.cut img { filter: drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff)
                        drop-shadow(0 10px 12px rgba(0,0,0,.5)); }
`;

// which cards to draw: --memes = stickers from ../meme/img, names = that subset, nothing = all items
const args = process.argv.slice(2);
let jobs;
if (args.includes('--memes')) {
  const dir = join(ROOT, '../meme/img');
  const files = existsSync(dir) ? readdirSync(dir).filter(f => /\.(png|jpe?g|webp)$/i.test(f)) : [];
  if (!files.length) { console.log('no png/jpg/webp in', dir); process.exit(0); }
  const rank = (f) => ['.jpg', '.jpeg', '.webp', '.png'].indexOf(extname(f).toLowerCase());
  const byStem = new Map(files.sort((a, b) => rank(a) - rank(b)).map(f => [basename(f, extname(f)), f])); // same name twice: .png (cut-out) wins
  jobs = [...byStem].map(([stem, f]) => {
    const h = [...stem].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) >>> 0, 7);
    const deg = ((h % 5) + 2) * (h % 2 ? 1 : -1);                               // ±2..6°, same every run
    const mime = { '.png': 'png', '.webp': 'webp' }[extname(f).toLowerCase()] ?? 'jpeg';
    const src = `data:image/${mime};base64,${readFileSync(join(dir, f)).toString('base64')}`; // data URL: canvas can read alpha
    return [`m_${stem.replace(/[^\w-]+/g, '_')}`, `<div class="mm" style="--r:${deg}deg"><img src="${src}"></div>`];
  });
} else {
  const unknown = args.filter(a => !(a in items));
  if (unknown.length) console.warn('unknown card(s):', unknown.join(' '));
  jobs = Object.entries(items).filter(([n]) => !args.length || args.includes(n));
}

const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(existsSync);
const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--hide-scrollbars'] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080 });
for (const [name, body] of jobs) {
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${body}</body></html>`, { waitUntil: 'load' });
  const bad = await page.evaluate(async () => (await document.fonts.ready, [...document.fonts].filter(f => f.status === 'error').map(f => f.family)));
  if (bad.length) console.warn(name, 'font failed to load:', bad.join(' '));
  // meme sticker: any see-through pixel = cut-out (white outline), else a framed photo
  await page.evaluate(() => {
    const m = document.querySelector('.mm'); if (!m) return;
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const x = c.getContext('2d'); x.drawImage(m.firstChild, 0, 0, 64, 64);
    m.classList.add(x.getImageData(0, 0, 64, 64).data.some((v, i) => i % 4 === 3 && v < 200) ? 'cut' : 'box');
  });
  const box = await (await page.$('body')).boundingBox();
  await page.screenshot({ path: join(ROOT, 'ov', `${name}.png`), omitBackground: true,
    clip: { x: 0, y: 0, width: Math.ceil(box.width), height: Math.ceil(box.height) } });
  console.log(name, Math.ceil(box.width) + 'x' + Math.ceil(box.height));
}
await browser.close();
