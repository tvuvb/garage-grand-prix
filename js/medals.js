// Time trial medals. The goals come from what each car can really do on the circuit, so they are equally hard for all of them.
// Runs in Node.
import { speedProfile } from "./ai.js";
// Lap time as a multiple of the car's ideal lap. For scale, the game's own drivers manage about 1.24 on Easy, 1.11 on Fair and 1.02 on Hard.
export const MEDALS = [["bronze", "Bronze", 1.24], ["silver", "Silver", 1.12], ["gold", "Gold", 1.045]];
const known = new WeakMap();                                  // track -> car id -> goals

// [{ id, name, time }], easiest first, in tenths of a second
export function goals(track, spec) {
  let cars = known.get(track); if (!cars) known.set(track, cars = {});
  return cars[spec.id] ||= (ideal => MEDALS.map(([id, name, k]) => ({ id, name, time: Math.round(ideal * k * 10) / 10 })))(speedProfile(track, spec).time);
}
// how many medals a lap time is worth: 0 none, 1 bronze, 2 silver, 3 gold
export const medal = (time, list) => time > 0 ? list.filter(g => time <= g.time).length : 0;
