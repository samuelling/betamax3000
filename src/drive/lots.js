// Which of them stands where, in Explore mode: what, x, z, which way it looks; whose it is; its number
export const LOTS = {
  beach: [['tank', 13, 6, .35, 0, 0], ['carrier', 24.5, 6.6, 1.2, 1, 0], ['bird', 38, 39.4, -.9, 0, 0], ['hover', -34, -26, 2.9, 1, 0]],
  sandwich: [['tank', 14, 1.6, 1.54, 1, 1], ['carrier', 22.5, -8.6, 1.57, 1, 0], ['bird', 45.8, 32.2, 2.2, 0, 0], ['hover', 64, -88, -.78, 1, 0]],
  bomb: [['tank', -20, -1.8, -1.62, 0, 2], ['carrier', -9.3, 4.5, 1.57, 1, 0], ['bird', -16, -18.3, -1.2, 0, 0]],
  port: [['tank', -11.5, 39.5, -1.1, 1, 3], ['carrier', 4.8, 48.4, 1.3, 1, 0], ['bird', -29.5, 39, -.8, 0, 0]],
  ash: [['tank', 86, -13, 1.35, 0, 4], ['carrier', 37.8, -12.9, 1.9, 1, 0], ['bird', 99.5, -15.7, .4, 0, 0]],
  school: [['tank', 4, 62, .05, 1, 0], ['carrier', -41.7, 20, 1.6, 1, 0], ['bird', -34, 33, -.6, 1, 0]],
  boston: [['tank', -19.5, 113.5, -.70, 0, 0], ['carrier', -28.8, 131.3, -.62, 1, 0], ['bird', -46, 78, .5, 0, 0]],
  bridge: [['carrier', -153, 0, -1.55, 1, 0], ['bird', -186, -3.5, -1.57, 0, 0]]
};
/** And in the chapters that run backwards: one that has been left standing with its hatch open, where nobody on the tape ever walks through it, and not far from the way most of them take (fleet.js) */
export const LEFT = {
  beach: [['tank', 1, 81, -.4, 0, 0]],
  sandwich: [['tank', 20, -24, 0, 1, 1]],
  port: [['tank', -19, 50, 0, 1, 3]],
  ash: [['tank', 56, -28, 2.09, 0, 4]],
  boston: [['tank', -22, 122, -.70, 0, 0]]
};
/** what is said when one arrives */ const ANY = 'Nobody is here but you. Drive anything you find'; export const NOTE = Object.fromEntries(Object.keys(LOTS).map(k => [k, ANY]));
export const sides = id => [...new Set((LOTS[id] || []).map(l => l[4]))];
export function stock(g, id) { for (const [k, x, z, yaw, side, n] of LOTS[id] || []) g[k](x, z, yaw, { side, n }) }
