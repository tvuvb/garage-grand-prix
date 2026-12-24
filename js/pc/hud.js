// The PC race display: a standings board with gaps, and a dash with rev lights, pedals and steering. Sits in the race screen that ui.js made.
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const LEDS = 15;

export function createHud(root) {
  document.head.insertAdjacentHTML("beforeend", '<link rel="stylesheet" href="css/pc.css">');
  document.body.classList.add("pc");
  const screen = root.querySelector('[data-screen="race"]'), dash = screen.querySelector(".dash");
  const board = document.createElement("ol"); board.className = "hud board"; board.setAttribute("aria-label", "Standings"); screen.appendChild(board);
  const leds = document.createElement("div"); leds.className = "leds"; leds.innerHTML = "<i></i>".repeat(LEDS); dash.prepend(leds);
  const pedals = document.createElement("div"); pedals.className = "inputs"; pedals.setAttribute("aria-hidden", "true");
  pedals.innerHTML = '<div class="turn"><i></i></div><div class="ped b"><i></i></div><div class="ped t"><i></i></div>'; dash.appendChild(pedals);
  const [turn, brake, gas] = pedals.querySelectorAll("i"), lamps = [...leds.children];
  let race = null, rows = [], since = 0, lit = -1; const shown = new Map();
  const put = (el, v, fn) => { if (shown.get(el) !== v) { shown.set(el, v); fn(v); } };

  function begin(r) {
    race = r; since = 9; shown.clear(); board.hidden = r.cars.length < 2;
    board.innerHTML = r.cars.map(() => "<li><b></b><i></i><span></span><em></em></li>").join("");
    rows = [...board.children].map(li => ({ li, pos: li.children[0], dot: li.children[1], name: li.children[2], gap: li.children[3] }));
  }
  function frame(r, dt, input) {
    if (r !== race) begin(r);
    const p = r.player, n = Math.round(Math.max(0, Math.min(1, (p.rpm - 0.45) / 0.5)) * LEDS);
    if (n !== lit) { lit = n; lamps.forEach((l, i) => l.classList.toggle("on", i < n)); leds.classList.toggle("shift", n >= LEDS); }
    put(turn, Math.round(input.steer * 50) / 50, v => { turn.style.transform = `translateX(${v * 100}%)`; });
    put(brake, Math.round(p.brake * 25) / 25, v => { brake.style.transform = `scaleY(${v})`; });
    put(gas, Math.round(p.throttle * 25) / 25, v => { gas.style.transform = `scaleY(${v})`; });
    if ((since += dt) < 0.25 || rows.length < 2) return; since = 0;
    // gaps in seconds to the player: distance over the player's average speed so far, so they always grow down the list
    const pace = Math.max(20, p.sim.dist / Math.max(r.time, 1));
    r.order.forEach((c, i) => {
      const w = rows[i], t = Math.abs(c.sim.dist - p.sim.dist) / pace;
      put(w.pos, i + 1, v => { w.pos.textContent = v; });
      put(w.name, c.spec.short, v => { w.name.innerHTML = esc(v); w.dot.style.background = c.spec.accent || c.spec.colour; w.li.classList.toggle("me", c.isPlayer); });
      put(w.gap, c.isPlayer ? "" : r.time < 1 ? "" : c.finished ? "Finished" : t > 60 ? "1 min" : t.toFixed(1) + " s", v => { w.gap.textContent = v; });
    });
  }
  return { frame };
}
