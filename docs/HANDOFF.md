# Working on Betamax3000

For whoever goes on with this, with no memory of how it was made. The README tells what the game is; this tells how to change it without breaking it. State: Tuesday, December 29, 2026, in the evening.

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
| drawing | `gl.js` (materials, light, passes), `quick.js` (draws most things without three.js), `assets.js`, `weld.js`, `lamps.js`, `fx.js` |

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
- **Cars and the big ones** (`cars.js`): `park(scene, list)` many cars drawn as one until hit; `Hull` one car that takes damage; `stand(scene, id, x, z, heading, {hp, name, up})` a carrier or a helicopter to shoot at (`up`: how high above the land it stands, on a deck); `BIG` says how each of those tears apart; `hulk(v)` the wreck; `jolt` shakes everything near. **Only a real charge, rocket or shell reaches them** (it calls `W.jolt`): an `FX.explosion` set off by hand in a test does not.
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
- Memory: geometry goes to the chip and its arrays are thrown away after the first picture (`weld.js`). `hold(g, true)` for what is still needed.

## Story and missions

Chapters are played backwards in time: beach, East Sandwich, The Night Before, The Bomb, The Port, Boston, Watertown High, Ashland, home. A mission inside a chapter is a `Turn`: an entry in `TURNS` with the moment the tape stops, a class made with `live(Stage)`, `told` for lines. Its last page (`card`) hands back to the tape. Missions have to move the story forward; that was asked for explicitly.

The Sagamore Bridge (`ms/movie.js`, the camcorder is `film.js`) was too hard on a phone and nobody understood the camera. What holds there now, and should stay: on a phone the camera runs until it is tapped off (`Film.soft`), whatever has come back stays while it runs, it leaves people alone, nobody walks off an edge by mistake (`brink` in `player.js`, only where a mission says so), and those over there shoot worse (`mild`). On every device the goal and its marker change when a piece is whole (`way_`), every marker can be walked to in a straight line, and Nell says each thing at the moment it is needed. `tools/bench/page/thumbs.js` plays the whole level with two thumbs, or with a mouse (`TH.desk`): run it after any change there. It takes the test player two and a half to four minutes, with none to three rewinds.

On a phone only one text at a time is on the picture: a hint waits until whoever speaks is through (`hud.js`, `osd.js`).

Voices are ElevenLabs, acted from the scripts `tools/script_*.txt`. A recording is named after the first three words of its line (`tools/taken.py` says which are taken). New lines: script → `python3 tools/acted.py prompts` → generate → `tools/fetch.py` → `tools/acted.py cut` → `tools/listen.py … check` → `node tools/sounds.mjs`; then `node tools/ship/voices.mjs` has to say "in no pack: 0". The account's credits belong to the owner: a few lines are fine, tell him before it is a lot. Everything else (models, pictures, sounds, music) is made in code or from the free recordings named in the credits, not bought.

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

Two pieces of work were stopped in the middle on December 29. The chat that built the game goes on with them when the owner says so there, probably on Thursday, December 31. **At 18:00 on that day another session starts on vehicles and tanks in this repository.** So: small commits, `git fetch` before every push (`publish.sh` refuses if `main` has something new: `git rebase origin/main`, build and check again), and nothing here touches vehicles.

**1. Texts and buttons on a phone** (844 x 390, `tools/bench/page/phones.js` on a real graphics chip: chapters with `PNB`/`PR`, missions with `PMS`/`PSS`; or `tools/bench/phone.mjs`). No name, hint or marker under a button, one text at a time, hints that fit what is happening. The eight chapters are done. Of the missions these are done, for their first half minute: The Dome, Follow It Home, The Long Grass, The Rounds, The Way Up, Lights Out, The Steeple, The Gate, The Hour Before, The Last Bus, The Range; Home Movie all the way through. Still to do:
- the rides home: Osprey Six, The Sunday, Anything on the Water, All OK. They have no `load` in `SIDES`, so `D.ms()` does not start them, `D.rw()` does (`PMS()` in `phones.js` knows that). All OK writes its first hint over a picture that is still black: only once one sees something.
- The Dome after the collapse (tape 321): the register's name against the button that opens it. A rule for it is in `dome.js`, nobody has seen it work.
- later parts of the missions, the last page (end card), both homes.
- Follow It Home begins with three texts at once. Wanted: `this.osd.hush(4.4)` before the `teach` in `begin()`, so that the voice in the ear comes first, and on a phone the shorter text: "You could take him now. *But so far you are the only one back on your feet.* Wait, and the others get up too."
- The lesson from the bridge: whatever a thumb has to hold down while it also aims should be a tap that stays on.

