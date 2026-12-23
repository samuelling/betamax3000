# BetaMax3000

A first-person battle on Mayflower Beach, Dennis, Cape Cod, at low tide and first light. It runs in the browser (three.js, WebGL 2) with its own renderer. Hold the dune crest, then the parking lot, then the white house, until the helicopters come.

**Play it: https://linglab.org/betamax3000/** (a computer with a proper graphics chip is best; the first load is about 70 MB)

It grew out of an earlier game, Betamax, whose battle ran in rewind. That part is not in this one yet.

## Run it yourself

    npm install
    npm run build
    npm start          # then open http://localhost:8080

Needs Node 20 or newer. `dist/` is the whole game and can be put on any static web server. Every push to `main` builds it and puts it on linglab.org (`.github/workflows/site.yml`).

| | |
|---|---|
| Move, look | WASD, mouse |
| Sprint, crouch, jump or vault | Shift, C, Space |
| Fire, sights, reload | left mouse, right mouse, R |
| Rifle, sidearm, AT4 | 1, 2, 3 (Q swaps) |
| Grenade, rifle butt | G, V |
| Man a gun, take, restock, throw a grenade back | E |
| Beach charge you are looking at | X |
| Call-ins you have earned: mortars, drone, gunship | 4, 5, 6 |
| Pause, settings | Esc or P |

Gamepads work, and phones get touch controls.

## The battle
1. **The crest.** Man the fifty, blow the beach charges, hold the line.
2. **The west cut.** Smoke, attack drones, a gunship.
3. **Armor on the boardwalk.** Take an AT4.
4. **The lot.** Parked cars, fuel drums and propane tanks that go up.
5. **The white house.** Hold the windows, throw their grenades back, kill an APC from upstairs.
6. **The ride out**, behind the door gun.

If you fall you carry on as the nearest of your side. The menu can start at any chapter.

## Source (`src/`)
- `gl.js` lighting shared by every surface (four-layer sun shadows, sky light, traced room light, baked reflections, screen reflections on wet ground) and the image pipeline (occlusion, light shafts, half-resolution smoke, glow, film grade, VCR picture)
- `terrain.js` ground that tessellates around the camera and is dug by craters; sea; sky. `world.js` props, collisions, dune grass, yards. `lot.js` the parking lot: cars that take damage, burn and set each other off
- `plants.js` shrubs, cedars and pines grown from modelled sprays, with light passing through the leaves; `impostor.js` turns far trees into pictures of themselves. `houses.js` the Cape Cod houses, built board by board; `inside.js` the rooms of the one you can enter
- `crowd.js` soldiers: motion-capture blending, ragdolls, one draw per detail level. `men.js` soldier AI, indoors and out. `battle.js` the nine phases. `vehicles.js`, `ride.js` the helicopter, `drones.js` theirs
- `mount.js` the mounted fifties, `charges.js`, `frags.js` grenades, `callins.js`, `score.js`
- `fx.js` baked fluid effects, tracers, debris. `player.js` movement and shooting. `hands.js` the arm rig (solved grips, elbows, finger motion). `view.js` weapon parts, reloads, throws, swaps. `input.js` mouse, keyboard, gamepad, touch. `hud.js`, `audio.js`, `talk.js` what the soldiers shout

## Asset tools (`tools/`), only needed to change assets
Run them from the top folder. Everything the game loads is already in `public/`.

- `pack.mjs` packs the models in `assets/`, `forge/` and Poly Haven (fetched on demand) into `public/a/models.json`; `textures.py` does the textures after it
- `envbake.c` sky reflections; `fx/sim.c` and `fx/pack.py` the smoke, fire and dirt simulations; `gi.mjs` and `gi.c` trace how light gets into the house and bounces round it
- `forge/` things made from scratch in code (Blender as a Python module, `pip install bpy`): `at4.py`, `pistol.py` (sidearm and grenade), `fifty.py` (mounted gun, attack drone, detonator), `hands.py` (glove; sleeve by cloth simulation), `grip.py` (bends the hand round the real weapon surface; `gripview.py` to look), `plants.py`, `siding.py`. Their models are in `forge/`, their textures go to `public/a/t/`
- `voices.py` speaks the newer lines, `foley.py` makes the newer effects, `score.py` writes and plays the two music cues, `sounds.mjs` bundles `sounds/`

