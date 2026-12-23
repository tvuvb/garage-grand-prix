// Cameras: chase (low, springy), far, driver (over the bonnet). Needs only a camera with position / lookAt / fov / updateProjectionMatrix.
// All smoothing uses exp(-dt / time), so it looks the same at 30, 60 or 120 fps.
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), D2R = Math.PI / 180;
export const VIEWS = {            // back, up: metres · ahead, aimUp: the point looked at · fov at rest, extra at speed (degrees, landscape) · pull: metres further back at speed
  chase: { back: 5.3, up: 1.62, ahead: 5.5, aimUp: .82, fov: 58, wide: 17, pull: 1.15, lag: .13, slide: .55 },
  far: { back: 7.6, up: 2.7, ahead: 6, aimUp: .75, fov: 56, wide: 14, pull: 1.7, lag: .17, slide: .55 },
  driver: { fov: 70, wide: 14 },
};
export function createCameraRig(camera) {
  const modes = ["chase", "far", "driver"];
  let yaw = 0, fast = 0, push = 0, side = 0, tilt = 0, kick = 0, t = 0, gx = 0, gy = 0, lastSpeed = 0, fresh = true, bob = 0;
  const ease = (dt, time) => 1 - Math.exp(-dt / time);
  const setFov = (v, aspect) => {
    // three.js fov is vertical. On a tall phone the sideways view would become a slit, so open it up, up to a limit.
    const half = Math.tan(v * D2R / 2), need = .46 / Math.max(aspect, .3), f = 2 * Math.atan(aspect < 1.2 ? Math.max(half, Math.min(need, half * 1.38)) : half) / D2R;
    if (Math.abs(f - camera.fov) > .02) { camera.fov = f; camera.updateProjectionMatrix(); } return f;
  };
  // direction the chase camera sits behind: between where the car points and where it is going, so a slide shows its angle
  const heading = c => { const v = Math.hypot(c.vx, c.vz); if (v < 4 || c.speed < 1) return c.h; const going = Math.atan2(-c.vz, c.vx); return c.h + clamp(wrap(going - c.h), -.9, .9) * VIEWS.chase.slide * clamp((v - 4) / 8, 0, 1); };

  const rig = {
    mode: "chase", modes,
    next() { rig.mode = modes[(modes.indexOf(rig.mode) + 1) % modes.length]; fresh = true; return rig.mode; },
    snap(c) { yaw = heading(c); fast = clamp(Math.abs(c.speed) / 90, 0, 1); push = side = tilt = kick = 0; lastSpeed = c.speed; fresh = true; },
    shake(force) { kick = Math.min(1, kick + force); },
    update(c, dt, opts) {
      dt = Math.min(dt, .1); t += dt; const look = opts && opts.look || 0, aspect = opts && opts.aspect || 1.8, V = VIEWS[rig.mode] || VIEWS.chase, u = Math.abs(c.speed), P = camera.position;
      if (fresh) yaw = heading(c);
      fast += (clamp((u - 8) / 82, 0, 1) - fast) * ease(dt, .45);
      const acc = dt > 0 ? clamp((c.speed - lastSpeed) / dt, -30, 20) : 0; lastSpeed = c.speed; push += (acc - push) * ease(dt, .28);
      kick *= Math.exp(-dt / .22);
      // shake: smooth sums of sines, tiny at speed, more on rough ground and after a hit
      const rough = c.surface === "kerb" ? .5 : c.surface === "grass" || c.surface === "gravel" ? .8 : 0, amp = .006 * fast * fast + .016 * rough * Math.min(u / 25, 1) + .085 * kick;
      gx = amp * (Math.sin(t * 47) + .6 * Math.sin(t * 71 + 1)); gy = amp * (Math.sin(t * 53 + 2) + .6 * Math.sin(t * 83));

      if (rig.mode === "driver") {
        const e = c.spec && c.spec.phys && c.spec.phys.eye || [.1, 1.05, -.36], ch = Math.cos(c.h), sh = Math.sin(c.h);
        const g = clamp(-c.yawRate * c.speed, -25, 25);                                   // side pull, + in a right-hander
        side += (g - side) * ease(dt, .2); bob += ((c.bump || 0) - bob) * ease(dt, .04);
        // looking back is a camera on the tail: from the seat you would see the inside of the cut-away model
        const rear = look === 1, lean = side / 25, s = rear ? -1 : 1, f = rear ? -2.5 : e[0], r = rear ? 0 : e[2] + lean * .07, y = (rear ? 1.15 : e[1]) + bob * .7 + gy * .35;
        P.set(c.x + ch * f + sh * (r + gx * .3), y, c.z - sh * f + ch * (r + gx * .3));
        // look a little into the corner and, in a slide, towards where the car is going
        const v = Math.hypot(c.vx, c.vz), slip = v > 6 && c.speed > 2 ? clamp(wrap(Math.atan2(-c.vz, c.vx) - c.h), -.6, .6) : 0; yaw = fresh ? 0 : yaw + (slip * .45 - lean * .07 - yaw) * ease(dt, .16);
        const a = c.h + yaw, pitch = clamp(c.pitch || 0, -.04, .04) * .5;
        tilt += (clamp(lean, -1, 1) * -.022 - tilt) * ease(dt, .25);
        if (camera.up) camera.up.set(Math.sin(a) * -tilt, 1, Math.cos(a) * -tilt);
        camera.lookAt(P.x + Math.cos(a) * 20 * s, P.y - .75 + pitch * 20 + gy * 2, P.z - Math.sin(a) * 20 * s);
        setFov(V.fov + V.wide * fast, aspect); fresh = false; return;
      }
      if (camera.up) camera.up.set(0, 1, 0);                                              // outside views keep the horizon level
      yaw += wrap(heading(c) - yaw) * (fresh ? 1 : ease(dt, V.lag * (1 - .3 * fast) + (c.drifting ? .05 : 0)));
      const back = look === 1 ? -1 : 1;                                                    // look back is a straight cut: no spinning view
      const tall = clamp((1.2 - aspect) / .75, 0, 1), dist = V.back * (1 + .34 * tall) + V.pull * fast + 1.8 * tall * Math.abs(wrap(yaw - c.h)) + clamp(push * .035, -.45, .55), up = V.up * (1 + .42 * tall) + .12 * fast;
      const cy = Math.cos(yaw), sy = Math.sin(yaw);
      P.set(c.x - cy * dist * back + sy * gx, Math.max(up + gy, .7), c.z + sy * dist * back + cy * gx);
      const ah = V.ahead * back; camera.lookAt(c.x + cy * ah + sy * gx * .5, V.aimUp + gy * .5, c.z - sy * ah + cy * gx * .5);
      setFov(V.fov + V.wide * fast * fast * .55 + V.wide * fast * .45 + 2.5 * (c.draft || 0), aspect); fresh = false;
    },
  };
  return rig;
}