**2. Seen by the owner while playing** (December 29, all "for later"). These come before the looks.
- The helicopter out of Mayflower Beach looks weird from inside, "like there is no front of it". Probably `cabin()` in `ride.js`, not checked yet: it needs a cockpit, seats, two pilots, a windscreen. The Sagamore Bridge flies home in the same cabin, so look at both.
- The beach right after that ride (The Sunday, `lv/june.js`, "just married" in the sand): "an odd cutoff in the perimeter" where the waves run in and out. If the scene becomes a film (next point), it only has to be right in the shots that are shown.
- **Quiet scenes become films.** The owner, about The Rounds: "Almost all feels more like it should be a fully rendered cutscene instead. Same for a lot of the intermissions I've seen, like the 'just married' in the sand. That way the faces and such are less strange looking." **Decided December 29, 19:09:** quiet moments become films, "we'll work on creative direction and editing", so that later work goes into action and gameplay. How:
  - What has something to do in it is played: shoot, climb, sneak, drive, hold on. What is only looked at or listened to is a film, 20 to 40 seconds, and can be skipped. The home at the end is the one exception and stays played: "the final home piece is beautiful and I want that not as cutscene. We will work on that too later, but that's the one quiet that is necessary to be played."
  - **Not yet.** The owner, December 29, 19:03: "If we do this, let's also not fully do these until punchlist is greenlit." Until he has given the green light: a storyboard of The Sunday at most, a few still frames, no film. Everything that is played comes first.
  - Then The Sunday first, as a test. Then The Rounds, a minute or so, with the scenes listed below as shots and no walking in between. Then the talk at the beginning and the end of missions.
  - Rendered once and played as a video. The way there exists: `tools/intro/` made the opening like that (24 seconds, 1408 x 640, 4 MB: the game filmed by `clips.mjs`, a room in Blender, turned into tape by `film.py`, shown by `open.js`). The next chapter can load behind it. Picture muted and inline because of the iPhone, sound through the game.
  - Rendering alone does nothing for the faces: the same heads, only sharper. Shots do: from behind, against the light, hands, far away through a long lens, half in the dark. No phone has to draw these people, so they may have as much hair, skin and eye as it takes. And all of it is on Nell's tape: grain, soft edges, her hand on the camera.
  - The owner on top of that: "This could help with the overall story telling, and we could play with the VCR aspect to the cutscenes." Ideas suggested to him:
    - Nell sits at the deck. She stops the picture, winds back, shows who somebody is and where it goes next. So the film before a chapter also says what to do in it (he keeps asking for more guidance).
    - The war was recorded over a wedding. Now and then a second of the wedding comes through between two scenes, from the first chapter on, until The Sunday shows what it was.
    - Skipping is winding forward: the picture races by with lines across it, one still sees what happens, and one can let go and look on.
  - Generated video (ElevenLabs): the owner has said yes to it for some of the close-ups. Everything else is filmed in the game or in Blender and cut together here. Four seconds at a time, the lowest resolution is enough for a picture off an old tape; a frame from the game as the first picture, and one reference picture per person, so that they look the same from shot to shot. The list of shots with its price goes to him before anything is generated.
  - The Sunday, about 30 seconds, as suggested to him (all of it backwards):
    1. The picture of the war tears. Nell: "Wait. That is not the war." (recorded)
    2. Sunrise, empty chairs, a fire that has burnt down, gulls flying backwards.
    3. Far off, through a long lens: two people in what they were married in, barefoot, hand in hand, walking backwards along the water.
    4. Close-up (generated): she looks round at him and laughs.
    5. A wave runs out and leaves JUST MARRIED in the sand.
    6. The same place and the same minute in October, the same frame: the war is back.
