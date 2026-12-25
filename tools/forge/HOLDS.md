# How the weapons are really held

What every hold in the game is modelled on. The photographs were looked at, not copied: none of them is in the game.

**A hold is judged from the player's eye**, not from the side. The rifle's went through six before it was right:

1. The clamp (thumb over the top rail) pointed the hand straight away from the eye, so the forearm hid it.
2. A fist on a short, thin front grip squeezed four fingers round a pencil and looked strained.
3. From below on the bare handguard is how many people really hold a rifle, but from the eye you look into the palm, with the thumb on the left. That is also what the back of a *right* hand looks like, and that is what people saw.
4. A fist on a front grip, its back and thumb side to the eye, was a left hand at last. But it hid the grip, the thumb and the fingers behind itself: a closed fist beside the gun, holding nothing.
5. The same hand turned further round the post, and the post longer, slimmer (29 mm by 33 mm) and in the colour of the rifle: the thumb lies across the side you see, the fingertips come back round the right of it, and the grip shows between them and below. But the hand stood at 28 degrees to the forearm, and nobody holds a rifle like that.
6. The hand turned back until it points where the forearm points, and the elbow of whoever holds a long gun put where the forearm runs straight on from the hand (`straight()` in `src/hands.js`). This is the one.

What to look for: what is held, and the thumb and the fingertips closing round it from both sides; fingers bent evenly and lying side by side; forearm, wrist and knuckles in one line on anything with a front grip.

| Weapon | What the photographs and manuals show | In the game |
|---|---|---|
| **M7 rifle, in your hands** | A front grip under the handguard, the whole left hand closed round it: palm on its left, four fingers round the far side with their tips back on the right, thumb across the side that faces you. The left elbow hangs near the ribs, so the forearm comes up from beneath you and runs into the hand with a straight wrist. [1] The firing hand is high, palm behind the grip, wrist low; the trigger finger lies straight along the receiver until it is time to shoot. [2] The two sniper rifles are held the same way. | `m7_fore`, `m7_safe`, `m7_trig`, `m7_pull`; the grip is `RG` in `src/foregrip.js` |
| **M7 rifle, the Cape Cod soldiers'** | The support hand clamps the *bare* handguard near its front end: palm on the near lower side, thumb over the top rail, fingertips up the far lower edge. [2] [3] | `spear_aim` in `fist.json` |
| **VHS-2 bullpup** (the Texans') | The support hand lies under the front of the bare handguard, fingers up the far side, thumb on the near side, elbow down. [4] | `bull_aim`, `bull_car` in `fist.json` |
| **Carrying a rifle** across the chest or at a run | From below, square across the handguard, wrist straight. | `*_car` in `fist.json`; `src/grasp.js` goes from one to the other by where the rifle is against his shoulder |
| **Pistol** | The backstrap is covered by the hand, web as high as it goes. The support hand's fingers close over the firing hand's; both thumbs point forward, the firing hand's resting on the other. [5] | `p_*`, `p_sup` |
| **M136E1 / AT4** | The current model has a folding grip near the muzzle: the left fist is on it. The right hand lies flat on the side of the tube, fingers over the top in front of the firing mechanism, thumb behind them on the red button, forearm coming up from below. (The older M136 had no front grip; the left hand held the sling at the muzzle.) [6] | `a_fore`, `a_hold`, `a_press` |
| **Hand grenade** | Thrown left-handed here, so: grenade *upside down*, safety lever under the thumb between its first and second joints, fingers round behind, ring away from the palm. [7] | `f_hold` |
| **M2 .50** | A hand on each spade grip, fingers round the outside, both thumbs on the butterfly trigger. | `m_hold`, `m_press`, `clasp()` in `src/grasp.js` |

1. Photographs taken by shooters over their own rifles, and first-person views in current military games.
2. U.S. Army photo by Capt. Andrew Lightsey IV, 101st Airborne Division, October 2024 (public domain): <https://commons.wikimedia.org/wiki/File:XM7_rifle.jpg>
3. The same grip from the shooter's side: <https://www.luckygunner.com/lounge/how-to-hold-an-ar15-foregrip/>, <https://blog.primaryarms.com/guide/what-is-the-c-clamp-grip-on-an-ar15/>
4. Photographs of soldiers firing the VHS-2, in magazine reviews of the rifle.
5. The two-handed grip as shooting schools and holster makers photograph it, from the side and from behind the sights.
6. U.S. Army photo by Paolo Bovo, 173rd Airborne Brigade, December 2022 (public domain): <https://www.dvidshub.net/image/7544053/m136e1-at4-cs-confined-space-light-anti-armor-weapon-training>
7. FM 3-23.30, *Grenades and Pyrotechnic Signals*, chapter 3: <https://www.globalsecurity.org/military/library/policy/army/fm/3-23-30/ch3.htm>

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
