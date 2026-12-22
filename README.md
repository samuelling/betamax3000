# Betamax: Mayflower Beach, web version

The forward-play beach battle in the browser (three.js, WebGL 2). It began as a port of `godot/` and has since grown past it: its own renderer, a house you can fight in, and a longer battle.

    npm install && node build.mjs      # -> dist/ (serve it with any static server)

## The battle
1. **The crest.** Man the fifty, blow the beach charges (X), hold the line. 2. **The west cut.** Smoke, attack drones, a gunship. 3. **Armor on the boardwalk.** Take an AT4. 4. **The lot.** Parked cars, fuel drums and propane tanks that go up. 5. **The white house.** Hold the windows, throw their grenades back, kill an APC from upstairs. 6. **The ride out**, behind the door gun.

Kills earn call-ins: mortars (4), a drone you fly yourself (5), a gunship run (6). If you fall you carry on as the nearest of your side. The menu can start the tape at any chapter.

## Source (`src/`)
- `gl.js` lighting shared by every surface (four-layer sun shadows, sky light, traced room light, baked reflections, screen reflections on wet ground) and the image pipeline (occlusion, light shafts, half-resolution smoke, glow, film grade, VCR picture)
- `terrain.js` ground that tessellates around the camera and is dug by craters; sea; sky. `world.js` props, collisions, dune grass, yards. `lot.js` the parking lot: cars that take damage, burn and set each other off
- `plants.js` shrubs, cedars and pines grown from modelled sprays, with light passing through the leaves; `impostor.js` turns far trees into pictures of themselves. `houses.js` the Cape Cod houses, built board by board; `inside.js` the rooms of the one you can enter
- `crowd.js` soldiers: motion-capture blending, ragdolls, one draw per detail level. `men.js` soldier AI, indoors and out. `battle.js` the nine phases. `vehicles.js`, `ride.js` the helicopter, `drones.js` theirs
- `mount.js` the mounted fifties, `charges.js`, `frags.js` grenades, `callins.js`, `score.js`
- `fx.js` baked fluid effects, tracers, debris. `player.js` movement and shooting. `hands.js` the arm rig (solved grips, elbows, finger motion). `view.js` weapon parts, reloads, throws, swaps. `input.js` mouse, keyboard, gamepad, touch. `hud.js`, `audio.js`, `talk.js` what the soldiers shout

## Asset tools (`tools/`), only needed to change assets
`pack.mjs` models from `godot/assets` -> `public/a/models.json`; `textures.py` textures; `envbake.c` sky reflections; `fx/sim.c` + `fx/pack.py` the smoke, fire and dirt simulations; `gi.mjs` + `gi.c` trace how light gets into the house and bounces round it.
`forge/` things made from scratch in code (Blender as a Python module): `at4.py`, `pistol.py` (sidearm and grenade), `fifty.py` (mounted gun, attack drone, detonator), `hands.py` (glove; sleeve by cloth simulation), `grip.py` (bends the hand round the real weapon surface; `gripview.py` to look), `plants.py`, `siding.py`. Their models are in `web/forge/`, their textures go straight to `public/a/t/`.
Sound: `voices.py` speaks the newer lines, `foley.py` makes the newer effects, `score.py` writes and plays the two music cues, `sounds.mjs` bundles `sounds/`.
Checks: `shot.mjs` (stills), `flow.mjs` (clicks through menu, play, pause; `touch` for a phone), `war.js` (a whole battle hands-off) and `play.js` (a stand-in player of middling skill, for balance): `QS="lo&dev&seed=5" node tools/shot.mjs - "$(cat tools/play.js)"`. Add `?dev` for the `D` console object.

## Credits
Scans and sky: Poly Haven (CC0), sky "Kloppenheim 06". Soldiers and hands: MakeHuman base (CC0), sculpted in code. Parked cars: Comrade1280's car pack (CC BY). Launcher, sidearm, grenade, mounted gun, drone, plants, houses and rooms: made in code for this game. Voices: ElevenLabs for the first lines, Kokoro (Apache-2.0, run offline) for the later ones. Sound effects: ElevenLabs for the first set; the later ones are those recordings cut and layered, plus synthesis. Music: written and synthesized in `tools/score.py`. Everything else as in `godot/README.md`.
