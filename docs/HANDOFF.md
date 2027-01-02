# Working on Betamax3000

For whoever goes on with this, with no memory of how it was made. The README tells what the game is; this tells how to change it without breaking it. State: Friday, January 1, 2027, in the evening.

- **Live:** https://linglab.org/betamax3000/ is the branch `main`. Every push to `main` is built by GitHub (`.github/workflows/site.yml`) and is there after one to two minutes. There is no other step, and nothing between a push and the players: so nothing goes on `main` that has not been looked at as a preview.
- **Branches:** `main` (live), `next` (only the newest preview, overwritten each time). Work on a branch of your own.
- The owner plays the live version while work goes on, and writes in between. He judges by what he sees, hears and feels: put things live piece by piece, and tell him in a few plain sentences what he can try and where.

## The loop

```
npm ci                                      # once: three, esbuild, playwright come with it or are on the machine
tools/ship/check.sh                         # builds dist/ for testing and looks for the usual mistakes
tools/ship/preview.sh                       # puts the working folder at …/betamax3000/next-<sha>.html (one to two minutes); last line: "200 <sha>"
git commit …  &&  tools/ship/publish.sh     # puts the newest commit on main and waits until it is live
```

`check.sh` is clean when it says nothing but `built … KB` and `suspicious comments: 0`. Give `preview.sh` and `publish.sh` ten minutes before calling them stuck. `gh` has to be signed in. GitHub sometimes loses its own package ("No artifacts named github-pages"): both scripts run the build once more by themselves.

What has bitten before:

- The code is very dense, many statements to a line. **Never put a `//` comment in the middle of a line of code**: the rest of the line is gone, and it still builds. `check.sh` looks for that. Use `/* … */`.
- `};` before `else if` builds and is wrong. Edit with small scripts that check how often the old text occurs.
- No lookbehind in regular expressions, no canvas `filter`: older Safari cannot read them.
- Files under `public/a` are packed: pictures, models and sounds go in through `tools/` (below), never by hand.
- The repository is public. No private details in code, notes or commit messages, and never the raw recordings the sounds were cut from.

## Looking at it

Pages take these after `?` (join with `&`):

| | |
|---|---|
| `tape=beach` `sandwich` `ship` `bomb` `port` `boston` `school` `ash` `home` `ranch` | which chapter |
| `as=0` / `as=1` | begin on the Northern side / the Southern side |
| `side=…` | a mission by itself (keys in `src/ms/index.js`), or `side=walk`: Explore mode |
| `play=forward` | the battle on the beach, the right way round |
| `keep` | with `peek` or `dev`: marks are written down after all, in a place of their own (`betamax-mark-try`). Without it such a page leaves nothing behind |
| `quiet` | no sound, whatever the settings say. Always, when testing on somebody else's machine |
| `peek` | the published game with `window.PEEK = {S,G,T,AU,IN,RU,FX,WD}` |
| `dev` | the test build, with `window.D` (much more) and no menu film; `step`: it only moves when asked, `D.step(1/60)`; `seed=5` |
| `phone&q=1` | what a phone gets |
| `lo`, `px=.2` | few pixels, no waiting for programs: for machines without a graphics chip |
| `salt=123` | with `peek` or `dev`: every program is one this machine has never seen, as on a first visit |
| `mark&hop=0&skill=.8` | how the test player plays |

**In a real browser with a graphics chip** (a preview or the live page) type helpers into the page: `tools/bench/README.md` lists them. They are uploaded with every preview at `next/try-<sha>/`. A page that is not in front does not go on; an automated Chrome cannot catch the mouse, and pauses the game: `PEEK.IN.inp.onPause = () => { }`.

**Without one** the runners in `tools/bench/` draw in software. Slow, but they do everything: ask a page something, let a test player through a whole chapter, tap on a phone, measure memory. One at a time (`lane.sh`), or the picture is lost and looks like a fault of the game.

What to check before anything goes live: the thing itself, seen, from the player's eye; that the chapter can still be finished from both sides (`chapter.mjs … play`); no errors; how long the pictures take when something big happens; a phone page if it costs memory (Boston stays under about 800 MB there). If only the drawing code changed, `cmp.js` compares the same views on the old and the new build: anything but smoke has to come out the same.

## Where things are

`src/main.js` starts everything and holds the loop. `src/state.js` has `S`, which everybody shares: `S.player`, `S.battle`, `S.rw` (the tape), `S.ms` (a mission), `S.sub` (a mission inside a chapter), `S.lv` (the chapter), `S.cam`, `S.clock`, `S.phone`, `S.touch`, `S.light` (2: an old phone, nothing breaks), `S.set` (settings).

