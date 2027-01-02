# Test bench

Everything here is for looking at the game from the outside: nothing in it is part of the game. Build first (`tools/ship/check.sh`), and test a copy of `dist/`, so that the next build does not pull it away from under a running test: `cp -r dist /tmp/betamax/a`. Logs and pictures go to `/tmp/betamax` (or `$BT`).

## Without a graphics chip

They draw in software, so they are slow, and only one may run at a time: `nohup tools/bench/lane.sh NAME GB command… &` waits for its turn and writes `/tmp/betamax/NAME.log` (`FIRST=1` in front of it: before everybody else who is waiting).

| | |
|---|---|
| `ask.mjs <dist> "&tape=boston&as=0" "JS"` (or a file) | asks a loaded page one thing. `body/*.js` are such questions: `site.js` brings any building of a chapter down and up again (`window.SITE_`, `HITS_`; does anything stay hanging in the air, is it whole again), `steps.js` how long the longest step of working out a design takes, `wings.js` the wings of Watertown High (`window.WING_`, `CH_`), `floats.js` blows up a whole place (`window.AREA_`, `GRID_`) and lists what is left standing or hanging in the air (`ALL_=1`: small things too; `NOT_`: a pattern to leave out), `loose.js` what Explore makes breakable, `slip.js` goes down once at every mark of a mission and says where one gets up (`&how=seen`: found out instead of shot; `&marks=0,1,2`), `solid.js` what is solid and cannot be broken, `house.js` a house of Boston, `marks.js` the landmarks, `fence.js` tries to get through the fence, `edges.js` goes along the border of a chapter and lists where nothing one can see stops you, `families.js` and `light_kind.js` look at the programs. `shaders.js` counts how many pictures each of them reads (a real chip stops at sixteen, the one here does not) and says which do not link: run it for every place after touching `gl.js`. `country.js` takes pictures of the country from anywhere (`const CV = [[x,y,z,tx,ty,tz]…];` in front of it, then `sheet.py out.json sheet.jpg 2 900`), `ground.js` the heights of a set for `tools/country/edge.py`. With `WHO=1` every mesh remembers which line made it (`o._by`) |
| `chapter.mjs <dist> "&tape=port&as=0&mark&hop=0&skill=.8" play 1500` | somebody plays the chapter. It says how it went, how many marks there were and how far apart, how often he fell and how much of it was played again, and how many errors there were |
| `chapter.mjs <dist> "&tape=port&as=0" plans` | how everybody's way out is laid out |
| `twice.mjs <dist> "&tape=…" first.js second.js` | somebody plays, closes the page and opens it again: what the start page says, what was written down. `REAL=1`: the second visit through the real start page, with pictures |
| `holes.mjs <dist>` | the same for the beach with the bridge mission in the middle of it, in four visits |
| `menus.mjs <dist>` | the start page for somebody who stopped somewhere, on a phone and on a computer |
| `phone.mjs <dist> "&tape=beach&as=0" "#go"` | a phone with real taps and real turning |
| `phone_walk.mjs <dist> "&tape=boston&side=walk" "#go"` | the same in Explore mode |
| `phone_start.mjs <dist> "&tape=beach&as=0"` | the real way in, from the menu to standing on one's feet |
| `memory.mjs <dist> boston phone astc` | how much memory a chapter takes on a phone, by kind. `DO=file.js` does something to the place in between (a collapse), `snap` writes a heap snapshot for `heap_owners.mjs` and `heap_strings.mjs` |
| `picture.mjs <dist> "&tape=ash" shots.json out.jpg` | stills. Boston is too large for it |
| `offline.sh houses.mjs "[0,40,40,80]"` | the game's own modules without a browser |

## In a browser with a graphics chip

`tools/ship/preview.sh` uploads `page/*.js` along with the preview, to `next/try-<sha>/`. On a test page (`next-<sha>.html?dev&step&quiet&tape=boston&as=0`):

```js
window.TD = 'next/try-<sha>/'; (0, eval)(await (await fetch(TD + 'boot.js')).text())
await BOOT(['look.js', 'bk.js']); await LOOK()          // a camera of one's own: AT(second of the tape); LK(x,y,z, tx,ty,tz, fov)
```

On the running game (`?peek&quiet&…`) load what is needed the same way: `(0, eval)(await (await fetch(TD + 'ex.js')).text())`.

| | |
|---|---|
| `look.js` `cam.js` `top.js` | a camera anywhere; several views in one picture (`SHEETS`); the place from above with a grid |
| `cmp.js` | the same views on two builds, one after the other in one tab, and what is different: `SAVE_`, `DIFF_`, `SHOWC`, `CLEAN_`. `WHO` says whose surface is at a spot of the picture |
| `sc.js` | Watertown High in Explore, after `ex.js`: `INN()` goes in, `BM_([[x,y,z]…])` charges, `SEE([[x,y,z,dx,dz,pitch,name]…])` those views on one sheet, `HOLD_(s,[moments])` holds T. All of it works in every chapter |
| `veh.js` | every vehicle of a place from outside: `LOT_()` what there is, `RIDE_(kind, [[keys], seconds …], [moments])` rides it and takes pictures |
| `edge.js` | the end of a place from the eye of whoever walks up to it, after the two above: `EDG(metres inside)` and `SEE(EL.slice(0,16),1.4,4)`, `PUSH_(x,z,dx,dz,s)` walks against it |
| `ex.js` | Explore: `EX()` goes in, `STAND(x,z,dx,dz)`, `BLOW(…)`, `SHOOT_(seconds,[moments])`, `PUT(SH_)` shows them, `GPUT` how much the chip has to do |
| `bk.js` | brings houses and landmarks down step by step: `TICK`, `BOOMQ`, `BM`, `VM`, `STILLS`, `REEL` |
| `start.js` | how long it takes from opening the page to playing: `GO3(seconds to wait before pressing)`, `GO5`, `GO6` |
| `programs.js` | what the programs of the chip are and cost: `COMP()`, `CT3`, `CUTS3` |
| `newb.js` `playrw.js` `all.js` | test players for the tapes; `peek.js` `play.js` `smooth.js` for the running game |
| `phones.js` | two phones on one page, with their buttons, on a real graphics chip; how to use it stands in its first line |
| `thumbs.js` | the Sagamore Bridge with two thumbs, or with a mouse: `THUMB(seconds)` plays, `TH.log` tells what happened |
| `drv.js` `wnt.js` `bus.js` `driver.js` | somebody who drives the school bus, and the bus from all sides |
| `film.js` `frames.js` `levels.js` `opens.js` `wk.js` | whole chapters at once, in frames; whether everything still builds everywhere |
| the rest | one mission each: the first line of each file says which |

A call from outside may last 45 seconds at most, and what it returns is cut at 1,000 characters.

`PEEK.FX.explosion(p, 1.5, {w: 1.45, nodig: true})` is what a charge does to buildings and small things, but not to cars, helicopters and carriers. For those stand beside them and press the keys: `await tap('KeyG')`, walk away, `await tap('KeyX')`.
