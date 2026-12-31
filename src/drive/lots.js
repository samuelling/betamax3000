// Which of them stands where, in Explore mode: what, x, z, which way it looks; whose it is; its number
export const LOTS = {
  beach: [['tank', 13, 6, .35, 0, 0], ['carrier', 24.5, 6.6, 1.2, 1, 0]],
  sandwich: [['tank', 14, 1.6, 1.54, 1, 1], ['carrier', 22.5, -8.6, 1.57, 1, 0]],
  bomb: [['tank', -20, -1.8, -1.62, 0, 2], ['carrier', -9.3, 4.5, 1.57, 1, 0]],
  port: [['tank', -11.5, 39.5, -1.1, 1, 3]],
  ash: [['tank', 86, -13, 1.35, 0, 4]],
  school: [['tank', 4, 62, .05, 1, 0]],
  boston: [['tank', -19.5, 113.5, -.70, 0, 0]]
};
/** what is said when one arrives */ const ANY = 'Nobody is here but you. Drive anything you find'; export const NOTE = Object.fromEntries(Object.keys(LOTS).map(k => [k, ANY]));
export const sides = id => [...new Set((LOTS[id] || []).map(l => l[4]))];
export function stock(g, id) { for (const [k, x, z, yaw, side, n] of LOTS[id] || []) g[k](x, z, yaw, { side, n }) }
