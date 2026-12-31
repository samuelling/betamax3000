// Which of them stands where, in Explore mode: what, x, z, which way it looks; whose it is; its number
export const LOTS = {
  beach: [['tank', 13, 6, .35, 0, 0]],
  sandwich: [['tank', 14, 1.6, 1.54, 1, 1]],
  bomb: [['tank', -20, -1.8, -1.62, 0, 2]],
  port: [['tank', -11.5, 39.5, -1.1, 1, 3]],
  ash: [['tank', 86, -13, 1.35, 0, 4]],
  school: [['tank', 4, 62, .05, 1, 0]],
  boston: [['tank', -19.5, 113.5, -.70, 0, 0]]
};
/** what is said about it when one arrives */ export const NOTE = { beach: 'Nobody is here but you, and a tank on the sand', sandwich: 'Nobody is here but you, and a tank in the road', bomb: 'Nobody is here but you, and a tank in Main Street', port: 'Nobody is here but you, and a tank by the tracks', ash: 'Nobody is here but you, and a tank in the car park', school: 'Nobody is here but you. There is a tank in the yard', boston: 'Nobody is here but you, and a tank on the Common' };
export const sides = id => [...new Set((LOTS[id] || []).map(l => l[4]))];
export function stock(g, id) { for (const [k, x, z, yaw, side, n] of LOTS[id] || []) g[k](x, z, yaw, { side, n }) }