Checks, after `npm i --no-save playwright` and `node build.mjs --dev`: `flow.mjs` clicks through menu, play and pause (`touch` for a phone); `shot.mjs` takes stills or runs a script in the page; `war.js` is a whole battle hands-off; `play.js` is a stand-in player of middling skill, for balance:

    QS="lo&dev&seed=5" node tools/shot.mjs - "$(cat tools/play.js)"

## Credits

**Public domain (CC0), [Poly Haven](https://polyhaven.com):** sky "Kloppenheim 06"; the ground and material scans in `assets/tex`; the scanned models in `assets/ph` (listed in `assets/polyhaven_credits.json`) and those `tools/pack.mjs` fetches: furniture, clocks, lamps, pictures, the covered car, propane tank, trash can and others.

**Creative Commons Attribution (CC BY 4.0), from Sketchfab.** Resized and recompressed; the two rifles are repainted per side:
- "low-poly SIG MCX Spear" by D_U: https://sketchfab.com/3d-models/low-poly-sig-mcx-spear-36ac159795ae465e8a4d44068bbaf434
- "low-poly VHS 2" by D_U: https://sketchfab.com/3d-models/low-poly-vhs-2-e70118269cc548d09de332088fc88904
- "BTR-90 Rostok" by 42manako: https://sketchfab.com/3d-models/btr-90-rostok-f4568f2e30f3473f8ef6e9c7172d2c14
- "Sikorsky UH-60M Blackhawk" by Muhamad Mirza Arrafi: https://sketchfab.com/3d-models/sikorsky-uh-60m-blackhawk-12b4e525676a49678ac3006b360c8750
- "Generic passenger car pack" by Comrade1280: https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5
- "Lightbody '90 MD Utility - Low poly model" by Daniel Zhabotinsky: https://sketchfab.com/3d-models/lightbody-90-md-utility-low-poly-model-d3aca50a8f2b4917bb9f4ce2bf1ccfe5

**Motion capture.** Walk, run and idle via the three.js Soldier example (Mixamo). CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu; the database was created with funding from NSF EIA-0196217. Rifle clips from the animations in these CC BY models, baked onto the game's own skeleton:
- "Game Ready Military Character" by Pure Gamer Studios: https://sketchfab.com/3d-models/game-ready-military-character-8cd04f8d8ca94f7fb911fef2d3802f13
- "Tactical Soldier (game ready) low poly" by MissingTray1151: https://sketchfab.com/3d-models/tactical-soldier-game-ready-low-poly-2bfce585144d4403a3ddf76a0e65767a
- "Futuristic soldier (lowpoly)" by SlagPerch 3D: https://sketchfab.com/3d-models/futuristic-soldier-lowpoly-5ebade1ccbff4adb91ddd3a4d1fcd541
- "Marine_Walk_with_rifle" by Elisey: https://sketchfab.com/3d-models/marine-walk-with-rifle-094a698e3ddf44cc87385eadea1350e2

**Soldiers and hands:** MakeHuman base mesh, body shapes and joint weights (CC0, makehumancommunity.org). The uniform, equipment, textures and rig were made for this game.

**Voices:** ElevenLabs for the first lines, Kokoro (Apache-2.0, run offline) for the later ones. **Sound effects:** ElevenLabs for the first set; the later ones are those recordings cut and layered, plus synthesis. **Music:** written and synthesized in `tools/score.py`.

Everything else (launcher, sidearm, grenade, mounted gun, drones, landing craft, plants, houses and rooms, effects, code) was made for this game.
