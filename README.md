# Garage Grand Prix

An arcade racing game for iPhone that works offline. Five cars from a die-cast collection race at Monza, Budapest and Le Mans. Le Mans comes in two versions: with the two chicanes on the Mulsanne Straight, and flat out without them.

**Play:** https://tvuvb.github.io/garage-grand-prix/

## Put it on your iPhone

1. Open the link above in Safari while you are online.
2. Tap Share, then Add to Home Screen.
3. Open the game from the Home Screen while still online. Wait for **Ready offline** in the garage before disconnecting. If the download fails, reconnect and tap **Retry**.

After that it also starts in airplane mode.

## Get faster

- The **racing line** on the road tells you what to do: brake where it is red, ease off where it is amber, go where it is green. It fits the car you drive and the speed you are doing. Turn it off in Settings.
- **Time trial** has bronze, silver and gold times for every car on every track. The garage shows your best lap and your medals.
- The **cup** is three races, at Monza, Budapest and Le Mans, in one car against the same rivals. Every place earns points, and the table is kept when you close the game.
- Your best lap comes back as a **ghost car** to race against. It starts with the first record you set from now on.

## Play it on a computer

Open the same link in Chrome, Edge or Firefox. The PC version starts by itself: **Ultra** graphics (sun shadows, glow, motion blur, a mirror in the driver's view), a bigger race display and keyboard, gamepad or wheel. If it isn't smooth, choose High or Light under Graphics in Settings.

## Work on it

Plain JavaScript modules, no packages to install.

- `node tools/build.mjs` makes `dist/online` and `dist/offline` (the Home Screen version).
- `node test/sim/run.mjs` checks the driving. The tests in `test/screens` and `test/world` also need Playwright.
- `docs/CONTRACT.md` explains how the pieces connect.
- `AGENTS.md` has the rules for coding assistants.
- Every push to `main` runs the driving, controls, time trial, test drive, PC and offline tests. Only if they all pass does it update the link above.

## Credits

- Track data: [TUMFTM/racetrack-database](https://github.com/TUMFTM/racetrack-database), LGPL-3.0 (`data/LGPL-3.0.txt`), based on data © OpenStreetMap contributors. Converted by `tools/make-track.mjs`. This covers `data/monza.js`, `data/budapest.js` and `test/sim/circuits/`.
- Le Mans (`data/lemans.js`, `data/lemans-straight.js`): [tobi/track-atlas](https://github.com/tobi/track-atlas), MIT, measured from BD ORTHO and LiDAR HD © IGN ([Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/)) and based on data © OpenStreetMap contributors. Both files are derived databases under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Converted by `tools/make-lemans.mjs`.
- 3D library: [three.js](https://github.com/mrdoob/three.js) r149, MIT (`vendor/three.LICENSE`).

A personal, non-commercial project. Car and circuit names belong to their owners, who have no connection with this game.
