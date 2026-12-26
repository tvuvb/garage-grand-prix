// Gaps between cars in seconds, measured the way timing screens do: how long ago was the car in front where I am now?
// Every car leaves the time at each marker along the lap. Runs in Node; nothing is allocated while racing.
const EVERY = 20, BACK = 400;                                 // metres between markers, room for the grid behind the line

export function createGaps(race) {
  const cars = race.cars, size = Math.ceil((race.laps * race.track.length + BACK) / EVERY) + 4;
  const seen = cars.map(() => new Float32Array(size)), last = cars.map(() => -1);
  function update() {
    for (let i = 0; i < cars.length; i++) {
      const at = Math.min(size - 1, Math.max(0, Math.floor((cars[i].sim.dist + BACK) / EVERY)));
      if (at < last[i]) last[i] = at;                         // put back on the track: it passes these markers again
      while (last[i] < at) seen[i][++last[i]] = race.time;
    }
  }
  // seconds from `ahead` to `behind`
  function between(ahead, behind) {
    const i = cars.indexOf(ahead), f = Math.max(0, (behind.sim.dist + BACK) / EVERY), a = Math.floor(f);
    if (a >= last[i]) return 0;                               // less than one marker apart
    return Math.max(0, race.time - (seen[i][a] + (seen[i][a + 1] - seen[i][a]) * (f - a)));
  }
  return { update, between };
}