- **Stealth has to be fun** (the biggest of the three). The ghillie mission is cool when you can "snipe with silencers, taking out people along the way, or come up behind them and take them down. Build that in." Also: more handholding about where to go from moment to moment. And in general: "a lot of the stealth missions are strictly stealth, and if you're seen it's over. That's not necessarily very fun."
  - What is there: The Long Grass, Lights Out and The Hour Before all call `fail` as soon as somebody has seen you (`Sneak.found` in `dark/sneak.js`; the tape slips back a few seconds). In The Long Grass Dell has a knife and no gun.
  - The Long Grass: a silenced rifle in his hands from the start, men along the way who can be shot from far off or taken from behind, bodies the others can find.
  - All three: being seen is the start of something, not the end. First one man wonders, then he comes to look (and can still be stopped), then there is a fight one can win or get away from and hide again. The tape only slips back when one is dead. Staying unseen is worth something (score, a line of Nell's), but nobody has to.
  - The Hour Before is about nobody having fired a shot yet, and stays that way (decided December 29): no shooting there. Takedowns without killing, running and hiding again once seen; the first shot still ends it.
  - The Long Grass stays a mission that runs forwards, and says so when it begins (decided December 29).
  - Guidance like on the Sagamore Bridge: goal and marker change with every step, reachable in a straight line, a voice says each thing when it is needed: crawl now, wait, this man first, now go.
- **The rewind as a tool, in every mission that runs forwards** (decided December 29: "a great mechanic throughout those pieces that are forward moving"). Hold a key and the last seconds run back: the man you shot gets up, the round flies home into the rifle, nobody has seen you yet. Let go, and it goes on from there.
  - Where: The Long Grass, The Steeple, Lights Out, The Hour Before, The Gate, The Last Bus. Not in what runs backwards already, not on the Sagamore Bridge (the camcorder does it there), not in The Rounds (nothing can go wrong) or The Range (T sets everything up again). The forward battle at the beach stays as it is.
  - What it takes back: a miss, or the shot that gave you away (The Steeple); the wrong man first, a body somebody found (The Long Grass); being seen, a fall off the pipe (Lights Out); a mine, a man you woke, and the first shot, which otherwise ends it (The Hour Before); still being below when the gate opens (The Gate); somebody you drove past, a wrong road (The Last Bus).
  - A limit: a short length of tape that one can see, a little of it back with every step done. When one goes down it is the same key; with no tape left it slips back by itself, as today (`ms/slip.js`).
  - One key everywhere, T, like in Explore mode, and a button on a phone. T is free in these missions except The Hour Before, where it shows the plan: that needs another key. Nell says once, at the start, that this part runs forwards and what the key does.
  - What is there: `src/again.js` (from the camcorder: men on their feet, men who have fallen, grenades, each written down and played back), `ms/slip.js` (`trace`, `mem`: where he and everybody else has been), `RU.mend` and `RU.D.back` (what is broken). To write: his own way back, his own rounds, what the guards know (`Sneak`), lamps, doors, mines, the bus.
- **The Rounds in Watertown High: cut most of it.** The owner: "a little bit sappy and weird", "the animations are bizarre", "downright bizarre when we're playing piano in it"; the sleepers "look like mannequins laying there; having to interact with mannequins is awkward". "Prune and edit that significantly. It's OK to have some of it."
  - Goes: covering feet and the socks, the piano and the duet, taking Caleb to bed, lying down oneself, the soup and the gas. No close-up of hands on another person.
  - Stays, as a film rather than played (see above), all of it with people who are awake and on their feet: the board with Major Alden and Weeks, shorter; the front door and the watch (The Dome needs it: "You have my watch"); Mayo at the generator that coughs every night, "nobody even gets up for it any more"; the walk through the dark school, past the open doors of the gymnasium.
  - New end: Caleb stands awake at the top of the boiler room stairs instead of at the piano. They talk about the tower ("Weeks has put me down for the tower" to "That is a long way back"), then the draft, and the tape stops on "Nobody fits down a coal chute". An hour later that is the way in. All of these lines are recorded already.
  - Afterwards change the blurb in `SIDES`, the help in `now.js` ("At the piano"), the end card (cold feet, woken up), the scene marks (`SCENES`, `from`), and the calls in `story.js`. The `pn_` sounds stay: the start screen plays them.
- **Sleepers anywhere** (the same gymnasium during the raid, the camps in The Hour Before): one never has to touch one. They breathe, lie on their sides, blanket up to the ears, now and then one turns over; faces in the dark or turned away.
- **Order:** the front of the helicopter first, then this tool together with the stealth missions, then the phone check of all missions (these six change, so they are looked at once, afterwards), then the looks. The films (The Sunday with its waves, The Rounds) only after the owner's green light.

**3. Looks.** What two inspections found and nobody has looked at since. Look first, some of it may be done; pictures from the real chip decide.
- Climbing by day (The Port: ledge, ladder, pipe): the right upper arm filled a quarter of the picture like a barrel. Shoulder further back, elbow in sight.
- Comrades inside your rifle: East Sandwich, tape 61 from (58, -10); Watertown High, tape 191. Your own people keep 1.2 m off the line of sight, or the rifle goes down.
- The green glow at the way out has visible steps on the ground: Ashland, tape 19, (102, -30) along the road.
- Thin lines that turn into dashes: power lines at the beach from (10, -60) towards (104, -72), white trim at Ashland's bathhouse, tape 227. Never thinner than a pixel, less cover instead.
- The Dome, on the lantern after the collapse: broken columns end in square golden sticks. Pine: grey-yellow, torn fibres, white paint only outside.
- Ashland, tape 161 from (-71, 14) and 125 from (-64, -36): the dry walls were the brightest thing in the wood.
- The Rounds: the torch lights itself up (`dark/flash.js`, `lv/school/torch.js`). The pianist's hands, the mug and the socks need no work, they go (see 2).
- Lights Out: the hand at the bulb has a glove and a sleeve like the rest of her (`lights.js`, `dark/reach.js`).
- The Dome, the end: the arm that writes the last name comes from the lower right (`dome.js`, `dark/book.js`).
- Ashland before sunrise: leaves in noon colours in the dark (`lv/ash.js` `dawn()`). Little light, little colour.
- A white thread on every helmet from two metres, for instance beach (4.7, 105), tape 330.
- The start page: the picture in the television is a flat rectangle in a round tube; the settings look like a web form.
- Arms where the body is not in the middle of the picture (`Hands.mid` not set): `ms/rounds.js`, `ms/gate.js`, `home/fencing.js`. Then the rest of the arms: rifles, climbing hands, the soldiers'.

## Next: vehicles you can drive, and tank scenes

The chat that built the game may be at work on the section above at the same time. `git fetch` before you start and before every push; `publish.sh` refuses if `main` has something new, then `git rebase origin/main`, build and check again. What stands in the section above is not yours.

Asked for on December 28: vehicles to drive, "especially things like the tanks", with "some explicit tank set pieces in the game".

What there is to build on:

- **There is no tank yet.** Models (`A.models`, width × height × length in metres): `btr90` 3.1 × 2.9 × 7.6 (eight wheels, turret, automatic gun; parts `main`, `wheels`, `turret`), `uh60` (`main`, `rotor`), `lcac` (`main`, `ramp`, `propL`, `propR`), `pickup` 2.1 × 1.7 × 5.6, and `car_compact`, `car_coupe`, `car_hatch`, `car_van`, `car_jeep`, `car_truck`, `car_sedan`, `car_suv`, `car_wagon` (each `main` and `glass`, 1.6 to 2.1 wide, 3.3 to 5.2 long); the school bus (`lv/schoolbus.js`), the lobster boat and the howitzer (`lv/boston/howitzer.js`) are built in code with `Kit` (`lv/portkit.js`) and `Mason` (`lv/boston/stone.js`). A tank should be built the same way: a design of our own, with a hull, a turret and a barrel that move by themselves, road wheels and a track whose links run (`wheels.js` does that for the carrier's tyres: `loose(v)`, `roll(v)`).
- **How something heavy drives:** `ms/coach.js`, class `Coach`: gas, brake, how far the wheels go over at which speed, four points on the ground (`ground_`), springs, gears and their noise (`Motor`), what it touches (`bump`, circles along its length), help from the road (`Way` in `way.js`). It is good for anything on wheels. A tank turns on the spot, climbs what is lower than about a metre, and does not mind cars and fences.
- **Hands on a wheel:** `Driver` in the same file. **People who ride along:** `Rider`, and `ride.js` for hovercraft and helicopter.
- **Manning a gun:** `mount.js` (range of movement, heat, both hands on it). **Looking through glass:** `scope.js`, `S.scope`.
- **Being hit:** `Vehicle` in `vehicles.js` (`damage`, `armour`: rifles and hand grenades bounce off, `wounds`: smoke, then fire, `destroy`), the wreck from `cars.js` (`BIG` needs an entry for the tank).
- **Breaking what is in the way:** cars `CARS.jolt` and `Hull.damage`; walls and houses a small `W.blast(p, .9, {w: …})` where the nose touches them; poles, signs and trees go over by themselves with that. The fence must hold, everywhere: `S.pale` and the cordon of Boston stop a vehicle as they stop a man (their boxes are ordinary ones, so what drives has to ask for them along its whole length).
- **Where the ground can go:** a length of the Sagamore's road drops with everything on it, so `floorAt` under a wheel can suddenly be the canal 34 m below; on the ship the rails break and the deck ends. `deck()` in `ms/stroll.js` brings a man back to where he stood; a vehicle needs the same.
- **Buttons:** `E` is use/get in (`inp.hit('use')`), on phones the round button that names what it does; prompts through `S.hud`. The stick is gas and turning on a phone, a second thumb turns the turret.

Sensible order: 1. the tank, seen from outside and from its hatch; 2. driving it in Explore on the beach and in Boston, out and in with `E`, turret with the mouse, a main gun with weight (a long reload, a kick through the whole hull, `FX.trauma`), a machine gun beside it, a sight; crushing cars, going through walls; hold `T` and all of it comes back, the tank too; 3. the carrier, the pickup and a car the same way; 4. the first scene in the story: Tremont Street in Boston, played from inside, that says something about somebody; it needs its own mission file, an entry in `SIDES` and `TURNS`, a few lines of voice, circles that say what they want, and a way it can be lost and tried again; 5. phone and controller for all of it. Put 2 live as soon as it is good, and ask him how it feels before going on.

How Explore works, for 2: `ms/stroll.js`, class `Stroll extends live(Stage)`. `FROM` says where one sets out in each chapter. Nothing can happen to you (`p.hp = 100`), every weapon is there (`arms`), what you break and its smoke and noise are written down (`note_`, `put_`) and run back while `T` is held (`r_`). Mission objects tick through `this.b.v` (vehicles) and `this.jobs`. The settings switch is `S.set.walk`; test with `side=walk` instead, so that nobody's settings change.

## Open

- Explore: buildings do not hurt each other. When One Beacon falls, the houses beside it stay as they are. The town front of the Port behind its fence and the tops of two towers in The Bomb cannot be reached, and stay up.
- Looks: faces in the last picture of the bus mission are very dark, the bus driver wears gloves from outside and bare hands from his own eye, a hard edge of asphalt in Winter Street near (48, 140), big grass blades on the Common close up.
- After the arches of the bridge or the island of the ship have gone under, the first three seconds of holding `T` show nothing moving yet.
- The Bomb and The Port: about ten pictures a second for the first second or so on a slower machine.
- Later: an iOS version with real rumble; playing together (the main character is built whole for that).
