// What Nell's camcorder writes over what it sees.
import { TAU, clamp } from './util.js';
const p2 = n => String(n).padStart(2, '0');
/** x: the canvas. t: how long it has been rolling. o.clock: seconds since midnight; o.date; o.hint: a line at the foot of the picture; o.zoom: 0 to 1, for the little scale at the side; o.play: it is not filming, it is playing */
export function finder(x, W, H, k, t, o = {}) {
  const m = Math.min(W, H) * .09, l = 40 * k, f = z => { x.font = `${Math.round(z * k)}px VT323,monospace` }; x.save(); x.shadowBlur = 0; x.strokeStyle = 'rgba(255,255,255,.8)'; x.lineWidth = 2 * k; x.beginPath(); for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const a = i ? W - m : m, c = j ? H - m : m, s = i ? -1 : 1, q = j ? -1 : 1; x.moveTo(a + s * l, c); x.lineTo(a, c); x.lineTo(a, c + q * l) } if (!o.play) { x.moveTo(W / 2 - 14 * k, H / 2); x.lineTo(W / 2 + 14 * k, H / 2); x.moveTo(W / 2, H / 2 - 14 * k); x.lineTo(W / 2, H / 2 + 14 * k) } x.stroke(); x.textAlign = 'left'; x.fillStyle = '#fff'; f(34);
  if (o.play) x.fillText(o.play, m + 16 * k, m + 39 * k); else { if (t % 1.2 < .75) { x.save(); x.fillStyle = '#ff3b2a'; x.beginPath(); x.arc(m + 26 * k, m + 28 * k, 9 * k, 0, TAU); x.fill(); x.restore() } x.fillText('REC', m + 44 * k, m + 39 * k) }
  const s = Math.floor(o.clock || 0), h = Math.floor(s / 3600) % 24; x.fillText(`${h < 12 ? 'AM' : 'PM'} ${(h + 11) % 12 + 1}:${p2(Math.floor(s / 60) % 60)}:${p2(s % 60)}`, m + 14 * k, H - m - 16 * k); x.textAlign = 'right'; x.fillText(o.date || '', W - m - 14 * k, H - m - 16 * k); x.fillText('SP', W - m - 14 * k, m + 38 * k);
  if (o.zoom !== undefined) { const X = W - m - 20 * k, y0 = H * .34, y1 = H * .66, y = y1 + (y0 - y1) * clamp(o.zoom, 0, 1); x.lineWidth = 2 * k; x.beginPath(); x.moveTo(X, y0); x.lineTo(X, y1); x.stroke(); x.fillRect(X - 9 * k, y - 3 * k, 18 * k, 6 * k); f(26); x.textAlign = 'center'; x.fillText('T', X, y0 - 10 * k); x.fillText('W', X, y1 + 24 * k) }
  if (o.hint) { x.globalAlpha = o.hintA ?? .62; x.textAlign = 'center'; f(26); x.fillText(o.hint, W / 2, H - m - 14 * k) } x.restore()
}
