// Is this a computer? Then the PC version runs: js/pc/ is only loaded there, so the phone game stays as light as it was.
// ?pc=1 or ?pc=0 in the address decides it by hand (tests, or a tablet with a mouse).
const asked = new URLSearchParams(location.search).get("pc");
const tablet = navigator.maxTouchPoints > 1 && /Mac|iPad|iPhone|Android/i.test(navigator.platform + " " + navigator.userAgent);
export const PC = asked != null ? asked !== "0" : matchMedia("(hover: hover) and (pointer: fine)").matches && !tablet;
