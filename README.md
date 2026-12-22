# Betamax: Mayflower Beach, web version

The forward-play beach battle in the browser (three.js, WebGL 2). Same battle as `godot/`, rebuilt with its own renderer.

    npm install && node build.mjs      # -> dist/ (serve it with any static server)

## Source (`src/`)
- `gl.js` lighting shared by every surface (four-layer sun shadows, sky light, baked reflections, screen reflections on wet ground) and the image pipeline (occlusion, light shafts, half-resolution smoke, glow, film grade, VCR picture)
- `terrain.js` ground that tessellates around the camera and is dug by craters; sea; sky. `world.js` props, collisions, dune grass, yards
- `plants.js` shrubs, cedars and pines grown from modelled sprays, with light passing through the leaves. `houses.js` the Cape Cod houses, built board by board
- `crowd.js` soldiers: motion-capture blending, ragdolls, one draw per detail level. `men.js` soldier AI. `battle.js` the seven phases. `vehicles.js`
- `fx.js` baked fluid effects, tracers, debris. `player.js` movement and shooting. `hands.js` the arm rig (solved grips, elbows, finger motion). `view.js` weapon parts, reloads, throws, swaps. `input.js` mouse, keyboard, gamepad, touch. `hud.js`, `audio.js`

## Asset tools (`tools/`), only needed to change assets
`pack.mjs` models from `godot/assets` -> `public/a/models.json`; `textures.py` textures; `envbake.c` sky reflections; `sounds.mjs`; `fx/sim.c` + `fx/pack.py` the smoke, fire and dirt simulations.
`forge/` things made from scratch in code (Blender as a Python module): `at4.py`, `pistol.py` (sidearm and grenade), `hands.py` (glove; sleeve by cloth simulation), `grip.py` (bends the hand round the real weapon surface; `gripview.py` to look), `plants.py`, `siding.py`. Their models are in `web/forge/`, their textures go straight to `public/a/t/`.
Checks: `shot.mjs` (stills), `flow.mjs` (clicks through menu, play, pause), `war.js` (a whole battle hands-off: `QS="lo&dev&seed=5" node tools/shot.mjs - "$(cat tools/war.js)"`). Add `?dev` for the `D` console object.

## Credits
Scans and sky: Poly Haven (CC0), sky "Kloppenheim 06". Soldiers and hands: MakeHuman base (CC0), sculpted in code. Launcher, sidearm, grenade, plants and houses: made in code for this game. Everything else as in `godot/README.md`.
