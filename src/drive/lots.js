// Which of them stands where, in Explore mode. x, z, which way it looks; whose it is; its number
export const LOTS = {
  beach: [['tank', 13, 6, .35, 0, 0]],
  sandwich: [['tank', 46, 1.6, 1.52, 1, 1]]
};
export function stock(g, id) { for (const [k, x, z, yaw, side, n] of LOTS[id] || []) g[k](x, z, yaw, { side, n }) }
