// What the game writes down on this device: how far one has come, the best score, the settings, and what has been planted, piled up and nailed together at home.
export const KEYS = ['betamax-web-1', 'betamax-best-1', 'betamax-trip-1', 'betamax-mark-1', 'betamax.garden', 'betamax.wall', 'betamax.fence'];
/** a page somebody only looks at the game with leaves nothing behind (&keep: this one does, to try just that) */ export const looking = () => /[?&](peek|dev)\b/.test(location.search) && !/[?&]keep\b/.test(location.search);
export const put = (k, v) => { if (looking()) return; try { localStorage.setItem(k, v) } catch (e) { } };
/** and all of it gone, as if nobody had ever played here. Only what belongs to this game: other pages of the same site keep theirs */
export const forget = () => { try { for (const k of KEYS) localStorage.removeItem(k); for (const k of ['hole', 'tape', 'thru', 'from']) sessionStorage.removeItem(k) } catch (e) { } };
