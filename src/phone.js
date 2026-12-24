// On a phone: held sideways, all of the screen, and nothing on it that you do not need this second.
import { S } from './state.js';
const $ = q => document.querySelector(q), root = document.documentElement, body = document.body, iphone = /iPhone|iPod/.test(navigator.userAgent);
const sv = p => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`;
export const ICON = { full: sv('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>'), gear: sv('<path d="M4 7h9M19 7h1M4 17h2M12 17h8"/><circle cx="16" cy="7" r="2.600"/><circle cx="9" cy="17" r="2.600"/>'), share: sv('<path d="M12 15V3.500M8.500 7L12 3.500 15.500 7"/><path d="M7.500 10.500H6V20.500h12V10.500h-1.500"/>') };
/** opened from the Home Screen: no browser round it */
export const app = () => navigator.standalone === true || matchMedia('(display-mode:standalone),(display-mode:fullscreen)').matches;
const on = () => !!(document.fullscreenElement || document.webkitFullscreenElement), ask = root.requestFullscreen || root.webkitRequestFullscreen, can = () => !!ask && (document.fullscreenEnabled ?? document.webkitFullscreenEnabled ?? true);
const wide = () => { try { screen.orientation?.lock?.('landscape')?.catch?.(() => { }) } catch (e) { } }, phone = () => Math.min(screen.width, screen.height) < 600;
/** all of the screen, and sideways. Browsers only allow it from inside a tap */
export function fill() { if (!S.touch) return; if (app() || on() || !can()) { wide(); return } try { const p = ask.call(root, { navigationUI: 'hide' }); p?.then ? p.then(wide, () => { }) : setTimeout(wide, 250) } catch (e) { } }
/** the button that says so: does it where a page may, and explains how where only the Home Screen can (iPhones) */
export function button() { if (can()) { if (on()) (document.exitFullscreen || document.webkitExitFullscreen).call(document); else fill(); return } $('#hs').classList.add('on') }
/** hold: the phone is upright, wait. go: it is sideways again. size: the picture has a new shape */
export function init(hold, go, size) {
  if (!S.touch) return; const t = $('#turn'), hs = $('#hs'); let up = null, w = 0, h = 0, t0 = 0;
  const safe = () => { const c = getComputedStyle($('#safe')), n = k => parseFloat(c[k]) || 0; S.safe = { l: n('paddingLeft'), r: n('paddingRight'), t: n('paddingTop'), b: n('paddingBottom') } };
  const look = () => { const u = phone() && innerHeight > innerWidth; if (u !== up) { up = u; S.turned = u; body.classList.toggle('up', u); t.classList.remove('stuck'); clearTimeout(t0); if (u) { t0 = setTimeout(() => t.classList.add('stuck'), 6000); hold() } else go() } body.classList.toggle('full', app() || on()); { const n = $('#tools small'), x = iphone && !up && innerHeight < Math.min(screen.width, screen.height) - 14 ? app() ? 'Turn the phone upright and back once to fill the screen' : 'Swipe up to shrink Safari’s bar' : ''; if (n.textContent !== x) n.textContent = x } safe(); if (w !== innerWidth || h !== innerHeight) { w = innerWidth; h = innerHeight; if (!up) size() } };
  const soon = () => { for (const d of [0, 120, 350, 800]) setTimeout(look, d) }; for (const e of ['resize', 'orientationchange', 'fullscreenchange', 'webkitfullscreenchange']) addEventListener(e, soon); window.visualViewport?.addEventListener('resize', soon);
  t.addEventListener('click', fill); t.querySelector('small').textContent = iphone ? 'Not turning? Swipe down from the top right corner and switch off the rotation lock.' : 'Not turning? Tap here, or switch off the rotation lock.'; hs.querySelector('button').onclick = () => hs.classList.remove('on'); hs.onclick = e => { if (e.target === hs) hs.classList.remove('on') }; for (const e of document.querySelectorAll('.fs')) { e.onclick = ev => { ev.stopPropagation(); button() }; if (!can() && !iphone) e.remove() }
  if (iphone && !app()) root.classList.add('iph'); const b = $('#bar i'), q = setInterval(() => { if (window.ready) clearInterval(q); body.style.setProperty('--load', b.style.width || '0%') }, 200); look(); soon();
}
