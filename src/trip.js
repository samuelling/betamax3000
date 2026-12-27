// A phone that runs out of memory closes the page without a word. So a note is left when the page starts, and taken away when it is left in the ordinary way: closed, reloaded, or put
// aside. A note that is still there at the next start means that it went wrong, and then everything comes lighter.
const K = 'betamax-trip-1', get = () => { try { return JSON.parse(localStorage.getItem(K) || '{}') || {} } catch (e) { return {} } }, put = o => { if (/[?&](peek|dev)\b/.test(location.search)) return; try { localStorage.setItem(K, JSON.stringify(o)) } catch (e) { } };
const HOUR = 36e5, shut = () => { const o = get(); delete o.open; put(o) }, open = () => { const o = get(); o.open = Date.now(); put(o) };
/** -> 0: as usual, 1: lighter, 2: as light as it goes */
export function start() {
  const o = get(), t = Date.now(); if (o.open && t - o.open < 6 * HOUR) { o.n = Math.min(2, (o.n || 0) + 1); o.at = t } else if (o.at && t - o.at > 21 * 24 * HOUR) o.n = 0; put(o); open();
  addEventListener('pagehide', shut); addEventListener('pageshow', open); document.addEventListener('visibilitychange', () => document.hidden ? shut() : open()); return o.n || 0;
}
/** somebody has asked for better pictures: from the next start on they get them */
export const full = () => { const o = get(); o.n = 0; put(o) };
