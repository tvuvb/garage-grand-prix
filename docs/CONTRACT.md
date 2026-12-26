# Garage Grand Prix: how the pieces connect

A personal arcade racer for iPhone Safari, with a PC version on top (see "PC version"). Five cars from the owner's die-cast collection race at Monza, Budapest and Le Mans.
Feel target: GTA Online stunt/road races. Strong grip, instant fun, easy handbrake slides, slipstream, contact without spinning out, a chase camera that pulls back with speed. Not a sim, but each car must feel different.
Plain ES modules in `js/`, no bundler, no npm dependencies, no network use at run time. Global `window.THREE` is three.js r149 (UMD, vendor/three.min.js). Use r149 names (`outputEncoding`, `sRGBEncoding`, `convertSRGBToLinear`).
Must hold 60 fps on an iPhone: few draw calls (aim under 150), few lights, no per-frame allocation in hot paths, no post-processing (that is for the PC version only).
Only edit the files you own. If you need something from another piece, code to this contract and say so in your report.

## Axes and units
Metres, seconds, radians. x east, y up, z south. Heading `h`: forward = (cos h, -sin h) in (x,z), identical to `object.rotation.y = h` for a model facing +x.
Right of forward = (sin h, cos h). Lateral offset `d` is + to the right. Steering +1 = full RIGHT (so it makes h decrease). Ground is flat, y = 0.

## Track (js/track.js, data/<id>.js, js/tracks.js)
`js/tracks.js`: `TRACKS` (data, for menus), `getTrack(id)` (geometry, made once and kept). A new circuit = an entry in tools/make-track.mjs, an import in tracks.js, and a scenery theme. `flying` = where a time trial begins, `theme` = scenery, `corner.board` = brake boards.
Two versions of a circuit are two entries with their own id, so records, medals and ghosts stay apart: `variant` is the name on the button, and `variantOf` on the second one names the first. The menu then shows one track with a second row for its versions and remembers the last one used (`opt.version`).
Le Mans: `tools/make-lemans.mjs <track-atlas dir>` writes `data/lemans.js` (with `buildings`: houses and halls along the road) and `data/lemans-straight.js`, which imports it and swaps only the two stretches round the chicanes.
`createTrack(monza)` -> T: `n, step(≈2 m), length(5788), x[], z[], h[], curv[] (+left), wR[], wL[] (road half widths), kerbR/L[], runR/L[] (0 grass,1 gravel,2 asphalt), wallR/L[] (barrier distance from centre), line[] (racing line offset), lineCurv[], corners[{name,dir,from,apex,to}]`,
`T.locate(x,z,hintIndex,out) -> {i,s,d,h,curv,wR,wL}`, `T.at(s,d,out) -> {x,z,h,i,curv,wR,wL}`, `T.surface(i,d) -> "road"|"kerb"|"asphalt"|"grass"|"gravel"`. s = 0 is the start line; cars run toward increasing s (clockwise).

