// The circuits you can race on. Geometry is worked out the first time a circuit is used, then kept.
import monza from "../data/monza.js";
import budapest from "../data/budapest.js";
import lemans from "../data/lemans.js";
import lemansStraight from "../data/lemans-straight.js";
import { createTrack } from "./track.js";
export const TRACKS = [monza, budapest, lemans, lemansStraight];
const made = new Map();
export const trackData = id => TRACKS.find(t => t.id === id) || TRACKS[0];
export const getTrack = id => { const d = trackData(id); if (!made.has(d.id)) made.set(d.id, createTrack(d)); return made.get(d.id); };
