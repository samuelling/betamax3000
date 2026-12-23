# How the weapons are really held

What every hold in the game is modelled on. The photographs were looked at, not copied: none of them is in the game.

| Weapon | What the photographs and manuals show | In the game |
|---|---|---|
| **M7 rifle** (yours; the Cape Cod side's) | The support hand clamps the *bare* handguard near its front end: palm on the near lower side, thumb over the top rail, three fingertips up the far lower edge, forefinger pointing forward along it. The firing hand is high, palm behind the grip, wrist low; the trigger finger lies straight along the receiver until it is time to shoot. [1] [2] | `m7_fore`, `m7_safe`, `m7_trig`, `m7_pull`. No front grip. |
| **VHS-2 bullpup** (the Texans') | The support hand lies under the front of the bare handguard, fingers up the far side, thumb on the near side, elbow down. [3] | `bull_aim`, `bull_car` in `fist.json` |
| **Carrying a rifle** across the chest or at a run | From below, square across the handguard, wrist straight. | `*_car` in `fist.json`; `src/grasp.js` goes from one to the other by where the rifle is against his shoulder |
| **Pistol** | The backstrap is covered by the hand, web as high as it goes. The support hand's fingers close over the firing hand's; both thumbs point forward, the firing hand's resting on the other. [4] | `p_*`, `p_sup` |
| **M136E1 / AT4** | The current model has a folding grip near the muzzle: the left fist is on it. The right hand lies flat on the side of the tube, fingers over the top in front of the firing mechanism, thumb behind them on the red button, forearm coming up from below. (The older M136 had no front grip; the left hand held the sling at the muzzle.) [5] | `a_fore`, `a_hold`, `a_press` |
| **Hand grenade** | Thrown left-handed here, so: grenade *upside down*, safety lever under the thumb between its first and second joints, fingers round behind, ring away from the palm. [6] | `f_hold` |
| **M2 .50** | A hand on each spade grip, fingers round the outside, both thumbs on the butterfly trigger. | `m_hold`, `m_press`, `clasp()` in `src/grasp.js` |

1. U.S. Army photo by Capt. Andrew Lightsey IV, 101st Airborne Division, October 2024 (public domain): <https://commons.wikimedia.org/wiki/File:XM7_rifle.jpg>
2. The same grip from the shooter's side: <https://www.luckygunner.com/lounge/how-to-hold-an-ar15-foregrip/>, <https://blog.primaryarms.com/guide/what-is-the-c-clamp-grip-on-an-ar15/>
3. Photographs of soldiers firing the VHS-2, in magazine reviews of the rifle.
4. The two-handed grip as shooting schools and holster makers photograph it, from the side and from behind the sights.
5. U.S. Army photo by Paolo Bovo, 173rd Airborne Brigade, December 2022 (public domain): <https://www.dvidshub.net/image/7544053/m136e1-at4-cs-confined-space-light-anti-armor-weapon-training>
6. FM 3-23.30, *Grenades and Pyrotechnic Signals*, chapter 3: <https://www.globalsecurity.org/military/library/policy/army/fm/3-23-30/ch3.htm>

## Making them again

```
node tools/forge/dump.mjs <geometry dir>                                  # weapon surfaces
python tools/forge/hold.py  <hand dir> <geometry dir> src/grips.json      # rifle and pistol, both hands
python tools/forge/grip.py  <hand dir> <geometry dir> src/grips.json      # launcher, grenade, detonator, fifty
python tools/forge/clasp.py <hand dir> <geometry dir> tools/forge/fist.json        # the soldiers' left hand, one shape for both rifles
python tools/forge/fist.py  <makehuman data> body.npz <open-handed trooper_cape.glb> assets/models/trooper_cape.glb   # bends it into the mesh, prints FORE for src/grasp.js
node tools/pack.mjs trooper spear_w bullpup_w
```
The hand dir holds `rig.json` and `glove.npz`, both written by `hands.py`. Every solver takes the names of single holds at the end, to redo only those.