## PC version (js/pc/, css/pc.css)
Same game, cars, tracks and driving; `js/pc/detect.js` exports `PC` (a mouse and hover, or `?pc=1` / `?pc=0`). Only that small file is loaded on a phone. Never let a PC change alter what a phone loads or draws.
`render.js`: `createPicture(renderer) -> { render(scene, camera, {scenery, models, cars, player, driver, dt, still}), forget(), refresh(), level } | null` (null without WebGL 2 float buffers: plain picture). Draws the usual scene into a buffer with depth, then full-screen passes: sun shadow maps (scenery, redrawn after 14 m; cars, every frame), contact shading, glow, sun shafts, motion blur per car, grading, mirror. Used while `settings.quality === 2` (Ultra, PC only; rivals are then drawn "hi"). `level` 3..1 drops effects when a computer can't keep up. `forget()` after a camera cut, `refresh()` after new scenery.
`look.js`: what Ultra adds to the scene itself: `dressTrack(scenery, track)` (cloud sky, rubber on the racing line), `asphalt()` (grain for road and turf, used by `render.js`), `createReflections(renderer)` (the track mirrored in the player's paint: two sides of a small cube per frame). `createScenery(track, { groves: true })` plants real trees on Budapest's hills instead of domes. The paint writes how squarely it faces the sun into alpha, only while `mark` is 1.
`hud.js`: `createHud(root) -> { frame(race, dt, controls) }`: standings with gaps, rev lights, pedal bars. Test: `test/screens/pc.cjs`.
`cars.js`: cars that only the PC version has (the Porsche 963, `p963`, and 20 more from the collection): spec, sound, cockpit and model in one entry of `MORE`. `boot()` in main.js adds them to `CARS` and `ENGINES` and calls `addCar()` of carmodel.js before anything else is built, so a computer has 26 cars and a phone still five. **Classes** (`CLASSES` in js/cars.js, `cls` on each car: `race`, `hyper`, `super`, `sport`) hold cars that lap Monza within 5 % of each other, checked by `npm test`; `createRace({ rivals: "class" })` keeps a race to the player's class, `"all"` (the default) does not. The menu offers both on a computer, where the cars are sorted by class; on a phone all five always race together. To add a car, give it a class and set its grip so that its lap fits. There can be any number of cars: a race takes at most `FIELD` (6, in race.js), the player and a different handful of rivals each time, which is also the most Ultra can light. With more cars than that, `main.js` loads a model only when its car is chosen or races. Their records and laps are saved like the others'; a phone that finds one as the chosen car falls back to the first.
`js/models/pc/<id>.js`: finer models for a computer, listed in `DETAILED` in carmodel.js (made by `tools/blender/<id>_pc.py`, shaped from points measured in photos; what they share, such as the cabin, driver, lamps and brakes, is in `pckit.py`; `TRIM` beside `DETAILED` fits the driver's-view cockpit to the measured body, on a phone too). At most 100,000 triangles, 22,000 for the light version, 900 KB. `npm test` checks every file here, used or not, against the car's real size: length and width as given in the recipe, door mirrors apart, and 1.30 m high; a car that is taller in real life gets its height in `high` in `test/sim/run.mjs`. Offline: a computer registers `sw.js?pc=1` and saves these files too; a phone registers `sw.js` and never downloads them (`forPC` in tools/build.mjs decides which files those are).

## Input (js/input.js) — everything is a smooth amount, never on/off
`createInput(el, settings) -> { read(dt, speed) -> controls, setSettings(s), setEnabled(bool), on(name, fn), lastDevice, layout }`
controls = `{ steer:-1..1, throttle:0..1, brake:0..1, handbrake:0..1, look:-1|0|1 }` (same object reused). look 1 = look back.
Throttle reports the driver's input. In automatic mode, `assist()` sets engine power from steering, speed, brake and drift for both the player and the phone bot.
Events: `camera`, `pause`, `reset`. Sources: touch, keyboard (ramped), Gamepad API (sticks/triggers; axis mapping kept in one table so a sim wheel can be added later).
Touch: one thumb steers. The other has Throttle (outer edge), Brake (inward) and Drift (a bar above both); `steerSide:"right"` mirrors them; automatic throttle drops the Throttle pedal. Pedals are analog and relative: every press, and every swap, starts at zero wherever the thumb lands, and 56 px up from there is full; the zero point follows the thumb past either end. Output is eased at 20 per second both ways. The Drift button is off by default (`driftButton`; the keyboard and gamepad handbrake always work). With it on, Drift starts only once the pedal is full and the thumb is in the bar. A thumb on a pedal stays held, swaps pedals by sliding sideways, and sliding up onto Drift keeps the pedal's last amount. `upgrade(saved)` drops the old automatic-throttle default from settings saved without `controls: 2`.
`layout` = `{side, lock, brake, drift, throttle|null}` boxes in the game's own coordinates.

## Stage (js/stage.js) — how the game sits on the screen
`index.html` wraps `#view` and `#ui` in `#game`, sized from `innerWidth/innerHeight`. With a coarse pointer in an upright window `#game` is rotated 90° clockwise (`html.turned`), so it is always landscape on a phone. Imported first by main.js.
Exports: `turned`, `point(clientX, clientY) -> {x,y}`, `rect(el) -> {left,right,top,bottom,width,height}`, `onTurn(fn)`. Anything that reads pointer positions or element boxes must go through `point`/`rect`.
CSS rules: no `orientation` or viewport-size media queries and no `vw`/`vh` that assume the window matches the game (ui.js `fit()` sets `land/port/short/w700/h340…h740` classes from the container). Safe areas: use `--sat/--sar/--sab/--sal`, which are remapped when turned. When turned, ui.js scrolls panels and drags the volume slider itself.

## Cars (js/cars.js) — ids: one1, gt3rs, amggt, murcielago, p1gtr
`export const CARS = [{ id, name, maker, short, year, colour:"#hex", facts:{power_hp, weight_kg, drive, zeroTo100, top_kmh, engine}, bars:{speed, accel, grip, brakes, drift} (0..1, honest), blurb, phys:{...} }]`
facts are the real researched figures; phys is the tuned game version.

## Race simulation (js/physics.js, js/ai.js, js/race.js) — no three.js, must run in Node
`createRace({ track, playerId, laps, mode:"race"|"trial", difficulty:0|1|2, assists:{autoThrottle, steerHelp} }) -> race`
race: `step(dt, controls)` (called at a fixed 1/120), `cars[]`, `player` (a car), `phase: "grid"|"countdown"|"racing"|"finished"`, `countdown` (seconds left, 3..0), `time`, `order[]` (cars in race order), `events[]` (consumer empties it each frame), `resetCar(car)`, `results()` -> [{id, name, position, time, bestLap, gap}].
events: `{type:"hit",car,force 0..1,x,z,wall:bool} {type:"gear",car,up} {type:"lap",car,lap,time,best:bool} {type:"count",n:3|2|1|0} {type:"finish",car,position} {type:"overtake",car,position} {type:"wrongway",on:bool}`
car state (plain object, stable shape): `{ id, spec, isPlayer, x, z, h, vx, vz (world), speed (forward m/s, signed), yawRate, steer (-1..1 actual), wheelSteer (radians, + right), wheelSpin (radians, accumulates), throttle, brake, handbrake, gear, rpm (0..1 of redline), slip (0..1, tyres sliding), drifting:bool, draft (0..1), surface, pitch, roll, bump (small body motion, radians/metres), track:{i,s,d}, lap (1-based), lapTime, lastLap, bestLap, position, finished, wrongWay }`
Pitch +nose up, roll + leans right.

## Cameras (js/camera.js)
`createCameraRig(camera) -> { mode, modes:["chase","far","driver"], next(), snap(car), update(car, dt, {look, aspect}) , shake(force) }`. "driver" is a view over the bonnet from the driver's eye point; `spec.phys` may supply eye position. Must work in portrait and landscape. The rig needs only a camera object with position/lookAt/fov/updateProjectionMatrix.

## Scenery (js/scenery.js)
Themes: `park` (Monza, in scenery.js itself), `valley` (Budapest, js/scenery-valley.js) and `sarthe` (Le Mans, js/scenery-sarthe.js: stands and pits, tyre bridge, big wheel, pine woods and houses beside the public road). A theme is an object of options that scenery.js reads, plus functions that add its own things.
`createScenery(track, {quality:0|1}) -> { group, update(camera, time), sun: DirectionalLight, setLights(n 0..5) (start gantry red lights, 5 = all on, 0 = out), sky, fog }`
Monza's main grandstand (`PARK.stands` marked "main") is a model: `tools/blender/grandstand.py` (bpy; see its docstring) writes `js/models/grandstand.js`: integers, 9 per vertex (position cm, normal, palette index, baked occlusion and sun), index lists per part (`bay` 10 m long, `bayTrim` for quality 1, `start`, `end`, `flag`), seats and two spectator meshes.
The other six stands use the smaller open one: `tools/blender/tribune.py` writes `js/models/tribune.js` in the same layout, with four baked suns instead of one because those stands face different ways. `tools/blender/standkit.py` holds what both recipes share.
`js/scenery-stand.js` lays the bays into the chunks' solid geometry (no extra draw calls), lights them and seats a random crowd. Edit the recipe and run it again; never edit the data by hand.

## Car models (js/carmodel.js)
`await loadModels(ids)` (all without `ids`; `hasModels(ids)` tells whether they are in) then `createCarModel(id, {lod:"hi"|"lo"}) -> { group, length, width, update(car, dt), setLod(lod), setDriverView(bool) , dispose() }`. update() places the car, turns and steers the four wheels, tips the body, lights the brake lights. Original generator: garage/car3d.js (window.Car3D) and garage/specs.js (own copies; the owner's app itself must not change).
A car in the `MODELS` table (now all five: `one1`, `murcielago`, `p1gtr`, `amggt` and `gt3rs`) uses a sculpted model at both levels of detail, if `js/models/<id>.js` loads (needs DecompressionStream); otherwise the car3d.js shape. `tools/blender/<id>_pc.py --phone` (bpy) sculpts it: the recipe of the computer's model with fewer triangles (`PHONE` in `carkit.py`, or `phone` in the recipe), at most 62,000 for the player's car and 18,000 for a rival, 700 KB a file. `<id>.py` without `_pc` is the older, simpler shape, no longer used. `tools/blender/carpack.py` (see its docstring) writes the file: `CAR` = L, W, foot, wsX, hubs, glow, `mats` per slot and the part table; `DATA` = base64 of gzipped int16 positions, int8 normals with baked occlusion and indices. Right half of mirrored parts and right wheels only. Mats: `c` colour, `r` roughness, `m` metalness, `paint` (clear-coated), `carbon` (twill weave), `flake` (sparkle). Slots `glass`, `tail`, `tail2`, `lamp`, `mirror` (hidden from the driver), `cover` (clear, one fixed glass look, full detail only), `window` (clear glass with a cabin and a driver behind it, full detail only; the light version keeps plain black glass) and `caliper` (doesn't spin) behave as named. `mesh: 1` on a material draws honeycomb. The weave and flakes are worked out in the shader, close up only. Edit the recipe and run it again; never edit the data by hand.
`createShowroom() -> { scene, camera, setCar(id), update(dt, aspect), environment(renderer) }`

## Effects (js/effects.js)
`createEffects(track) -> { group, update(race, dt, camera), clear() }`: skid marks, tyre smoke, gravel/grass dust, sparks on hits, speed streaks in slipstream. Pooled, no allocation per frame.

## Screens (js/ui.js, css/style.css) and sound (js/audio.js)
`createUI(root, { cars: CARS, tracks: TRACKS, settings, on }) -> { show("menu"|"race"|"pause"|"results"|"loading", data), frame(race, dt), flash(text, kind), progress(0..1,label), bestSplits(), selected }`
In time trials, pass the saved `splits` to `show("race", data)` and save `bestSplits()` after `frame()` on a new record. The numeric best and its matching splits share one storage write per record. Older records without splits still support full-lap comparisons.
`on = { select(id), start({carId, trackId, mode, laps, difficulty}), pause(), resume(), restart(), quit(), setting(key,value), camera(), reset() }`
`on.record(carId, trackId) -> { time, goals }` fills the medal plate in the garage. Pass `goals` to `show("race", data)` in time trials: the display names the next medal to go for.
settings = `{ camera, autoThrottle:false, controls:2, steerHelp:true, line:true (false on a computer), sound:0..1, units:"km/h"|"mph", steerSide:"left"|"right", quality }` saved in localStorage (try/catch).
`createAudio() -> { unlock() (call from a tap), frame(race, dt, camMode), ui(name), setVolume(v), suspend(), resume() }`. All sound made in code with WebAudio. An engine is a few numbers in `ENGINES`; `banks` gives a V12 the growl of its two exhausts.

## Cup (js/cup.js)
Rules only, runs in Node: `ROUNDS`, `POINTS`, `createCup`, `score(cup, results)`, `standings(cup)`, `lapsAt(cup, round)`, `restore(text, cars)`. A cup is plain data under `garage-gp-cup`: car, difficulty, laps, the field (the same rivals in all three races) and the places of every race so far; points are never saved, they follow from the places. main.js starts the rounds (`startRace({ ..., rivals: [ids], cup: true })`), counts a race once the player has finished it, and leaves the garage's own car and track alone. A race left early doesn't count.
ui.js shows one `cup` screen with three faces: the plan, the table between races, the result. It needs `on.cup() -> cup | null`, `on.newCup({carId, laps, difficulty, rivals})`, `on.nextRound()`.

## Help and goals (js/line.js, js/medals.js, js/ghost.js, js/gaps.js)
All sums run in Node; only `createLine` and `haunt` need three.js.
`line.js`: the racing line on the road, one draw call. `lineGuide(track, spec) -> { v, peak, kind }` is the speed to aim for with a margin (`MARGIN`), `warn(guide, i, speed, pull, ahead)` how hard a point warns: 0 green, 1 amber (ease off), 2 red (brake). The shader does the same sum as `warn()`: change both together. `lineBot` in `test/sim/bot.mjs` drives by the colours alone, and `npm test` wants clean laps from it.
`medals.js`: `goals(track, spec) -> [{ id, name, time }]` bronze, silver, gold, as multiples of the car's ideal lap, so tuning a car moves its goals; `medal(time, goals) -> 0..3`. Medals are never saved: they follow from the record.
`ghost.js`: `createRecorder()` with `step(car)` after every race step; `.lap` is the last whole lap, ten samples a second, about 8 KB. `createReplay(lap)` with `at(seconds)` and `pose`; `haunt(model)` makes a car model see-through. Saved per car and track under `garage-gp-ghost/<track>/<car>` and shown only while its `time` equals the record in `garage-gp-best`. It never touches another car.
`gaps.js`: `createGaps(race)` with `update()` every frame and `between(ahead, behind)` in seconds, from the time each car passed markers 20 m apart. The phone shows the cars in front and behind; the PC version has its own standings.

## Shell (js/main.js, index.html) — owned by the orchestrator
Renderer, loop (fixed 1/120 steps, max 8 per frame), scene switching, wiring. Exposes `window.__game = {race, renderer, ui, ...}` for tests.