| | |
|---|---|
| the tape | `rewind.js` (you, loose on it), `tape.js`, `fxtape.js` (smoke and noise by the tape's clock), `turn.js` (missions inside a chapter), `tapes/*.js` (the director of each battle), `walked.json` (where people walk when something has fallen) |
| story | `story.js`: `STORY` (what Nell says: `open`, `run`, `at`, `end`), `TURNS` (where a tape stops, for which mission), `GUIDE`; `goal.js` (the circle and the trail), `guide.js` (Nell shows the way), `osd.js` (what is written on the picture) |
| you | `player.js`, `view.js` (weapons in the hand), `hands.js`, `limb.js` (one arm for every hand in the game, with the range of real joints), `climb.js`, `slide.js`, `prone.js`, `melee.js`, `input.js`, `pad.js` (PS5), `phone.js` |
| others | `men.js`, `crowd.js` (bodies), `hero.js`, `battle.js`, `nav.js`, `talk.js` |
| places | `levels.js`, `lv/*.js`, `lv/boston/*`, `lv/school/*`; `terrain.js`; `world.js` (what is solid) |
| breaking | `ruin.js` (a building in pieces), `raze.js` (makes one out of anything built by hand), `gone.js` (what goes with it), `dust.js`, `mound.js`, `rubble.js`, `shatter.js` (what falls on a tape at a fixed time), `cars.js`, `frail.js` (small things, trees, poles), `loose.js` (everything else, in Explore), `lv/boston/block.js`, `marks.js`, `wreck.js` |
| the biggest, in Explore | `lv/boston/beacon.js` (36 floors), `lv/span.js` (the Sagamore Bridge), `lv/deck.js` (the ship), `lv/school/fall.js` (the school), `lv/spray.js` (what falls into water) |
| where a place ends | `lv/cordon.js` (the fence), `lv/pale.js` (the belt of wire around everything in the open country), deep water in `player.js` |
| missions | `ms/index.js` (list), `ms/live.js` (what they share), one file each; `ms/stroll.js` is Explore |
| marks | `ms/slip.js` (getting up again a few seconds back), `rewind.js` `save` `restore` `goOn` (the marks of a chapter), `bookmark.js` (what is written down on the device), `open.js` (which chapter the plain address opens) |
| drawing | `gl.js` (materials, light, passes), `quick.js` (draws most things without three.js), `assets.js`, `weld.js`, `lamps.js`, `shade.js` (the shadows of lamps), `fx.js`, `plume.js` (smoke far away is one body, not a string of clouds) |
| what grows | `plants.js`, `maple.js` (also the red oaks, `roak_*`), `oak.js` (Texas), `pines.js`, `turf.js`, `impostor.js`; a wood for the hills: `woodland()` in `lv/kit.js`. Leaves hang from the ends of twigs that exist; a spray seen edge-on fades |
| beyond the sets | `far/*` (the real country, see below) |
| films | `cutscene.js`, `public/a/f`, `tools/film/` (see below) |
| the keys | `input.js` (also which of the two it is, mouse or trackpad: `pointer()`), `pad.js` (the controller, and what every key is called on the screen: `cap()`), `keys.js` (the controls as a picture, on H, and the first few keys down the left side until each has been used), `now.js` (what every key does in this mission; both are made of that) |
| on the walls at home | `painting.js`: paintings where mirrors hung (a mirror in there would show a room with nobody in it), made with `tools/paint.py` out of pictures of the game |
| handwriting | `lv/pen.js` `write()` `chalk()`, real people's strokes in `lv/scribes.js` (`tools/hands.py`) |
| The Port | `lv/steelwork.js`, `lv/yard.js`, `lv/harbour.js`, `lv/machines.js`; its models come from `tools/forge/port*.py` |

Axes: x east, z south, y up, metres. A thing's front is −z; `yaw` turns to the left. Boxes in `world.js`: local x = dx·c − dz·s, local z = dx·s + dz·c.

`world.js`: `floorAt(x, z, y, step)` the ground under somebody at height y, `ceilAt`, `topAt`, `ray(from, dir, max)` with the answer in `hit`, `pushOut(p, radius, height)`, `addBox(x, y, z, hx, hy, hz, yaw, surf)`, `W.dyn` (things that move and are solid: every vehicle with `boxes`), `W.nav` (where one can walk; `lazy` and `work()` when something has fallen). The ground itself is a grid of half metres, `solid[]` in `terrain.js`. The player is kept inside `S.ms?.pen || S.lv.bounds`.

## Everything that breaks runs on one clock

`RU.D.t` in `ruin.js`. Whatever lets go has its whole way down worked out at once, and is then only a function of the time, so the tape can run back and it is whole again. `RU.D.back` runs it backwards, `RU.mend(t)` gives everything back. An explosion anywhere is `FX.explosion(p, size, {w, by, …})`, which calls `W.blast(p, strength, o)`; from there houses, landmarks, cars and people feel it. Strengths: C4 1.5 (w 1.45), rocket 1.25, mortar 1.2, drone 1.05, grenade about .85.

- **Boston's houses** (`lv/boston/block.js`): 76 of them, painted sheets until something goes off against them, then some hundreds of pieces with rooms behind.
- **Landmarks** (`marks.js`, `landmarks.js`): church, steeple, State House, St Paul's, King's Chapel, subway entrances. `mark(scene, id, frame, build, o)`: `build` is run a second time as a design that can be taken apart. `o.stay()` keeps it standing while somebody needs it.
- **Anything built by hand** (`raze.js`): `raze(id, kits, [x, ground, z], {mats, kind, boxes, hide, bl, …})` takes the `Kit`s and `Works` a thing was built with and makes a design of them that can be taken apart. `bl` says where its walls are and at what heights it has floors: when a storey has lost too much of them, everything above comes down. `legs` for what stands on legs, `topple` for what goes over like a tree, `stay: () => …` for what has to stand in the story, `mound: false` for sheet iron. The Port is made that way (`brk` in `lv/port.js`): cranes, silos two by two, the elevator, the harbour master's tower, the shed, every stack of containers, the wagons. The frame houses of Watertown are ordinary ones (`W.site`).
- **Watertown High** (`lv/school/fall.js`, in Explore only: on the tape there are people on every floor of it): five wings (`WINGS`), each with its bays and floors. Its walls come from the school's own shell with their light on them (`Shell.raise(…, boxes)` splits it, `raze` takes `{ mats, bb, geos }` instead of kits). **What stands in the rooms and hangs on the walls** goes with whatever is nearest to it (`gone.js`): a net of half metres over the whole school, a small 3D picture on the graphics chip that every surface in there asks (`LOOKS.fell = 2` while it is made; `Q.gone`, define `GONE` in `gl.js`), and that also says how far the sky is open over a room. Solid things, lamps, crates and radios are told by `net.block`, `net.thing`. When a fifth of a wing is down, the current fails (`ex.fail`).
- **Small things and trees** (`frail.js`): `KINDS` says for every placed copy (crates, tables, tents, fences) how strong a blast it takes and what flies about; trees go over. What was built in its place and only once takes part with `add({ p, h, r, need, bits, b, run, set })`: a camouflage net, a jetty, a camp fire (see `lv/ash.js`).
- **What nobody may ever touch is not worked out beforehand** (`near: 1`, on phones the landmarks too): `near()` in `ruin.js` begins with a design when somebody comes within 34 m of it or looks at it, and forgets it 170 m away. A blast on one nobody has thought about yet waits in `due` until it has been worked out, some tenths of a second.
- **What a wall leaves behind:** pieces that came to rest on a floor fall on when it goes (`slump`), details that touch nothing go with their neighbour (`host`), a hill of crushed stone grows with the heap (`mound.js`; what fell on a gallery or a container does not count, `onto`), and dust rolls out and stands (`dust.js`). All of it is a function of `D.t`, so it goes back as well. **Whatever is solid up there has to be among the `boxes` of its building** (a walkway, a ladder), or the pieces stay lying on it in the air.
- **Cars and the big ones** (`cars.js`): `park(scene, list)` many cars drawn as one until hit; `Hull` one car that takes damage; `stand(scene, id, x, z, heading, {hp, name, up})` a carrier or a helicopter to shoot at (`up`: how high above the land it stands, on a deck); `BIG` says how each of those tears apart; `hulk(v)` the wreck; `jolt` shakes everything near. **Only a real charge, rocket or shell reaches them** (it calls `W.jolt`): an `FX.explosion` set off by hand in a test does not. What a car loses when it goes up depends on how near the part was to the hit (`burst`): the shell always stays a car, black only after half a minute. A car stands on whatever ground is left under its four wheels (`settle`), also when the tape closes the crater again. Near by, flames are drawn by the shader itself (`tongue` in `fx.js`), on the clock of each puff, so that they burn backwards too.
- **Where a place ends, something stands that stops you**, in every chapter: `cordon(scene, {lines, gates, …})` builds chain link, razor wire, concrete across the streets and gates on wheels. In the country `pale.js` lays it around each place (`PALES[id]`; `S.pale`, whose gates open by the tape's clock for whatever drives in, `S.pale.show(false)` where it would be too early). It is built last (`WD.last`), so it can see what is there. The sea and the lake get deep and turn you round, a ship has a rail. A box with `wire = true` cannot be climbed, one with `thin` does not count as a wall to lean on. There must not be an invisible border anywhere: `tools/bench/body/edges.js` finds them.
- **Tall and thin things go over** (`FR.pole`): power poles, lamp masts, flagpoles, a gantry (`ground(x, z)`: what it falls on; `snap`: only across the road; `on(down)`: what goes with it). `FR.strung` for poles with wires between them: what is left of a wire hangs down from its neighbour.
- **What takes more than one charge** (`FR.tough`, `hold`: how much altogether, `wound(p)`: it was hit and holds): the arches of the bridge and the island of the ship 2.6 (two charges), One Beacon 3.9 (three). The hits are forgotten when the clock runs back past them.
- **A fall of the tape in Explore:** a `Shatter` that is not the building of anything gets a `clock` of its own (`falls()` in `loose.js`), so it falls when somebody brings it down. More of `Shatter`: `wait(f)` lets it come down from the place of the hit to both ends, `carry(i, M)` takes something along with piece i, `nearest(p)`, `deep` for what falls into the water. One Beacon does the same with `FALL` (`time()` in `beacon.js`).

- **In Explore everything else breaks as well** (`loose.js`): `adopt()` goes over the finished scene and gives whatever stands about and belongs to nothing (signs, benches, buses, searchlights) a place among the small things; what touches each other goes together (`pairs`), a gun on its mount goes with what it stands on (`rests`). `userData.keep = 1` leaves a thing alone, `userData.loose = 1` takes it even where a chapter has a way of its own, `userData.broke = on => …` says what goes with it. Furnished houses: `lived.js`. What hangs on a wall or stands on an upper floor goes with it through `RU.hang(…)`. A lamp goes out with `LP.out(lamp, on)`.

## Marks: nobody plays the same minute twice

Asked for on December 29. Three layers:

1. **Going down costs a few seconds.** In a mission `slip.js` writes down where you were every .3 seconds, if the ground is firm, you were not about to be seen and had some life left. When you fall, the tape slips back to the best of those places: what you have done stays done, those of your own side who fell since then get up again, and the others lose you for two seconds. Falling again in the same place goes further back, and they shoot a little worse. A mission says no with `slips(why) { return false }`, and what counts as firm ground with `firm(q)`. The pause menu still has the hard way back to the last mark.
2. **A chapter** marks when a circle is reached or cleared, and in every lull after 14 seconds (`rewind.js`, end of `run`).
3. **Closing the page costs nothing.** Every mark is written into `localStorage` (`bookmark.js`): the chapter with everybody who lies on the ground, a mission with what `memo()` gives (`recall(o)` takes it back), a mission inside a chapter with the chapter around it. The start page then says "Go on where you stopped", and the plain address opens the chapter one was in last, or the one that comes next (`open.js`, before anything else is read).

A new mission needs: `memo()` and `recall(o)` if there is more to it than the number of the mark, `noted()` wherever a mark is made (`save` in `live.js` does it), and a run through `tools/bench/body/slip.js` and `twice.mjs`.

## Materials, and why loading is short

- `pbr({c, r, m, spec, surf, fpars, vpars, vmod, u, mic, still, …})` in `assets.js` and `mk(…)` in `gl.js`. `surf` is GLSL that writes into `s` (`s.alb s.rough s.metal s.spec s.ao s.em s.n`). Things that move need `still: 1`, or their pattern swims. A copy with other settings is `dup(m, {name: {value}})`, **never `material.clone()`**. `frustumCulled = false` for what is bent in the vertex shader. Numbers may not begin with `gl_`, `uFr`, `uMk`, `uMc` are taken.
- After a chapter is built, surfaces that differ only in their own text are put into one program (`families()` in `gl.js`): 182 surfaces of Boston become 75. So **whatever belongs to a chapter from the start has to be in the scene before `families()` runs in `boot()`** (invisible is fine), and a surface's `surf` must not leave a variable behind that later code reads (such a surface is kept apart; in a dev page `LEAK` lists them).
- The graphics chip needs a program for every kind of surface, and learning one takes it 50 to 300 milliseconds. Before the menu comes up only what fills its picture is made; the rest while it is up (`heatUp`), and what is still missing when somebody presses play is made behind the first picture of the tape, which stands still while Nell speaks (`behind`). Things made during play stay invisible until `S.pipe.prewarm(cam, vmc)` has run: call it before they are needed.
- `Q.gi` in `main.js` says which kind of indirect light a chapter has (0 none, 1 around a house, 2 a town's, 3 a big building's). A new chapter needs its number there; without one everything is built in, which works and is slower. A dev page complains if the number is wrong.
- `fill: 1` on a material (people, tanks, whatever moves; it goes with `still`) lets it have more of the indirect light where the town's own light says it is very dark (`FILL` in `gl.js`, only with `Q.gi === 2`). Without it everybody in a street's shade was a black cut-out.
- Memory: geometry goes to the chip and its arrays are thrown away after the first picture (`weld.js`). `hold(g, true)` for what is still needed.

## Story and missions

Chapters are played backwards in time: beach, East Sandwich, The Night Before, The Bomb, The Port, Boston, Watertown High, Ashland, home. A mission inside a chapter is a `Turn`: an entry in `TURNS` with the moment the tape stops, a class made with `live(Stage)`, `told` for lines. Its last page (`card`) hands back to the tape. Missions have to move the story forward; that was asked for explicitly.

The Sagamore Bridge (`ms/movie.js`, the camcorder is `film.js`) was too hard on a phone and nobody understood the camera. What holds there now, and should stay: on a phone the camera runs until it is tapped off (`Film.soft`), whatever has come back stays while it runs, it leaves people alone, nobody walks off an edge by mistake (`brink` in `player.js`, only where a mission says so), and those over there shoot worse (`mild`). On every device the goal and its marker change when a piece is whole (`way_`), every marker can be walked to in a straight line, and Nell says each thing at the moment it is needed. `tools/bench/page/thumbs.js` plays the whole level with two thumbs, or with a mouse (`TH.desk`): run it after any change there. It takes the test player two and a half to four minutes, with none to three rewinds.

**Being seen is not the end** (`dark/sneak.js` who sees what, `dark/alarm.js` what comes of it). They shoot, lose you after some seconds out of sight, look for you where you were last, and go back to their rounds a little more careful. Three things keep it from becoming a shooting gallery: whoever looks for you stops three or four steps short of the place, each on his own side, and from there no suit and no grass hides you; lying down protects from rounds by distance (`men.js`), at arm's length not at all; and whoever lies on one spot under fire for fourteen seconds gets a grenade (`smoke_`). In The Long Grass the two who walk by come from where you are looking and stop right in front of the lens: that is the scene people remember, so it must never happen behind them.

The Hour Before ends with something only goggles can see: the strobes on the helmets of her own people and the lights she has put on the mines (`blooms()` in `ms/hour.js`, drawn on the picture, so leaves do not hide them). They come from light to light, each one goes dark as a man stops in front of it, and she counts them. She can call out to them from far away; it does not help.

On a phone only one text at a time is on the picture: a hint waits until whoever speaks is through (`hud.js`, `osd.js`).

Voices are ElevenLabs, acted from the scripts `tools/script_*.txt`. A recording is named after the first three words of its line (`tools/taken.py` says which are taken). New lines: script → `python3 tools/acted.py prompts` → generate → `tools/fetch.py` → `tools/acted.py cut` → `tools/listen.py … check` → `node tools/sounds.mjs`; then `node tools/ship/voices.mjs` has to say "in no pack: 0". The account's credits belong to the owner: a few lines are fine, tell him before it is a lot. Everything else (models, pictures, sounds, music) is made in code or from the free recordings named in the credits, not bought.

## How a chapter keeps moving

On January 1 a full audit measured that a third of every chapter was spent looking at nobody. What came of it, all in `goal.js` (which circles) and `rewind.js` (what happens in them):

- A hold always has two lots of attackers (`waves`). They come: whoever is out of sight runs round the corner, whoever is far off is moved, unseen, to the last corner before you (`come_`, `nearer_`); only one runs at a time, and whoever arrives needs a second before he shoots. On a long way with nobody on it two of them come towards you (`meet_`).
- It must not kill either: a hit counts half for the first twelve seconds in a new body and for the first forty of a chapter (`soft`), and nobody attacks for the first four. Measure it: under 25 seconds a life is too short.
- The way out ends with a last stand (`lz`), then the tape is wound on. On one side of each chapter the way home is played; `best` says which, `hand_` passes you over to somebody it will happen to.
- What a chapter can say about itself: `ev` (what gets up again, when, where), `posts` (a fixed place from which one sees something that happens only once: who, from when to when, how many come, `till` when one stays, what the board says), `star` (somebody the tape is about; whoever has just gone home becomes him, whatever side), `must` (somebody one has to have been), `crawl` (where the tape goes at walking pace), `hush` (nobody comes), `best`, `kin` (who is taken home), `thin` (a small place: fewer at a time), `until` (what it says while you wait), `soon` (the last seconds before something everybody waits for: the board counts them, and the tape does not hurry).
- `lv/hunter.js`: somebody who shot something big takes his rocket back (Mayflower's gunship, two carriers in East Sandwich). `lv/gale.js`: the wind of The Bomb takes you along unless there is brick between you and it.
- Not the same fight twice within thirty metres (`been`, counted from its beginning).
- The seconds on the board are seconds of the tape, never divided by its speed: they only go down.
- `calm.js` puts right, once, when a tape is read, what the recorded people do that nobody does: they run against a wall and shake there, and they stand inside one another. On Mayflower Beach alone that was 110 places. The beach has no net of ways (`W.nav`): whoever comes for you there keeps to one side of what is in his way (`side_` in `men.js`), and if he gets no nearer he is moved while nobody looks. Helicopters on the tape turned corners like flies; `sway` lets them take two or three seconds over it and lean, and `heel` gives a runner two steps to turn round.
- `nadeback.js`: a hand grenade comes back out of its own blast and lies there whole for a moment before it flies home. Whoever is near takes it back (E, on a phone by walking over it), and the tape holds its breath while it lies there. Your own comes home to your own hand. A small grenade in the ring says which blasts are worth waiting for.
- `fallup.js`: nobody falls to his death. Just above the ground the picture stops, and he falls back up to where he stood.
- Where a goal lies far below or above (`deep` in `goal.js`), the board names the way and not the place: the cradle, the helicopter, the fire escape (`rw.board` in `lv/boston/ride.js`; `next` in it is only for the test player). A place is only held by whoever stands in it (`od`, `oy`), not by whoever waits elsewhere for his ride.
- After a mission you go on as somebody of your own side who still has a fight before him (`turn.js`, `home_`), or, if its entry says `next: true` or it was a film, as somebody the chapter is about from there on (`star`).
- **Boston is cut like that** (`lv/boston/cast.js`): who one is, where he makes a stand and how many come for it, for both sides. `inn` on such a post is for a fight in rooms: attackers may be as near as five metres and come from inside. Two men of the tape have swapped the first part of their lives (`mend`), so that the one you begin with also has the roof, the floor below, the cradle and Beacon Street before him. If everybody up there is dead already, nobody is sent to an empty room (`pf` in `siege`).
- **The Port is a route past five giants** (`lv/port/cast.js`): ship, guard tower, crane, grain elevator (the mission), burning tank car. Each has a post from which one sees it from quite near, for both sides, with two lots of attackers and a board that counts down to it (`till`: one stays until it has happened). Whoever holds such a post is not hurt by the blast he is waiting for (`held` in `blasts()`), and is turned toward it when he wakes up (`look0`). `must` and `star` see to it that somebody is there who has all of it before him; while the next one is looked for, `rw.was_` is the side one was on.
- A new body begins with nothing of the last one's circle (`od`, `dist`, `op` in `goal.js`): it used to say HOLD and GO BACK, 99 M for a while. Nobody attacks before it is known what stands there (`siege`).
- No stand-offs: two who have been shooting at each other over a wall for seven to eleven seconds do not go on like that. He comes out (`du`, `out` in `come_`).
- The helicopter back across the Common has a gun in its door (`lv/boston/doorgun.js`): the inside and the gun are those of `ride.js` (`inDoor` puts the gun into the door for both flights: he kneels behind the sill, and his look leans with the machine; any higher and half the picture is ceiling), the tape's own helicopter and its passengers are hidden for as long. `rw.board` can set the pace of the tape (`rate`) and take all marks off the ground (`free`). `pot` in `lv/boston/ride.js` wakes two or three people below who shoot at whoever hangs in the air or comes down the fire escape.

## What moves keeps its shape

The smoothing over time (`taa` in `gl.js`) looks up the last picture by the movement of the camera. Whatever moves by itself was mixed with what stood behind it a moment ago, and dissolved. Three things keep it whole: what lay at quite another distance in the last picture is not mixed in; each body says how far each point of it has come since then (`uBonP` in `hero.js`, more than 1 in the fourth channel: believe less of the past); and what you drive is looked up in its own frame (`pipe.room`). Wires and cables are never drawn thinner than a pixel, only paler the thinner they are (`thin` in `pbr`, half their thickness in metres). New things that move a lot by themselves: write `fend: 'gl_FragColor.a=1.+k;'` with k between 0 and .86.

A mission inside a chapter starts while `S.sub` is set: whatever else may hold the tape (a film, a turn) has to let go of it by then. For three hours on January 1 every one of them stood still for good because Nell's deck film did not.

## What the game has to be

Decided by the owner, still true:

- The latest Modern Warfare for how it looks and feels, with climbing like Dying Light. Studio quality. Smooth.
- Hands, wrists and arms look right from the player's eye, always: a firm left hand on the front grip, the forearm straight behind it, elbows in, no wrist bent further than a real one. Every new thing a hand touches (a hatch, a lever, a wheel) goes through `limb.js` and `grasp.js` and gets looked at.
- Clear at every moment where to go. Scene to scene, with momentum. Nell helps.
- You change bodies only when you are nearly dead (constant swapping is a hidden setting).
- Low steps never need a jump. Nobody floats. Buildings that fly back together end with whole roofs.
- The two sides are called **Northern** and **Southern** wherever the game names them, on the wrist, in the texts and in what people say (he asked for it on December 29). People still come from Cape Cod, Massachusetts or Texas. `CAPE` and `TEXAS` (0 and 1) are only the names in the code.
- Buildings and vehicles break like in Battlefield; whole buildings come down.
- Gunfire hits hard; the PS5 controller rumbles and its triggers push back (`pad.js`).
- Phones are held sideways, the screen stays uncluttered, full screen where the browser allows it.
- Something happens within the first five seconds.
- No invisible borders anywhere: where a place ends, there is wire, concrete, a rail or deep water.
- In Explore everything can come down, and `T` gives it all back.
- Dying or leaving never costs more than a few seconds of what one has already done.
- The start page has one plain button, "Play". The forward battle of the beach stays as it is, but only under Settings, Advanced (`?play=forward`).
- The start page says it is a MEGAzine production.

## The phone, and what is left of the looks

**Texts and buttons on a phone** (844 x 390, `tools/bench/page/phones.js` on a real graphics chip: chapters with `PNB`/`PR`, missions with `PMS`/`PSS`; or `tools/bench/phone.mjs`). No name, hint or marker under a button, one text at a time, hints that fit what is happening. `PHL`, `PHG` and `MK_` in the same file run one phone at its own speed and jump to the later marks of a mission. The eight chapters are done, and so are the missions: The Dome, Follow It Home, The Long Grass, The Rounds, Lights Out, The Steeple, The Gate, The Hour Before, The Range, Home Movie, and the rides home Osprey Six, The Sunday, Anything on the Water and All OK; the last page, and the first minutes of both homes. Still to look at: the later parts of The Way Up, The Last Bus, Second Shift and of the homes.
- The rides home have no `load` in `SIDES`, so `D.ms()` does not start them, `D.rw()` does (`PMS()` knows that).
- A class that a mission puts on `body` and `#ui` (The Long Grass: `lg`) must not be the name of anything else in `index.html`: for a while every text in that mission ran off the picture because a legend had the same one.
- One word for the same thing everywhere: a film is skipped ("Tap to skip", "[E] Skip").
- The lesson from the bridge: whatever a thumb has to hold down while it also aims should be a tap that stays on.

**Looks.** What two inspections found and nobody has looked at since. Look first, some of it may be done; pictures from the real chip decide.
- Climbing by day (The Port: ledge, ladder, pipe): the right upper arm filled a quarter of the picture like a barrel. Shoulder further back, elbow in sight.
- Wires through the air are soft strips now (`wires()` in `lv/kit.js`), never `T.LineSegments`: a hard line one pixel wide falls apart into dashes. Still to look at: white trim at Ashland's bathhouse, tape 227.
- The Dome, on the lantern after the collapse: broken columns end in square golden sticks. Pine: grey-yellow, torn fibres, white paint only outside.
- Lights Out: the hand at the bulb has a glove and a sleeve like the rest of her (`lights.js`, `dark/reach.js`).
- The Dome, the end: the arm that writes the last name comes from the lower right (`dome.js`, `dark/book.js`).
- A white thread on every helmet from two metres, for instance beach (4.7, 105), tape 330.
- Arms where the body is not in the middle of the picture (`Hands.mid` not set): `ms/gate.js`, `home/fencing.js`. Then the rest of the arms: rifles, climbing hands, the soldiers'.
- Seen on January 1: windows round the courtyards (Explore) mirror a teal horizon; rubble up close is a mosaic; a far plume seen end-on is a mushroom; the hand in the opening film has no nails. The battle in East Sandwich needs 26 to 30 ms for the slowest twentieth of its pictures on an M6, the others about 17.

## Quiet moments are films

Decided by the owner on December 29, and begun on January 1. What has something to do in it is played: shoot, climb, sneak, drive, hold on. What is only looked at or listened to is a film of half a minute, a minute and a half at most, and can be wound on. The home at the end is the one quiet part that stays played.

- **There are two stories.** The Sunday (Mayflower Beach, the end of the tape, in `levels.js`) and The Rounds (Watertown High, the end of the tape, in `lv/school.js`). Both come by themselves when somebody goes home from there, and both are in the list of scenes (`SIDES`, with `way: { now: true }`). One thread each: The Rounds had been 92 seconds with five things going on, and the owner found it "a very weirdly edited narrative piece". It is 42 now. What is said must be what is seen in the next picture.
- Until the chapter behind it is ready, her film stops on PAUSE with the noise wandering through it and a TRACKING bar that fills (`cutscene.js`, `main.js`): no empty screen, no still picture.
- **And one before every chapter**, at Nell's deck (`tools/film/deck.mjs`, `deck.py`, eight files `d_<chapter>`): the tape goes in, its place comes up on her monitor, she says the first line of the chapter's `open` and then which way each side gets out, and draws that on the glass. `TAPES` in `deck.py` holds all of it: what stands on the label, which lines, and every mark with the place in the world it points at and the moment in her line when it is drawn; `deck.py <folder> look <chapter>` draws twelve moments on a sheet. In the game it lies between the button and the tape (`desk`, `film`, `BF` in `main.js`): it begins with the press, and everything that has to get ready does so behind it; `start()` in `rewind.js` sets the first picture and keeps quiet (`air`) until it is over, and leaves out what she has just said (`told`). Not for somebody who goes on from a mark, plays the same tape once more or only plays a scene of it, and not in a test page unless it says `&film`. Her lines are in `script_deck.txt`, and only in the films.
- **Made** in four steps, all in `tools/film/`: `<film>.mjs` says what is shot (a camera that moves from key to key, and what happens in front of it), `shoot.mjs <film> look` shows a few stills of it, `shoot` takes every picture (two seconds each without a graphics chip), `<film>.py <folder> look|sound|make` cuts, grades, puts it on tape (`vhs.py`), mixes the sound (`mix.py`, `piano.py`) and writes `public/a/f/<film>.{mp4,mp3,json}`. The json tells the game what the machine writes over the picture and who says what, when. `make` needs the free recordings (`FREE`) and the piano's samples (`PNO`); both are named in the credits.
- **Where they are shot** stays in the test build only: `?june` for the wedding (`lv/june.js`), `?shoot` for the school (`ms/rounds.js`).
- **Shown** by `class Movie` in `cutscene.js`: `load()` ahead of time, `begin(whose tape it is, what comes after)`, then `tick(dt)`. The sound keeps the time and the picture follows. While one runs `S.reel` is set and nothing else is drawn. No grain in the file: that would be three quarters of it. The game lays it over.
- **Faces:** rendering does nothing for them. Shots do: from behind, against the light, hands, far away, half in the dark. Nobody is ever shown asleep from near by. For the eight closest ones the owner has agreed to generated pictures (Seedance, 4 seconds, 480p, about 6,250 credits each; one portrait per person first, about 190). He sees the list and the price before anything is made. **Seven are made** (January 1): for The Sunday the two of them at the water, her laugh, the wave over the writing; for The Rounds Capt. Doane at the blackboard and Caleb at the stairs; for her deck Nell's hand with the tape and Nell's face by the light of the monitor. One is left, and kept for the end of the story. They are in `tools/film/clips`, `clips.py <folder>` unpacks them, `sunday.py` cuts them in. How: a still of our own frame, turned into a photograph by the picture model (433 credits with a picture to start from), that as `start_frame` of the clip, and a prompt that only says what moves. Her face is the one in `clips/close.mp4`: Nell, and it has to stay hers when she is seen at the deck. The film runs backwards, so a clip is made forwards and what has to be read stands at its beginning.
- **Ideas he liked:** The war was recorded over a wedding, and now and then a second of it comes through.

- **A film in the middle of a chapter** does not have to be a file. `cut.js` (`Cut`) makes one out of the chapter's own tape while it runs: a list of shots, each with the second of the tape it begins at, how long it lasts, a camera that moves between keys, who says what, and what happens in front of it. It is as sharp as the game, costs nothing to load, and can be changed in a minute. The Dome is made that way (`lv/boston/called.js`); `turn.js` runs it for every entry in `TURNS` with `film: true` (states `solo`, `cine`), and `way: { film: 'dome' }` in `SIDES` plays it by itself. Such an entry may give each side its own hour (`tau`, `to`: [North, South]). On January 1 the owner found the played mission on the dome "a bit too melodramatic, too much exposition play": it is still in `ms/dome.js`, only for building (`?side=dome&long` on a test page).

## The country beyond the sets

In Explore, every place outdoors stands in the real country, and one can leave it: on foot, by car, by hovercraft, in the helicopter. Cape Cod as far as the canal and beyond, Ashland, Watertown, Boston and its suburbs, and Galveston with its bay. Eight to thirteen kilometres out the tape runs out. On a computer it also lies behind the three chapters one sees from high up, the battle of Boston, the Port and the Sagamore Bridge, and behind the missions that play there (`BACK_` in `main.js`). There it is only to be looked at: the fences stay, `CO.free()` says no, and the chapter waits up to six seconds for it behind Nell's film. In the other chapters and on a phone it is not there (`?country` on a test page switches it on, `?nocountry` off).

**What is fetched.** `public/a/c/ne` and `public/a/c/gx`: squares of 4,096 m, each a few hundred kilobytes: heights, what grows, water, streets, houses, bridges, and the colour of the ground from above. `list.json` which ones there are, `names.json` what the map in the corner says, `tall.json` towers one sees from afar, `w_<place>` everything round about in one coarse piece, so that there is never nothing. Two frames, each a flat map of its own: `ne` around 42 N 70.65 W, `gx` around 29.35 N 94.85 W; `e` counts metres to the east, `s` metres to the SOUTH.

**Where a set lies in it** is one line in `PLACES` (`src/far/map.js`, every number explained above the table): `e`, `s`, `a` (turned how far), `up`, `sea`, `box` (inside it the set keeps its own ground to the half metre), `fade` (over how many metres the two meet), `links` (a street of the set and the real one it goes over into), `end` (where the tape runs out).

| | |
|---|---|
| `index.js` | `plan` (before anything is compiled), `open` (fetch), `tick`; what stands in the way (`around`), what one may land on (`over`) |
| `map.js` | the squares, the heights, the four maps the ground is painted from |
| `woods.js` `verge.js` | one card for every tree near by, for every five further off; what grows at one's feet |
| `homes.js` `roads.js` | houses where they stand, with roofs, windows and, by night, lights in them; streets with their lines, painted into a map of their own round him |
| `decks.js` | bridges: a deck on girders or stone bows, parapets, piers, and by hand the ones everybody knows (`MARKS`: the two bridges of the canal and its lift bridge, the Zakim, the Longfellow's four towers, Bunker Hill, the power station, the lighthouse on Bolivar) |
| `lamps.js` | street lamps by night |

**Making it again** (`tools/country/`, in this order; the raw maps are not in here, half a gigabyte): `ov.py` and `layers.py` fetch, `tiles.py` cuts the squares, `decks.py ne` and `decks.py gx` work out the bridges from the streets that cross something and write them into the squares (always after `tiles.py`), `wide.py` the coarse pieces, `tall.py`, `names1.py` to `names4.py`. `view.py ne <e> <s> <turn> <up> <half> out.png` draws a piece of it with the set's box in it, `edge.py` compares heights along the edge of a set (`body/ground.js` measures the set).

**Rules learnt the hard way**
- **Sixteen pictures.** A real graphics chip reads at most sixteen textures in one fragment shader; the software one of the test bench takes thirty-two and says nothing. The ground of a country with lamps had nineteen, and on a real machine it was simply not there. `lean: true` on a material leaves out what open ground can do without. `tools/bench/ask.mjs <dist> "&tape=port&side=walk" tools/bench/body/shaders.js out.json` counts them for every program of a place: nothing may be over 16.
- **`gl.pixelStorei` is off limits.** three.js remembers what it set last and does not look. Call `renderer.state.pixelStorei`, or the next sign somebody paints is upside down.
- **A set has to come out the same with and without it**, or the people on the tape walk through cars that were not there when it was made. Whatever is left out throws its dice all the same (`r.seed`, `r.skip` in `lv/boston.js`). `tools/bench/body/same.js` gives the sum of everything solid and of everything put about inside the set: run it with `&nocountry` and without, the numbers must be equal.
- The haze belongs to the chapter, which writes it whenever the hour or the dust changes; `tick` only makes the haze of every day thinner with the height. Dust from a fallen tower stays as thick on a roof as in the street.
- The set keeps its trees inside `box`; `rag` lets the country's trees in among them so that the wood has no straight edge, `bare` and `onway` keep them off streets and out of houses.
- Anything a set had put on its horizon to look like a world beyond (`beyond`, `horizon`, the bridges in `boston/skyline.js`) has to go when `FAR.p` is there, or it stands there twice.
- The rods of the eye (`RODS` in `gl.js`: no colours by moonlight) belong to Watertown High by night. They had come along with the headlights to every place that has lamps, and the autumn in Ashland was grey.

**Pictures:** put `const CV = [[x, y, z, tx, ty, tz, fov], …];` in front of `tools/bench/body/country.js` (y over the ground), run it with `&side=walk`, then `python3 tools/bench/sheet.py out.json sheet.jpg 2 900`.

**From one place to the next** (`ms/hop.js`, `cross` and `arrive` in `ms/stroll.js`): whoever is nearer to another place on the same map than to the one he comes from gets two seconds of noise, the name and the date of the other tape, and its page; `HOP.go` writes down where he is, in the numbers of that place, in what, and how fast, and `gar.bring` puts him there in the same kind of machine. A browser wants one key before it gives a page sound and the mouse, so there is one ("Any key: fly on"). To try it: `&tape=beach&side=walk`, put the helicopter at (-8350, -2260).

Wanted next: the country behind Mayflower Beach and East Sandwich, where a helicopter and a hovercraft leave by the water.

## How it sounds

**The desk** (`first_()` in `src/audio.js`). Five ways lead to the last stage, and what is on which decides what you understand:

| way | what | on its way |
|---|---|---|
| `dry` | the war: everything with a place in the world | `gd` (steps back for your own shot), `space` and `gap` (step back for whoever speaks), the compressor, `MIX.war` (in peace `MIX.calm`) |
| `own` | your hands, feet and gear | the compressor |
| `say` | whoever speaks to you (`vo_` without a place) | its own evener and filters, past the compressor; louder in a storm of fire (`hot_`) |
| `hot` | your own gun, and what goes off beside you | past the compressor, a little rounder (2.3 kHz down, 125 Hz up) |
| `film` | the sound of a film | straight to the last stage |

The last stage (`half` by `MIX.out`, then `lean`) bends over from .58 and never goes above .88. Nothing else limits.

**What to aim at** (whole minutes of play, the volume knob at the top): a fight -13 to -16 LUFS, quieter stretches -17 to -20, films and menu about -17, no peak over -1 dB; whoever speaks stands 6 dB or more above the war for most of the line. Before this was measured, a fight had -9 and peaks of +1.

**Measuring** needs a real machine: on a trial page (`tools/ship/preview.sh`) load `next/try-<sha>/audit.js` and `ear.js`, then `await LOAD_(); window.S = PEEK.S; window.AU = PEEK.AU; await GO_(0); await EAR_(); PILOT_(1)`, wait forty seconds, `EARS_('name')` gives one line of numbers and `EARW_()` the lines that were hardest to understand. `?quiet` does not matter, it listens before the volume knob. A page that nobody has ever clicked stays silent: one real click in the tab is enough for all pages after it.

**Rooms** (`where()`, `hall()`): the feelers of `src/space.js` say whether there is a roof, how big it is and how much of it is steel; then everything is heard in one of five real rooms (`tools/rooms.py`) or, under an open sky, in the made-up one. They are brought to the same energy, so a send of .34 means the same everywhere.

**Where sounds come from.** Guns `tools/guns.py` (the tank's too; it wants `FREE=<folder of recordings>`), everything else `tools/reels.py`, `tools/motors.py`, `tools/house.py`. `house.py` keeps every sound at the loudness the game was tuned to (`LEVEL`); change a recording and the balance stays. Loops: the game leaves out the first and last .06 s. What is used has to be in `tools/reels.json`, and the count in the README has to follow. `node tools/sounds.mjs` says `NO SUCH SOUND` for a name nobody has recorded: such a call is silent, and for a week the last four shots of The Battle of Boston were.

## Vehicles you drive, and the tank scenes

Built on December 31. Everything is in `src/drive/`; nothing was bought except the voices.

| | |
|---|---|
| `mover.js` | what they all have: ground under a row of feet (`lie`), weight on springs (`step`), what stands in the way (`meet`: presses cars, breaks small things, goes through walls if it weighs enough), the way back on the tape (`note`, `back`, `whole`) |
| `tank.js` | the tank. `tick(dt, {gas, turn, at})`, or `{rail: {x, z, yaw, v, w}}` for one that has to be exactly there. `fire(by, o)`, `rake(by)`; shells live in `shells` and need `tick(dt)` of the same file once a frame, or they never leave the barrel. `o.burst` is what happens where one ends |
| `armour.js` `forge.js` `rig.js` `crew.js` | how it looks, the track, who stands in the hatch or sits at the wheel |
| `carrier.js` `car.js` `bird.js` | the gun carrier, every parked car (`KIND`: weight, engine, tyres), the helicopter and the hovercraft |
| `howitzer.js` | the four guns on the Common, in Explore and in the battle: they come round to where you look and throw a shell over the houses. `blow()` is only what comes out in front |
| `seat.js` `cab.js` `pilot.js` | you in it: eyes, hands, sight, what is on the picture. Numbers for each machine are in its `D` |
| `behind.js` `stand.js` | the camera behind it: it keeps the machine in the lower third and the way ahead clear, slides along walls instead of jumping, and never ends up inside one; `stand.js` finds a place for your feet when you get out. Under a ceiling it stays under it (`cap`); Boston's walls between it and the machine dissolve (`CUT_` in `torn.js`) |
| `note.js` | the engine one hears: two or three loops of a real one at different speeds, faded and bent by how fast it turns and how hard it pulls. The loops come from `tools/motors.py` |
| `lights.js` `../rotor.js` | head, tail and brake lamps, the beams in the air; blades that are blades when slow and a disc when fast |
| `prints.js` | tracks and tyre marks (sand, wet sand, rubber on the road, grass), spray in water, lumps from wet sand |
| `garage.js` | who gets in and out, and all of them on the clock. `lots.js` says what stands where in Explore, and where somebody has left a tank in a chapter (`LEFT`) |
| `wreck.js` | what is left of them, and how they come back |
| `war.js` `foe.js` | the machines in the forward battle of the beach (`S.battle.war`), what the other side does about it, and an enemy tank with somebody in it (`Driver` can be used for any tank) |
| `fleet.js` | the parked cars in a chapter that runs backwards (`S.rw.cars`): a `Garage` with a door that opens in the middle of the battle. `ride` takes the place of his own second, `struck` shares a hit between him and the car, `mow` runs people over, `pack`/`unpack` go with every mark, `drop` gets him out of it before anything else begins (a body change, a mission, the way home), `home` puts every car back where it was parked before a mission. A car that has been driven or knocked aside has `hull.taken`, and the tape leaves it alone from then on (`lot.js`). Tanks and howitzers belong to it too (`stand`, `board`): a rocket comes for a tank every seven to thirteen seconds (`answer`), they are put away for a mission (`away`) and come back where they were (`big`, `unbig`) |
| `rail.js` | a way by the metre |

While you sit in one, `S.aboard` is the seat. In a mission the mission runs it (`cine`), in the forward battle `main.js` does (`war.ride` in place of `player.tick`).

**Everything breaks** in Explore and in the tank scenes. `FR.wide(true)` (`frail.js`, `MORE`) lets the things give that people take cover behind on the tapes: lamps, benches, boulders, the trees of Boston. `LO.rest_()` (`loose.js`) finds whatever is solid and belongs to nobody and makes it breakable. Left whole on purpose: the hull of the ship, the quay wall, the railings of the Sagamore, the cellar walls of the school.

**The scenes.**
- *Second Shift* (`ms/shift.js`, `SIDES.shift`, Boston at tau 78). Josie Furtado's tank and Sergeant Landry's on Tremont Street. Its 88 seconds are played once behind a black picture and written down; what one plays is the way back through them. Where she is on the street is what time it is (`uAt`); the shells fly home while the trigger is held. If `POST`, `SA`, `SB` or the street change, look whether all ten shells still land (`shells that never landed` in the console).
- *Right of Way* (`ms/right.js`, `SIDES.right`, The Bomb at tau 150). The day before the bomb, forwards. She pushes cars off the road, stands in the way of rockets meant for Landry, and shoots next to her own people so that they give up. Nobody may be hurt. Landry's card, with the road and the hour on it, is the one that was copied from the blackboard in Watertown High.

There is no winding back a few seconds with T in these two (`slips` is false): in the first the tape is the game itself, the second goes back to its last mark.

**Tested** in the cloud machine's browser only: every chapter with the test players, both scenes from the turn to the way back, a failure and a second try, closing the page in the middle, the forward battle from the first phase to the last with somebody in the machines. **Not tested:** a real graphics chip (how fast it is, above all Boston with everything breakable), a real controller, a real phone,. The buttons for a phone are there (`body.fly`, `body.gun_`, `body.car` in `index.html`) and have only been looked at in a small window.

Since then: every vehicle is seen from behind by itself when one gets in (V changes it), E gets out again wherever there is room, the keys are on the picture, helicopter and hovercraft leave the beach freely, and a tank's blast takes trees down with it.

Not done: a hand on the helicopter's stick; anybody riding along; an enemy tank anywhere but on the beach.

## Open

- Explore: buildings do not hurt each other. When One Beacon falls, the houses beside it stay as they are. The town front of the Port behind its fence and the tops of two towers in The Bomb cannot be reached, and stay up.
- Looks: faces in the last picture of the bus mission are very dark, the bus driver wears gloves from outside and bare hands from his own eye, a hard edge of asphalt in Winter Street near (48, 140), big grass blades on the Common close up.
- After the arches of the bridge or the island of the ship have gone under, the first three seconds of holding `T` show nothing moving yet.
- The Bomb and The Port: about ten pictures a second for the first second or so on a slower machine.
- Later: an iOS version with real rumble; playing together (the main character is built whole for that).
