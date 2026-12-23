// The box the whole game sits in. An iPhone web page can't lock sideways, so on a touch device held upright the box is
// turned 90° clockwise to fill the window: the top of the game is at the phone's right edge.
const coarse = matchMedia("(pointer: coarse)"), game = document.getElementById("game"), listeners = [];
let right = 0;
export let turned = false;
export const onTurn = fn => listeners.push(fn);

function apply() {
  const w = innerWidth, h = innerHeight, now = coarse.matches && h > w, was = turned;    // measured, because vh ignores Safari's bars
  turned = now; right = w;
  document.documentElement.classList.toggle("turned", now);
  game.style.width = (now ? h : w) + "px"; game.style.height = (now ? w : h) + "px";
  game.style.transform = now ? `translateX(${w}px) rotate(90deg)` : "";
  if (now !== was) listeners.forEach(f => f());
}
apply();
addEventListener("resize", apply);
addEventListener("orientationchange", () => { apply(); setTimeout(apply, 300); });            // iOS may report the old size at first
coarse.addEventListener?.("change", apply);

// window coordinates -> the game's own
export const point = (x, y) => turned ? { x: y, y: right - x } : { x, y };
export function rect(el) {
  const r = el.getBoundingClientRect(), a = point(r.left, r.top), b = point(r.right, r.bottom);
  return { left: Math.min(a.x, b.x), right: Math.max(a.x, b.x), top: Math.min(a.y, b.y), bottom: Math.max(a.y, b.y), width: Math.abs(b.x - a.x), height: Math.abs(b.y - a.y) };
}
