// Everything you can carry, and how each one behaves. Slot one is a rifle, slot two the pistol, slot three whatever you last picked up.
// kick: how hard it jumps in the hands [back from the hip, back on the sights, up from the hip, up on the sights, twist]. mz: the muzzle, in weapon space.
const K = [1.05, .72, .85, .30, .9];
export const ARMS = {
  m7: { name: 'M7  6.8 mm', mag: 25, res: 175, dt: .086, auto: true, dmg: 58, hs: 2.6, k: [.78, .30], hip: 1.5, sight: .07, zoom: .70, rl: true, snd: 'shot_player', how: 'rifle', long: true, brass: 1, mz: [0, .035, -.45], kick: K, hp: [.130, -.124, -.395], hr: [1.5, 6.8, -6], ap: [0, -.0975, -.225] },
  m18: { name: 'M18  9 mm', mag: 17, res: 68, dt: .12, auto: false, dmg: 36, hs: 2.4, k: [1.2, .4], hip: 1.7, sight: .22, zoom: .82, rl: true, snd: 'shot_pistol', how: 'pistol', side: true, ads: 6.6, mz: [0, 0, -.10], kick: [.735, .50, 1.87, .66, .9], hp: [.075, -.098, -.44], hr: [1, 3, 2], ap: [0, -.0146, -.45] },
  at4: { name: 'AT4', mag: 1, res: 0, dt: 1, auto: false, dmg: 500, hs: 1, k: [3, 1], hip: .5, sight: .15, zoom: .74, rl: false, snd: 'rocket', how: 'rocket', rocket: true, tube: true, once: true, mz: [0, 0, -.52], kick: [.735, .50, 1.87, .66, .9], hp: [.165, -.090, -.210], hr: [2.5, 6, -13], ap: [.038, -.098, -.265] },
  // the bolt gun: one round, one man, and then a second and a quarter to think about it. The round takes its time and falls on the way
  mk22: { name: 'Mk 22  .338', mag: 10, res: 40, dt: 1.34, auto: false, dmg: 260, hs: 2, k: [2.6, .5], hip: 4.2, sight: 0, zoom: .80, rl: true, snd: 'shot_338', how: 'sniper', long: true, bolt: true, v: 905, drag: .00036, pen: 2, wall: 2.6, metal: 5, flash: 1.5, ads: 3.1, back: .94, mz: [0, .036, -.80], kick: [2.3, 1.9, 1.9, 1.1, 1.3], hp: [.128, -.132, -.40], hr: [1.8, 6.4, -6.5], ap: [0, -.121, -.2114], scope: { z: [6, 10, 16], y: .121, up: 1.05, sway: 1 } },
  // the fifty you can carry: it does not care what is in the way
  m107: { name: 'M107  .50', mag: 10, res: 30, dt: .42, auto: false, dmg: 900, hs: 1.5, k: [3.4, .8], hip: 4.6, sight: .02, zoom: .80, rl: true, snd: 'shot_107', how: 'fifty2', long: true, brass: 2.15, v: 853, drag: .00042, pen: 5, wall: 6.5, metal: 38, flash: 2.3, ads: 2.6, back: .86, mz: [0, .036, -.86], kick: [3.1, 2.6, 2.4, 1.5, 1.7], hp: [.130, -.136, -.40], hr: [1.6, 6.0, -6], ap: [0, -.127, -.2114], scope: { z: [5, 8, 12], y: .127, up: 1.5, sway: 1.35 } },
  // six forty-millimetre rounds, lobbed
  m32: { name: 'M32  40 mm', mag: 6, res: 12, dt: .40, auto: false, dmg: 0, hs: 1, k: [2.0, .6], hip: 1.2, sight: .25, zoom: .80, rl: true, snd: 'shot_40', how: 'forty', long: true, shells: true, lob: 78, flash: 1.0, ads: 4.2, back: .8, mz: [0, .036, -.42], kick: [1.8, 1.3, 1.5, .8, 1.1], hp: [.135, -.130, -.36], hr: [2, 6, -5], ap: [0, -.1105, -.255] }
};
/** with a silencer on it: a cough, no flash, and a round slow enough not to crack. The tube makes it a hand longer (view.js: can) */
export const QUIET = { mk22: { name: 'Mk 22, silenced', hush: true, snd: 'shot_hush', flash: .11, v: 560, dt: 1.22, k: [1.9, .4], kick: [1.7, 1.4, 1.4, .8, 1], mz: [0, .036, -1.02] }, m18: { name: 'M18, silenced', hush: true, snd: 'shot_hushp', flash: .09, k: [1.05, .35], mz: [0, 0, -.245] } };
/** one of them, loaded (or, with 0, still lying somewhere) */
export const arm = (id, own = true, hush = false) => ({ id, ammo: own ? ARMS[id].mag : 0, own: !!own, ...ARMS[id], ...(own ? {} : { res: 0 }), ...(hush ? QUIET[id] : {}) });
