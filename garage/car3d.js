/* The Garage: die-cast car engine (window.Car3D).
   Every car is generated from its record: look(c) picks a body and paint, build() lofts it.
   Sections: 1 helpers · 2 look rules · 3 bodies · 4 loft · 5 details and wheels · 6 special bodies
             7 build · 8 studio and camera · 9 thumbs and observe · 10 turntable · 11 merged cars for the car park */
(function () {
"use strict";

/* ───────────────────────── 1. helpers ───────────────────────── */
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const PI = Math.PI;

/* Monotone cubic through [x,y,sharp?] points: never overshoots; a third value of 1 makes a crisp corner. */
function curve(pts) {
  const n = pts.length, d = [];
  for (let i = 0; i < n - 1; i++) d.push((pts[i + 1][1] - pts[i][1]) / (pts[i + 1][0] - pts[i][0] || 1e-6));
  const mL = [], mR = [];
  for (let i = 0; i < n; i++) {
    const a = d[i - 1], b = d[i];
    if (i === 0) { mL[i] = mR[i] = b; continue; }
    if (i === n - 1) { mL[i] = mR[i] = a; continue; }
    if (pts[i][2]) { mL[i] = a; mR[i] = b; continue; }
    let m = a * b <= 0 ? 0 : (a + b) / 2;
    if (m) { m = Math.sign(m) * Math.min(Math.abs(m), 3 * Math.abs(a), 3 * Math.abs(b)); }
    mL[i] = mR[i] = m;
  }
  return x => {
    if (x <= pts[0][0]) return pts[0][1];
    if (x >= pts[n - 1][0]) return pts[n - 1][1];
    let i = 0; while (x > pts[i + 1][0]) i++;
    const h = pts[i + 1][0] - pts[i][0], t = (x - pts[i][0]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * pts[i][1] + (t3 - 2 * t2 + t) * h * mR[i] +
      (-2 * t3 + 3 * t2) * pts[i + 1][1] + (t3 - t2) * h * mL[i + 1];
  };
}
/* piecewise linear lookup [[t,v]...] */
function lin(tab, t) {
  if (t <= tab[0][0]) return tab[0][1];
  for (let i = 1; i < tab.length; i++) if (t <= tab[i][0]) {
    const a = tab[i - 1], b = tab[i]; return lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0] || 1e-6));
  }
  return tab[tab.length - 1][1];
}
const P = s => s.split(" ").map(p => p.split(",").map(Number));   // "x,y x,y,1" → [[x,y],[x,y,1]]

/* ───────────────────────── 2. look: record → descriptor (pure, no THREE) ───────────────────────── */
const BASE_COL = { grey: "#8E959C", red: "#C8161D", white: "#E6E5E0", blue: "#1553B0", black: "#0E0F11", orange: "#EE6A12",
  green: "#197A43", yellow: "#F6C500", purple: "#4B2A86", gold: "#C69A2B", teal: "#10807F", brown: "#6E4228", tan: "#C2A578", silver: "#C3C8CD" };
/* whole phrases first; the first hit wins */
const SHADES = [
  ["bright wine", "#8A1226"], ["wine red", "#5A0F1F"], ["burgundy", "#560E22"], ["burgondy", "#560E22"], ["wine", "#5A0F1F"],
  ["deep red", "#8E0A12"], ["dark red", "#7E0D12"], ["bright red", "#E3141B"],
  ["midnight", "#121C3F"], ["navy", "#16264F"], ["dark metalic blue", "#152D66"], ["dark blue", "#15295E"], ["deep metalic blue", "#102A6B"],
  ["light blue", "#66AEE0"], ["bright blue", "#0A72E8"], ["turquise", "#14B0B5"], ["turquoise", "#14B0B5"], ["teal", "#0E7C80"],
  ["sea green", "#1F8C6E"], ["sea", "#14607A"], ["lime", "#A5D61B"], ["racing green", "#0C3B2E"], ["forest", "#1E4A2C"],
  ["dew green", "#8FCB9B"], ["dark green", "#103D29"], ["deep green", "#0D4A30"], ["light green", "#8CC971"],
  ["rust", "#A4481C"], ["sunset", "#D9481F"], ["bubblegum", "#F06FA8"], ["bublegum", "#F06FA8"],
  ["pearlcresent blue", "#3C3C9E"], ["pearlescent blue", "#3C3C9E"], ["torino", "#A8121B"],
  ["bright orange", "#FF6A00"], ["soft orange", "#F29A52"], ["bright gold", "#E0B23A"],
  ["dark steel", "#4A4F55"], ["steel", "#7C858E"], ["stone", "#8D8A80"], ["silver", "#C3C8CD"], ["dark grey", "#53585E"], ["dark gray", "#53585E"],
  ["tan", "#B08A5C"],
];
const MARK_COL = { white: "#F4F3EE", black: "#101113", red: "#C8161D", blue: "#1553B0", gold: "#C69A2B", yellow: "#F6C500",
  orange: "#EE6A12", green: "#1C7A3E", teal: "#11A6A0", lime: "#A5D61B", pink: "#EF5A9D", silver: "#C3C8CD", grey: "#8E959C" };
const COLRE = "(white|black|red|blue|gold|yellow|orange|green|teal|lime|pink|silver|grey)";

function mix(a, b, t) {
  const p = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16));
  const x = p(a), y = p(b);
  return "#" + x.map((v, i) => Math.round(lerp(v, y[i], t)).toString(16).padStart(2, "0")).join("");
}
const lum = h => [1, 3, 5].reduce((s, i, k) => s + parseInt(h.slice(i, i + 2), 16) * [0.21, 0.72, 0.07][k], 0) / 255;

const SPECS = window.CAR_SPECS || [];
/* Ordered rules: [pattern on "brand model spec", body, {extras}]. First match wins. */
const RULES = [
  // specials
  [/morgan.*super ?3/, "trike"],
  [/type 49|lotus 49/, "f1old"],
  [/\bf1\b.*(team|car)|formula|\b(mcl|sf|rb|w|amr|a|fw|c|vf)-?\d{2}[a-z]?\b.*\bf1\b/, "f1"],
  [/delorean alpha/, "mid"], [/delorean/, "delorean"],
  [/id\.? ?buzz/, "buzz"], [/\bbus\b|kombi|samba|transporter|drag bus/, "buzz"],
  [/supervan|\bvan\b|transit/, "van"],
  [/volkswagen (bug|beetle)|beetle/, "bug"],
  [/mini cooper|\bmini\b(?!.*zonda)/, "mini"],
  [/fiat 500/, "fiat500"],
  [/\bc10\b|chevy pickup|f-?100/, "c10"],
  [/king cab|f-?150|f-?350|silverado|ram 1500|gladiator|ranger|hilux|tacoma|\bpickup\b/, "pickup"],
  [/lm002/, "lm002"],
  [/hummer ev/, "pickup", { boxyNose: 1 }],
  [/defender|g-?class|hummer|fj cruiser|bronco|wrangler|g ?63/, "boxy"],
  [/urus|bentayga|cayenne|cherokee|velar|range rover|\bsuv\b|tesla y\b|ev6|macan|dbx|purosangue|trackhawk|pickster/, "suv"],
  // open classics
  [/shelby cobra|\bcobra 427/, "cobra", { open: 1 }],
  [/\b507\b/, "roadster", { open: 1 }],
  [/tipo 61|300 slr|monza sp|\belva\b|speedster.*aston|v12 speedster|barchetta/, "barchetta", { open: 1 }],
  // endurance prototypes
  [/333 ?sp|\b(962|963|917|787b|499p)(kh|lh)?\b|r390|911 gt1|\b9x8\b|gtp\b|cadillac lmp|\blmp\b|lmdh|hypercar le mans/, "lmp"],
  [/clk gtr/, "lmp", { gtr: 1 }],
  [/porsche 906|carrera 6\b|carrera gts|904/, "midclassic"],
  [/ferrari p4|\bp4\b|330 p/, "midclassic", { low: 1 }],
  [/miura/, "miura"],
  [/gt40/, "gt40"],
  // Porsche
  [/porsche 356/, "p356"],
  [/porsche 959/, "rear911", { era: "959" }],
  [/porsche 914/, "p914"],
  [/boxster|cayman|718/, "cayman"],
  [/porsche 911/, "rear911"],
  [/carrera gt|porsche 918/, "hyper", { carreraGT: 1 }],
  [/sport tourismo/, "wagon", { panamera: 1 }],
  [/panamera|taycan/, "sedan", { fastback: 1 }],
  // Italian wedges and supercars
  [/slr mclaren/, "gt"],
  [/quattro|\bm3\b.*\b19(8\d|90|91)$/, "boxcoupe", { rally: 1 }],
  [/lancer|\bevo\b.*mitsubishi|mitsubishi.*\bevo\b/, "evo"],
  [/\bsel\b/, "formal"],
  [/\bsec\b/, "formal", { twoDoor: 1 }],
  [/nissan.*gt-r.*\b20\d\d$|nissan gt-r\b(?!.*19)/, "gtr"],
  [/gr ?86|\bbrz\b/, "coupe"],
  [/speirling/, "hyper"],
  [/tesla roadster.*20[2-9]\d/, "mid"],
  [/countach/, "countach"],
  [/stratos/, "stratos"],
  [/f40/, "f40"],
  [/testarossa|512 ?tr/, "testarossa"],
  [/aventador|huracan|gallardo|murcielago|diablo|reventon|sian|veneno|sesto|centenario|revuelto|essenza|estoque(?!)/, "wedge"],
  [/esprit|espirit|xj220|lotus m250|project m250|europa/, "mid"],
  [/valkyrie|bolide|p1\b|senna|solu?st|speedtail|w1\b|amg one|mercedes-amg one|utopia|huayra|zonda|chiron|veyron|beyron|enzo|laferrari|fxx|jesko|agera|ccx|gemera|nevera|battista|lykan|evija|one-77|vulcan|t\.50|21c|cien|trx/, "hyper"],
  [/mc12|essenza/, "lmroad"],
  [/\b(458|430|f?355|sf90|296)\b|\bnsx\b|bmw m1\b|ford gt\b|saleen|\bs7\b|\br8\b|mc20|eb110|mclaren|\b720s?\b|t\.33|vision gt|corvette r\b|mxr|alpha 5|\b8c\b|\bmr2\b/, "mid"],
  // GT cars with long bonnets
  [/corvette.*stingray.*(19[67]\d)|corvette sharknado|corvette.*19[67]\d/, "stingray"],
  [/250 gto|csx9000|daytona coupe/, "gto"],
  [/365 gtb/, "daytona365"],
  [/300 sl\b|mercedes-benz sl 300/, "classic", { gull: 1 }],
  [/e-type|db4|db5/, "classic"],
  [/240z|fairlady z.*19[67]\d|custom 240z|rotsun/, "z240"],
  [/viper|corvette|amg gt|\bslr\b|\bsls\b|\b550\b|\b599\b|\bf12|12 ?cilindri|\b456m?\b|vantage|vanquish|\blfa\b|supra|370z|nissan z\b|\bs2000\b|f-type|xjs|shamal|california|db1[12]|\bdbs\b|rc f|double shotz|continental|gt 63/, "gt"],
  [/mx-5|miata|elise|slk|\bsl\b|z[34]\b|boxster|s800/, "roadster"],
  // American
  [/superbird|daytona\b/, "aero"],
  [/camaro.*(20\d\d)|mustang.*(20[0-2]\d)|challenger.*(20\d\d)|shelby gt(350r?|500).*(20\d\d)/, "modmuscle"],
  [/camaro|mustang|challenger|javel|amx\b|nova|monte carlo|charger|barracuda|pontiac|shelby|chevelle/, "muscle"],
  // hatches, wagons, saloons, coupes
  [/yaris|civic|city\b|fiesta|golf|polo|honda e\b|clio|renault|sport rs|e-racer|abarth/, "hatch"],
  [/pt fast|pt cruiser/, "ptfast"],
  [/\brs ?6\b|\brs ?2\b|avant|wagon|estate|touring wagon/, "wagon"],
  [/m3\b|m5\b|s4\b|e 500|e500|s-class|sel\b|eqs|model s|tesla s\b|lucid|lancer|impreza|wrx|primera|prius|stinger|155|xe sv|a4\b|cla\b|celestiq|cts|a[68]\b|sedan|giulietta|cortina/, "sedan"],
  [/3\.0 csl|skyline.*(197\d)|corolla levin|rx-3|escort|635|giulia|2002 turbo|celica.*197/, "boxcoupe"],
  [/gr ?86|brz|skyline|gt-r|silvia|silva|180sx|e36|m2\b|m4\b|rs5|quattro|corolla|clk|sec\b|rx-7|celica|integra|intergra|\btt\b|coupe|bentley/, "coupe"],
  [/roadster|spider|spyder|cabrio/, "roadster"],
  [/mustang|ford|chevrolet|dodge|plymouth|pontiac/, "muscle"],
];

function look(c) {
  c = c || {};
  const brand = String(c.brand || "").trim(), model = String(c.model || "").trim(), spec = String(c.spec || "").trim();
  const name = `${brand} ${model} ${spec}`.toLowerCase().replace(/\s+/g, " ");
  const detail = String(c.detail || ""), dl = (detail + " " + (c.finish || "")).toLowerCase();
  const year = +c.year || 0;

  let body = "coupe", ex = {};
  const key = `${name} ${year || ""}`.trim();
  if (c.level === "f1" && !/type 49/.test(key)) body = year && year < 1968 ? "f1old" : "f1";
  else for (const [re, b, e] of RULES) if (re.test(key)) { body = b; ex = e || {}; break; }

  /* the real car behind the casting: proportions and signature parts from data/specs.js */
  const sp = SPECS.findIndex(r => r[0].test(key)), O = sp < 0 ? null : SPECS[sp][7] || {};
  if (sp >= 0 && SPECS[sp][1]) { body = SPECS[sp][1]; ex = {}; }
  if (O && O.look) ex = { ...ex, ...O.look };
  const L = { body, spec: sp, open: false, wing: "none", premium: isPremium(c), year, rimColor: null, two: null, twoMode: null,
    stripe: null, side: null, number: null, livery: null, accent: null, carbon: /carbon/.test(dl), ...ex };
  L.open = !!(ex.open || /roadster|spider|spyder|cabrio|speedster/.test(name) && !/reventon roadsterx/.test(name));
  if (body === "f1" || body === "f1old" || body === "trike") L.open = true;

  /* 911 by year */
  if (body === "rear911" && !L.era) {
    const y = year || 1985;
    L.era = y < 1974 ? "classic" : y < 1989 ? "g" : y < 1994 ? "964" : y < 1998 ? "993" : y < 2005 ? "996" : y < 2012 ? "997" : "992";
  }
  if (body === "rear911") {
    if (/gt3|gt2|gt1|rsr|rwb|lbw/.test(name)) L.wing = "gt";
    else if (/turbo/.test(name) && year < 1999) L.wing = "whale";
    else if (/rs 2\.7|ducktail/.test(name)) L.wing = "duck";
    if (/speedster|cabriol/.test(name)) L.open = true;
    if (/dakar|safari/.test(name)) L.lift = 1;
  }
  if (/fastback|javel|amx/.test(name)) L.fast = 1;
  if (/bugatti/.test(name)) L.horseshoe = 1;
  if (body === "evo" || L.rally) L.wing = L.wing === "none" ? "gt" : L.wing;
  if (body === "p914" && /safari/.test(name + dl)) L.lift = 1;
  if (/gt3|gt2|gte|gtr\b|rsr|lbwk|lbw|svj|\bacr\b|performante|senna|p1 gtr|nismo|super trofeo|\bcup\b|race|dtm|\bgt\/rs|corvette r\b|wrx|impreza|evo\b|zonda r|huayra r|ccx|agera|jesko|bolide|valkyrie|scv12|sian|veneno|fxx|gtd/.test(name + (/\brace\b/.test(dl) ? " race" : "")) && !L.open && L.wing === "none" && body !== "lmp" && body !== "f1" && body !== "f1old" && body !== "midclassic" && body !== "gt40") L.wing = "gt";
  if (/3\.0 csl|csl race/.test(name)) L.wing = "gt";
  if (body === "aero") L.wing = "tall";
  if (body === "lmp") { L.wing = "lmp"; L.fin = year >= 2010; }
  if (body === "f40") L.wing = "integrated";
  if (body === "testarossa" || body === "countach") L.wing = body === "countach" && /qv|5000/.test(name) ? "v" : "none";

  if (O && O.open !== undefined) L.open = !!O.open;
  if (O && O.wing) L.wing = O.wing;
  /* paint: recorded colour refined by words */
  const colName = String(c.color || "").toLowerCase();
  let color = BASE_COL[colName] || "#8E959C";
  const paintWords = dl.replace(new RegExp(COLRE + "(?=[^,;]*(stripe|stipe|accent|roof|wheel|graphic|wing|livery|vent|intake|number|roundel))", "g"), " ");
  const hit = SHADES.find(([w]) => new RegExp("\\b" + w + "\\b").test(paintWords));
  const fits = { red: /wine|burg|red|torino|sunset/, blue: /blue|midnight|navy|sea|teal|turq/, green: /green|lime|forest|sea|teal/,
    grey: /steel|stone|silver|grey|gray|tan/, orange: /orange|rust|sunset|tan/, gold: /gold|tan/, white: /(?!)/, black: /(?!)/ };
  if (hit && (!fits[colName] || fits[colName].test(hit[0]) || /pearlc|bubl|bubb/.test(hit[0]))) color = hit[1];
  else if (/pastel|\bsoft\b/.test(dl)) color = mix(color, "#E8E6DE", 0.42);
  else if (/\bdark\b|\bdeep\b/.test(paintWords)) color = mix(color, "#000000", 0.4);
  else if (/\bbright\b/.test(dl)) color = mix(color, colName === "yellow" ? "#FFE000" : colName === "green" ? "#2FD03A" : "#FF5A00", 0.3);
  if (/\bsoft\b|pastel/.test(dl) && hit) color = mix(color, "#EDEAE2", 0.3);
  if (/\bneon\b/.test(dl)) color = colName === "green" ? "#9BE01C" : mix(color, "#FFFF40", 0.25);
  let finish = /matte|matt\b/.test(dl) ? "matte" : /spectraflame/.test(dl) ? "spectra" : /chrome(?! wheel)/.test(dl) ? "chrome" :
    /pearl/.test(dl) ? "pearl" : /metal{1,2}ic/.test(dl) ? "metal" : ["Grey", "Gold", "Silver"].includes(c.color) ? "metal" : "gloss";

  /* markings */
  const mc = (re, d) => { const m = dl.match(re); return m ? MARK_COL[m[1]] : d; };
  if (/stripe|stipe/.test(dl)) {
    const col = mc(new RegExp(COLRE + "(?: and \\w+)?(?: side| racing| bonnet)? (?:stripe|stipe)"), lum(color) > 0.45 ? "#101113" : "#F4F3EE");
    if (/side stripe/.test(dl)) L.side = col;
    else L.stripe = { color: col, type: /(stripes|stipes)/.test(dl) ? "twin" : "single" };
  }
  if (/(black|white) (lower body and )?roof/.test(dl)) { L.two = MARK_COL[dl.match(/(black|white) (lower body and )?roof/)[1]]; L.twoMode = "roof"; }
  if (/black roof and accents|roof and accents/.test(dl)) L.accent = "#101113";
  if (/lower body/.test(dl)) L.lower = "#101113";
  if (/black rear wing/.test(dl)) L.blackWing = true;
  if (/black (hood|bonnet)/.test(dl)) { L.two = "#101113"; L.twoMode = "hood"; }
  if (/w\/ black\b/.test(dl)) { L.two = "#0C0D0F"; L.twoMode = "rear"; }
  if (/w\/ grey|w\/ gray/.test(dl)) { L.two = "#6F757B"; L.twoMode = "roof"; }
  if (/dark w\/ yellow/.test(dl)) L.accent = MARK_COL.yellow;
  const am = dl.match(new RegExp(COLRE + "(?: side)? accents?")) || dl.match(new RegExp("accents? \\(?" + COLRE)) || dl.match(new RegExp(COLRE + " & \\w+ accents"));
  if (am) L.accent = MARK_COL[am[1]];
  if (/gold wheels/.test(dl)) L.rimColor = "#C9A23A";
  if (/black wheels/.test(dl)) L.rimColor = "#15161A";
  const num = dl.match(/#\s?(\d{1,3})\b/) || dl.match(/number (\d{1,3})\b/) || dl.match(/\b(\d{2,3}) (?:racing number|racing roundel)/) || dl.match(/(?:white|red) (\d{1,3}) (?:racing )?number/);
  if (num) L.number = num[1];

  /* liveries: generic graphics only, never a real sponsor's name */
  const other = () => mc(new RegExp(COLRE + "[^,]*(?:livery|graphic|art)"), lum(color) > 0.5 ? "#C8161D" : "#F4F3EE");
  if (/gulf/.test(dl)) { if (/blue/.test(colName)) color = "#8FC7E8"; L.stripe = { color: "#F5751A", type: "single" }; finish = "gloss"; }
  else if (/flame/.test(dl)) L.livery = { type: "flames", color: lum(color) > 0.55 || /F6C500|EE6A12/i.test(color) ? "#C8161D" : "#F6B400" };
  else if (/police/.test(dl)) { color = "#0E0F11"; finish = "gloss"; L.two = "#F2F1EC"; L.twoMode = "doors"; L.lightbar = true; }
  else if (/shark mouth/.test(dl)) L.livery = { type: "shark", color: "#F4F3EE" };
  else if (/dotted/.test(dl)) L.livery = { type: "dots", color: "#0C0D0F" };
  else if (/bumble/.test(name)) { color = "#F6C500"; L.stripe = { color: "#101113", type: "twin" }; }
  else if (/livery|graphics|decal/.test(dl)) {
    const tri = /\bm livery|german livery/.test(dl) ? "m" : /rainbow/.test(dl) ? "rainbow" : /blue and red stripe/.test(dl) ? "m" : null;
    L.livery = tri ? { type: tri, color: "#fff" } : /yellow rally/.test(dl) ? { type: "band", color: "#F6C500" }
      : /gold/.test(dl) ? { type: "band", color: "#C69A2B" } : { type: "band", color: other() };
  }
  if (/back to (the )?future/.test(name + dl)) { color = "#A9AFB5"; finish = "metal"; }
  if (body === "delorean" && finish !== "matte") finish = "metal";
  if (L.carbon) L.two = L.two || "#17181B", L.twoMode = L.twoMode || "roof";
  L.color = color; L.finish = finish;
  L.rim = O && O.rim || rimFor(L, body, year);
  /* game copy: a spec line may fix paint, wheel and caliper colours from research on the real car */
  if (O && O.paint) { L.color = O.paint; L.finish = O.finish || finish; L.accent = null; }
  if (O && O.look && O.look.twoMode === "canopy") { L.twoMode = "canopy"; L.two = O.look.two; }
  if (O && O.rimColor) L.rimColor = O.rimColor;
  if (O && O.caliper) L.caliper = O.caliper;
  return L;
}

function isPremium(c) {
  if (typeof c.premium === "boolean") return c.premium;
  return !!c.premium && !/^(no|false|0)$/i.test(c.premium);
}
function rimFor(L, body, year) {
  if (body === "lmp" || body === "f1") return "turbofan";
  if (["classic", "gto", "cobra", "barchetta", "roadster"].includes(body) && year && year < 1968 || body === "f1old") return body === "f1old" ? "disc5" : "wire";
  if (["boxy", "pickup", "c10", "lm002"].includes(body)) return "steel";
  if (body === "bug" || body === "mini" && year < 1980) return "cap";
  if (year && year < 1980 || ["countach", "testarossa", "f40", "delorean"].includes(body)) return "five";
  if (["coupe", "boxcoupe", "sedan", "wagon", "hatch", "evo", "formal"].includes(body)) return "mesh";
  return L.premium ? "ten" : (L.wing === "gt" ? "ten" : "split");
}
const key = L => [L.body, L.spec, L.era, L.color, L.finish, L.two, L.twoMode, L.stripe && L.stripe.color + L.stripe.type, L.side, L.number,
  L.livery && L.livery.type + L.livery.color, L.rim, L.rimColor, L.wing, +!!L.open, +!!L.premium, L.accent, +!!L.carbon, +!!L.lift,
  +!!L.fin, +!!L.twoDoor, +!!L.rally, +!!L.fast, +!!L.horseshoe, +!!L.lower, +!!L.blackWing, +!!L.lightbar, +!!L.gull, +!!L.soft, +!!L.low, +!!L.fastback, +!!L.gtr, +!!L.panamera, +!!L.carreraGT, +!!L.boxyNose].join("|");

/* ───────────────────────── 3. bodies ─────────────────────────
   Metres. x runs from the nose (0) to the tail (L). belt = shoulder line at the body side, deck = centreline of
   bonnet/boot (defaults to belt+.04), roof = centreline of the cabin. ws / rs = x range of windscreen and rear
   screen, side = side glass, bp = B pillar, door = shut lines, roofW = half width of the roof. */
function B(o) {
  return Object.assign({ floor: 0.16, foot: 0.82, fa: 0.3, roofW: 0.56, lamp: "round", tail: "bar", grille: "none", arch: 2,
    flare: 0.02, nose: 0.66, tailW: 0.8, nr: 0.55, tr: 0.4, pn: 2.4, pt: 3, waist: 0.025, haunch: 0, side: null, bp: null }, o);
}
const BODIES = {
  /* game copy: the five race cars (nose, tail and wing come from section 5b) */
  one1_g: () => B({ game: "one1", L: 4.5, W: 2.06, ax: [0.93, 3.592], r: 0.35, floor: 0.12, rearTyre: 1.25, tailUp: 0.29, cornerUp: 0.12, tailBend: 0.17, tailLean: -0.06, noseBend: 0.10, noseLean: 0.5,
    belt: P("0,.43 .3,.63 .93,.87 1.7,.78 2.5,.80 3.55,.97 4.15,.925 4.5,.885"), deck: P("0,.42 .3,.53 .95,.68 1.4,.76 2.6,.84 3.4,.90 4.1,.91 4.5,.885"),
    roof: P("1.12,.71 1.9,1.10 2.35,1.15 2.85,1.10 3.5,.95 3.95,.912"), roofW: 0.42, foot: 0.70, ws: [1.12, 1.9], rs: [2.95, 3.35], side: [1.42, 2.75], door: [1.55, 2.7],
    lamp: "none", tail: "none", haunch: 0.05, fa: 0.5, nose: 0.74, nr: 0.75, pn: 2.1, tailW: 0.90, tr: 0.55, pt: 2.4, waist: 0.06, flare: 0.03, exh: 0 }),
  sv_g: () => B({ game: "sv", L: 4.705, W: 2.058, ax: [1.05, 3.715], r: 0.345, floor: 0.12, rearTyre: 1.25, tailUp: 0.28, cornerUp: 0.12, tailBend: 0.15, tailLean: -0.12, noseBend: 0.16, noseLean: 0.7, angular: 1,
    belt: P("0,.42,1 1.05,.85,1 2.3,.84,1 3.7,.97,1 4.705,.925"), deck: P("0,.41,1 1.15,.71,1 2.9,.90,1 3.8,.97,1 4.705,.935"),
    roof: P("1.12,.705,1 2.12,1.11,1 2.7,1.135,1 4.2,.957"), roofW: 0.47, foot: 0.74, ws: [1.12, 2.12], rs: [3.3, 3.31], side: [1.5, 2.85], door: [1.6, 2.75],
    lamp: "none", tail: "none", arch: 2.6, haunch: 0.03, nose: 0.76, pn: 1.8, nr: 0.7, tailW: 0.92, tr: 0.45, flare: 0.022, fa: 0.6, waist: 0.02, exh: 0 }),
  amg_g: () => B({ game: "amg", L: 4.728, W: 1.984, ax: [0.94, 3.64], r: 0.355, floor: 0.13, rearTyre: 1.15, tailUp: 0.22, cornerUp: 0.14, tailBend: 0.20, tailLean: -0.10, noseBend: 0.20, noseLean: 0.22,
    belt: P("0,.62 .15,.72 .5,.84 .94,.92 1.8,.90 2.7,.92 3.64,1.01 4.3,.95 4.728,.875"), deck: P("0,.645 .15,.75 .5,.86 1.0,.94 1.7,.985 3.2,1.0 3.9,1.0 4.4,.955 4.728,.90"),
    roof: P("1.68,.985 2.38,1.29 2.8,1.354 3.3,1.29 3.95,1.10 4.5,.945"), roofW: 0.50, foot: 0.76, ws: [1.68, 2.38], rs: [3.2, 4.2], side: [1.95, 3.35], door: [1.85, 3.0],
    lamp: "none", tail: "none", haunch: 0.055, fa: 0.35, nose: 0.80, pn: 2.3, nr: 0.6, tailW: 0.88, tr: 0.65, pt: 2.3, waist: 0.05, flare: 0.025, exh: 0 }),
  p1_g: () => B({ game: "p1", L: 4.64, W: 2.0, ax: [0.96, 3.63], r: 0.35, floor: 0.11, rearTyre: 1.25, tailUp: 0.31, cornerUp: 0.12, tailBend: 0.20, tailLean: -0.10, noseBend: 0.14, noseLean: 0.55,
    belt: P("0,.41 .3,.60 .96,.87 1.75,.74 2.6,.78 3.6,.98 4.25,.92 4.64,.865"), deck: P("0,.40 .3,.50 1.0,.65 1.5,.74 2.8,.82 3.6,.90 4.2,.89 4.64,.875"),
    roof: P("1.05,.665 1.95,1.10 2.4,1.138 3.0,1.07 3.7,.93 4.2,.892"), roofW: 0.38, foot: 0.62, ws: [1.05, 1.95], rs: [3.0, 3.3], side: [1.4, 2.8], door: [1.55, 2.75],
    lamp: "none", tail: "none", haunch: 0.06, fa: 0.5, nose: 0.75, nr: 0.75, pn: 2.1, tailW: 0.90, tr: 0.6, pt: 2.3, waist: 0.08, flare: 0.03, exh: 0 }),
  rs_g: () => B({ game: "rs", L: 4.572, W: 1.96, ax: [1.01, 3.467], r: 0.35, floor: 0.12, rearTyre: 1.2, tailUp: 0.21, cornerUp: 0.13, tailBend: 0.24, tailLean: -0.16, noseBend: 0.20, noseLean: 0.35,
    belt: P("0,.54 .2,.69 .95,.90 1.7,.86 2.5,.89 3.4,.99 4.1,.89 4.572,.76"), deck: P("0,.54 .3,.655 1.0,.79 1.5,.91 2.9,.95 3.6,.95 4.2,.86 4.572,.765"),
    roof: P("1.45,.90 2.1,1.24 2.5,1.322 3.0,1.25 3.65,1.03 4.2,.865"), roofW: 0.50, foot: 0.78, ws: [1.45, 2.1], rs: [2.95, 3.6], side: [1.75, 3.25], door: [1.7, 2.8],
    lamp: "none", tail: "none", haunch: 0.055, fa: 0.4, nose: 0.76, pn: 2.3, nr: 0.7, tailW: 0.86, tr: 0.75, pt: 2.2, waist: 0.05, flare: 0.03, exh: 0 }),
  wedge: () => B({ L: 4.7, W: 2.04, ax: [0.98, 3.72], r: 0.33, floor: 0.12,
    belt: P("0,.46,1 1.0,.80,1 2.9,.85,1 3.7,.96,1 4.7,.90"), deck: P("0,.38,1 1.4,.79,1 2.8,.83,1 3.5,.97,1 4.7,.92"),
    roof: P("1.4,.79,1 2.35,1.14,1 2.95,1.14,1 4.3,.95"), roofW: 0.5, ws: [1.4, 2.35], rs: [3.1, 3.9], side: [1.8, 3.1], door: [1.75, 2.95],
    lamp: "slim", tail: "slim", sideIntake: 1, frontIntake: 1, haunch: 0.03, nose: 0.58, pn: 1.7, nr: 0.7, flare: 0.012, fa: 0.6, diffuser: 1, splitter: 1, arch: 3, angular: 1, waist: 0.02 }),
  countach: () => B({ L: 4.45, W: 2.0, ax: [0.92, 3.42], r: 0.35, floor: 0.14,
    belt: P("0,.50 1.25,.83,1 2.6,.86 3.0,.95 4.45,.95"), deck: P("0,.48 1.25,.80,1 3.0,.88 3.6,.96 4.45,.95"),
    roof: P("1.25,.80,1 2.25,1.15,1 2.95,1.16,1 3.65,.96"), roofW: 0.56, ws: [1.25, 2.25], rs: [2.98, 3.5], side: [1.75, 2.85], door: [1.6, 2.75],
    arch: 3.2, lamp: "popup", tail: "square", angular: 1, sideIntake: 2, boxIntakes: 1, nose: 0.82, tailW: 0.9, nr: 0.3, pn: 4, flare: 0.04, waist: 0.01, diffuser: 1 }),
  f40: () => B({ L: 4.45, W: 2.0, ax: [0.98, 3.42], r: 0.35, floor: 0.13,
    belt: P("0,.40 .3,.56 1,.77 1.9,.78 3,.90 4.2,.90,1 4.45,.88"), deck: P("0,.40 .3,.52 1.4,.70 2.6,.84 4.45,.88"),
    roof: P("1.4,.71 2.3,1.13 2.75,1.15 3.3,1.05 4.15,.91"), roofW: 0.5, ws: [1.4, 2.3], rs: [3.0, 3.95], side: [1.85, 3.0], door: [1.8, 2.9],
    lamp: "popup", tail: "round2", sideIntake: 1, frontIntake: 1, haunch: 0.04, nose: 0.66, fa: 0.5, flare: 0.035, diffuser: 1 }),
  testarossa: () => B({ L: 4.5, W: 2.0, ax: [0.98, 3.5], r: 0.34, floor: 0.14,
    belt: P("0,.40 .2,.56 1.1,.74 1.9,.80 2.8,.88 3.5,.95 4.5,.93"), deck: P("0,.42 .3,.57 1.4,.75 2.8,.90 4.5,.93"),
    roof: P("1.4,.76 2.2,1.11 2.75,1.14 3.25,1.05 3.6,.93"), roofW: 0.54, ws: [1.4, 2.2], rs: [2.95, 3.5], side: [1.8, 2.95], door: [1.75, 2.8],
    lamp: "popup", tail: "bar", strakes: 1, haunch: 0.07, nose: 0.74, tailW: 0.94, pn: 3, flare: 0.025 }),
  stratos: () => B({ L: 3.75, W: 1.85, ax: [0.7, 2.9], r: 0.33,
    belt: P("0,.40 .25,.58 .7,.74 1.3,.76 2,.82 2.9,.98 3.75,.92"), deck: P("0,.42 .4,.58 1.05,.72 2,.84 2.9,.95 3.75,.94"),
    roof: P("1.0,.73 1.65,1.09 2.1,1.12 2.75,1.05 3.3,.96"), roofW: 0.56, ws: [1.0, 1.65], rs: [2.5, 3.1], side: [1.3, 2.35], door: [1.3, 2.35],
    lamp: "popup", tail: "round2", nose: 0.6, haunch: 0.05, flare: 0.04, spoiler: 1 }),
  delorean: () => B({ L: 4.3, W: 1.9, ax: [0.85, 3.25], r: 0.33,
    belt: P("0,.55 .15,.68 1.3,.83,1 3.0,.90 4.3,.92"), deck: P("0,.57 .2,.70 1.3,.84,1 3.3,.96 4.3,.94"),
    roof: P("1.3,.84,1 2.15,1.20,1 2.9,1.21,1 4.0,.96"), roofW: 0.56, ws: [1.3, 2.15], rs: [3.0, 3.8], side: [1.65, 2.85], door: [1.6, 2.8],
    lamp: "square", tail: "square", blackBumper: 1, arch: 2.6, nose: 0.88, tailW: 0.94, nr: 0.22, pn: 4, waist: 0, flare: 0.01, grille: "slot" }),
  mid: () => B({ L: 4.55, W: 1.96, ax: [0.95, 3.6], r: 0.35, floor: 0.14,
    belt: P("0,.40 .25,.62 .95,.80 1.7,.80 2.8,.86 3.5,.96 4.2,.93 4.55,.80"), deck: P("0,.40 .25,.53 1.3,.74 2.8,.88 3.6,.94 4.2,.92 4.55,.82"),
    roof: P("1.25,.73 2.2,1.15 2.65,1.19 3.3,1.09 4.15,.93"), roofW: 0.5, ws: [1.25, 2.2], rs: [3.05, 3.95], side: [1.7, 3.1], door: [1.7, 2.9],
    lamp: "slim", tail: "slim", sideIntake: 1, frontIntake: 1, haunch: 0.035, fa: 0.5, diffuser: 1 }),
  hyper: () => B({ L: 4.6, W: 2.03, ax: [1.02, 3.68], r: 0.36, floor: 0.13,
    belt: P("0,.36 .3,.62 1.05,.84 1.8,.78 2.8,.84 3.7,1.0 4.45,.88 4.6,.78"), deck: P("0,.36 .3,.48 1.3,.70 2.4,.80 3.5,.92 4.2,.88 4.6,.76"),
    roof: P("1.15,.67 2.1,1.13 2.55,1.18 3.3,1.07 4.3,.89"), roofW: 0.46, foot: 0.74, ws: [1.15, 2.1], rs: [3.1, 4.0], side: [1.6, 3.1], door: [1.65, 2.85],
    lamp: "slim", tail: "bar", sideIntake: 1, frontIntake: 1, haunch: 0.05, fa: 0.55, nose: 0.55, pn: 2.1, waist: 0.05, flare: 0.03, diffuser: 1 }),
  lmroad: () => B({ L: 5.0, W: 2.06, ax: [1.2, 3.95], r: 0.36, floor: 0.12,
    belt: P("0,.30 .4,.55 1.2,.85 2,.66 2.9,.72 3.95,.97 5,.90"), deck: P("0,.30 .5,.42 1.6,.62 2.9,.80 3.8,.86 5,.82"),
    roof: P("1.55,.62 2.4,1.11 2.85,1.15 3.6,1.02 4.5,.85"), roofW: 0.42, foot: 0.62, ws: [1.55, 2.4], rs: [3.3, 4.2], side: [1.95, 3.35], door: [2.0, 3.1],
    lamp: "slim", tail: "round2", sideIntake: 1, frontIntake: 1, fa: 0.55, haunch: 0.03, waist: 0.07, nose: 0.6, diffuser: 1, roofScoop: 1 }),
  miura: () => B({ L: 4.4, W: 1.86, ax: [0.95, 3.45], r: 0.34, floor: 0.14,
    belt: P("0,.36 .3,.58 .95,.79 1.7,.74 2.8,.82 3.5,.92 4.4,.82"), deck: P("0,.36 .3,.48 1.4,.70 2.8,.86 4.4,.84"),
    roof: P("1.35,.70 2.15,1.07 2.6,1.10 3.2,1.0 4.2,.86"), roofW: 0.48, ws: [1.35, 2.15], rs: [2.9, 3.9], side: [1.75, 3.0], door: [1.7, 2.8],
    lamp: "round911", tail: "round2", sideIntake: 1, fa: 0.5, haunch: 0.04, nose: 0.55, pn: 2, louvres: 1, grille: "mouth" }),
  midclassic: L => B({ L: 4.2, W: 1.85, ax: [0.9, 3.2], r: 0.34, floor: 0.12,
    belt: P("0,.28 .3,.52 .9,.82 1.7,.60 2.4,.64 3.2,.90 3.8,.84 4.2,.66"), deck: P("0,.28 .3,.38 1.4,.54 2.6,.74 3.4,.76 4.2,.66"),
    roof: P("1.2,.50 1.9," + (L.low ? "1.0" : "1.04") + " 2.3,1.06 2.9,.95 3.7,.75"), roofW: 0.4, foot: 0.6, ws: [1.2, 1.9], rs: [2.6, 3.4], side: [1.6, 2.7], door: [1.6, 2.5],
    lamp: "round911", tail: "round2", fa: 0.55, nose: 0.52, pn: 2, waist: 0.05, grille: "mouth", race: 1 }),
  gt40: () => B({ L: 4.2, W: 1.86, ax: [0.92, 3.3], r: 0.34, floor: 0.12,
    belt: P("0,.34 .25,.56 .9,.76 1.7,.70 2.5,.74 3.3,.88 4.1,.86 4.2,.84"), deck: P("0,.34 .3,.42 1.3,.64 2.5,.82 4.2,.86"),
    roof: P("1.2,.62 2.0,1.02 2.45,1.05 3.0,1.0 3.45,.86"), roofW: 0.46, foot: 0.74, ws: [1.2, 2.0], rs: [2.95, 3.35], side: [1.55, 2.9], door: [1.5, 2.6],
    lamp: "lens", tail: "round2", sideIntake: 1, fa: 0.5, nose: 0.68, pn: 2.6, grille: "mouth", race: 1 }),
  lmp: L => B({ L: 4.75, W: 2.0, ax: [1.0, 3.75], r: 0.35, floor: 0.11,
    belt: L.gtr ? P("0,.30 .4,.60 1,.82 2,.68 3,.72 3.75,.92 4.75,.84") : P("0,.22 .3,.46 1,.80 1.75,.60 2.6,.64 3.75,.90 4.6,.82 4.75,.70"),
    deck: P("0,.22 .3,.28 1.3,.46 2.6,.60 3.6,.70 4.75,.66"),
    roof: P("1.45,.49 2.15,1.0 2.55,1.05 3.15,.94 4.1,.70"), roofW: 0.34, foot: 0.47, ws: [1.45, 2.15], rs: [2.95, 3.3], side: [1.8, 2.9], door: null,
    lamp: "lmp", tail: "slim", fa: 0.45, nose: 0.82, tailW: 0.92, pn: 3, waist: 0.07, sideIntake: 1, splitter: 1, diffuser: 1, flare: 0.015, race: 1 }),
  stingray: () => B({ L: 4.45, W: 1.85, ax: [0.98, 3.45], r: 0.34,
    belt: P("0,.42 .25,.64 1.0,.87 1.8,.80 2.6,.80 3.45,.96 4.1,.88 4.45,.82"), deck: P("0,.42 .25,.56 1.0,.76 2.0,.84 3.0,.87 4.45,.84"),
    roof: P("1.95,.84 2.55,1.20 2.95,1.23 3.4,1.14 4.1,.90"), roofW: 0.52, ws: [1.95, 2.55], rs: [3.15, 3.95], side: [2.3, 3.15], door: [2.2, 3.1],
    lamp: "popup", tail: "round4", haunch: 0.06, waist: 0.07, fa: 0.55, chrome: 1, scoop: 0.035, sidegill: 1, nose: 0.6 }),
  gt: () => B({ L: 4.6, W: 1.94, ax: [0.94, 3.62], r: 0.35, floor: 0.14,
    belt: P("0,.46 .2,.66 .9,.83 1.9,.86 3.0,.91 3.7,.98 4.4,.94 4.6,.84"), deck: P("0,.46 .2,.63 1.0,.83 1.9,.93 3.0,.96 3.8,1.0 4.4,.97 4.6,.86"),
    roof: P("1.9,.93 2.65,1.24 3.05,1.27 3.55,1.18 4.2,.98"), roofW: 0.54, ws: [1.9, 2.65], rs: [3.25, 4.05], side: [2.3, 3.4], door: [2.15, 3.2],
    lamp: "swept", tail: "slim", grille: "oval", haunch: 0.035, diffuser: 1 }),
  gto: () => B({ L: 4.4, W: 1.7, ax: [0.88, 3.28], r: 0.33,
    belt: P("0,.46 .2,.64 .9,.82 1.8,.82 2.6,.84 3.3,.92 4.0,.86 4.4,.82"), deck: P("0,.46 .2,.60 1.0,.77 1.9,.87 4.0,.86 4.4,.84"),
    roof: P("1.95,.88 2.5,1.20 2.85,1.23 3.4,1.13 4.15,.88"), roofW: 0.48, ws: [1.95, 2.5], rs: [3.15, 3.95], side: [2.3, 3.25], door: [2.2, 3.0],
    lamp: "lens", tail: "round2", grille: "mouth", gills: 3, haunch: 0.05, waist: 0.05, nose: 0.5, pn: 2, chrome: 1, fa: 0.5, kamm: 1 }),
  daytona365: () => B({ L: 4.45, W: 1.78, ax: [0.9, 3.35], r: 0.33,
    belt: P("0,.54 .2,.66 1,.77 1.9,.84 3,.90 3.6,.92 4.45,.86"), deck: P("0,.56 .3,.70 1.2,.83 2.0,.89 3.6,.95 4.45,.88"),
    roof: P("1.95,.89 2.6,1.20 2.95,1.23 3.5,1.14 4.25,.93"), roofW: 0.54, ws: [1.95, 2.6], rs: [3.2, 4.1], side: [2.3, 3.5], bp: 3.1, door: [2.2, 3.1],
    lamp: "lensbar", tail: "round4", nose: 0.8, nr: 0.3, pn: 3, chrome: 1, grille: "slot" }),
  classic: () => B({ L: 4.4, W: 1.68, ax: [0.85, 3.3], r: 0.33, floor: 0.18,
    belt: P("0,.50 .2,.68 .9,.80 1.9,.84 2.9,.90 3.6,.88 4.2,.74 4.4,.62"), deck: P("0,.50 .25,.66 1.0,.85 1.9,.92 3.3,.92 4.0,.86 4.4,.66"),
    roof: P("1.95,.92 2.4,1.22 2.75,1.26 3.25,1.17 3.9,.89"), roofW: 0.48, ws: [1.95, 2.4], rs: [3.0, 3.75], side: [2.25, 3.2], door: [2.2, 3.1],
    lamp: "lens", tail: "round2", grille: "oval", chrome: 1, nose: 0.46, pn: 2, tailW: 0.6, tr: 0.8, pt: 2.2, haunch: 0.04, waist: 0.04, fa: 0.5 }),
  z240: () => B({ L: 4.15, W: 1.72, ax: [0.82, 3.1], r: 0.32,
    belt: P("0,.50 .15,.66 .9,.80 1.9,.84 3.0,.93 4.0,.90 4.15,.84"), deck: P("0,.52 .2,.66 1.0,.82 1.8,.88 3.0,.95 4.15,.88"),
    roof: P("1.75,.89 2.35,1.23 2.7,1.26 3.2,1.18 4.05,.92"), roofW: 0.53, ws: [1.75, 2.35], rs: [3.1, 3.95], side: [2.1, 3.35], bp: 3.0, door: [2.0, 2.95],
    lamp: "lens", tail: "square", grille: "slot", nose: 0.62, scoop: 0.025, haunch: 0.02, fa: 0.45, chrome: 1 }),
  rear911: L => {
    const e = L.era, old = e === "classic" || e === "g", modern = e === "997" || e === "992" || e === "996";
    const b = B({ L: 4.4, W: old ? 1.8 : 1.9, ax: [0.93, 3.33], r: 0.34, floor: 0.15,
      belt: P("0,.44 .22,.66 .8,.83 1.4,.82 2.5,.90 3.3,.97 4.05,.86 4.4,.68"), deck: P("0,.44 .22,.55 .8,.69 1.4,.80 2.5,.94 3.3,1.0 4.05,.84 4.4,.66"),
      roof: P("1.35,.79 2.0,1.24 2.45,1.31 3.05,1.23 3.95,.89"), roofW: 0.54, ws: [1.35, 2.0], rs: [3.0, 3.85], side: [1.72, 3.3], bp: 2.78, door: [1.65, 2.75],
      lamp: "round911", tail: "bar", fa: 0.5, nose: 0.6, pn: 2.2, tailW: 0.78, tr: 0.55, pt: 2.4, haunch: old ? 0.055 : 0.07, waist: 0.035,
      flare: L.wing === "whale" ? 0.045 : 0.025, engineGrille: 1 });
    if (e === "g") { b.blackBumper = 1; b.tail = "bar"; }
    if (e === "classic") { b.chrome = 1; b.tail = "round2"; }
    if (modern) { b.lamp = e === "996" ? "egg" : "oval911"; b.frontIntake = 1; b.diffuser = 1; b.nose = 0.66; }
    if (e === "992") { b.tail = "bar"; b.flare = 0.03; }
    if (e === "959") { b.lamp = "oval911"; b.frontIntake = 1; b.sideIntake = 1; b.haunch = 0.08; L.wing = "loop"; }
    return b;
  },
  p356: () => B({ L: 4.0, W: 1.68, ax: [0.82, 3.0], r: 0.33, floor: 0.18,
    belt: P("0,.48 .25,.68 .8,.80 1.4,.82 2.4,.86 3.0,.88 3.6,.74 4.0,.52"), deck: P("0,.48 .3,.62 1.0,.76 1.4,.85 3.0,.90 3.5,.80 4.0,.54"),
    roof: P("1.3,.84 1.75,1.24 2.25,1.34 2.8,1.20 3.55,.79"), roofW: 0.48, ws: [1.3, 1.75], rs: [2.75, 3.3], side: [1.6, 2.95], bp: 2.45, door: [1.5, 2.45],
    lamp: "round911", tail: "round2", fa: 0.55, nose: 0.52, pn: 2, tailW: 0.55, tr: 0.9, pt: 2, haunch: 0.02, chrome: 1, engineGrille: 1 }),
  cayman: () => B({ L: 4.4, W: 1.88, ax: [0.9, 3.38], r: 0.35, floor: 0.14,
    belt: P("0,.42 .22,.64 .85,.82 1.5,.80 2.5,.88 3.4,.97 4.1,.90 4.4,.76"), deck: P("0,.42 .22,.55 .9,.70 1.5,.79 3.3,.98 4.1,.90 4.4,.76"),
    roof: P("1.35,.79 2.1,1.21 2.55,1.25 3.2,1.14 3.9,.94"), roofW: 0.52, ws: [1.35, 2.1], rs: [3.05, 3.75], side: [1.75, 3.15], door: [1.7, 2.8],
    lamp: "oval911", tail: "bar", sideIntake: 1, frontIntake: 1, fa: 0.5, nose: 0.62, haunch: 0.05, diffuser: 1 }),
  p914: () => B({ L: 4.0, W: 1.7, ax: [0.8, 3.0], r: 0.33,
    belt: P("0,.46 .2,.64 1.3,.76,1 2.8,.82 4.0,.82"), roof: P("1.3,.79 1.85,1.17,1 2.75,1.18,1 2.95,.83"), roofW: 0.54,
    ws: [1.3, 1.85], rs: [2.75, 2.95], side: [1.6, 2.55], door: [1.55, 2.5], lamp: "popup", tail: "square", blackBumper: 1, nose: 0.8, pn: 3.5 }),
  muscle: L => B({ L: 4.75, W: 1.9, ax: [0.95, 3.68], r: 0.35,
    belt: P("0,.66 .08,.82 .9,.89 1.9,.92 3.0,.92 3.55,1.02 4.6,.98 4.75,.88"), deck: P("0,.70 .12,.88 .9,.93 1.9,.97 3.6,.99 4.6,1.0 4.75,.90"),
    roof: L.fast ? P("1.95,.97 2.5,1.31 2.95,1.34 3.6,1.24 4.55,1.02") : P("1.95,.97 2.5,1.31 2.95,1.34 3.45,1.27 4.2,1.01"), roofW: 0.56, ws: [1.95, 2.5], rs: L.fast ? [3.5, 4.45] : [3.4, 4.1], side: [2.3, 3.5], door: [2.2, 3.35],
    lamp: "round4", tail: "square3", grille: "full", chrome: 1, scoop: 0.075, nose: 0.9, tailW: 0.9, nr: 0.22, pn: 4, haunch: 0.035, fa: 0.3 }),
  modmuscle: () => B({ L: 4.8, W: 1.96, ax: [0.98, 3.7], r: 0.36, floor: 0.14,
    belt: P("0,.56 .15,.76 .9,.88 1.9,.93 3.0,.98 3.6,1.05 4.6,1.02 4.8,.86"), deck: P("0,.58 .15,.74 .9,.88 1.9,.98 3.6,1.05 4.6,1.04 4.8,.88"),
    roof: P("1.9,.97 2.6,1.32 3.0,1.35 3.5,1.27 4.35,1.05"), roofW: 0.55, ws: [1.9, 2.6], rs: [3.4, 4.2], side: [2.3, 3.5], door: [2.2, 3.35],
    lamp: "slim", tail: "square3", grille: "full", scoop: 0.05, nose: 0.84, tailW: 0.88, nr: 0.3, pn: 3.4, haunch: 0.045, flare: 0.028, diffuser: 1 }),
  aero: () => B({ L: 5.3, W: 1.94, ax: [1.32, 4.18], r: 0.36,
    belt: P("0,.36 .5,.58 1.3,.84 2.3,.93 3.4,.93 4.0,1.02 5.1,.98 5.3,.86"), deck: P("0,.36 .5,.56 1.3,.82 2.3,.97 4.0,1.0 5.1,1.0 5.3,.88"),
    roof: P("2.35,.97 2.9,1.30 3.4,1.33 3.9,1.26 4.55,1.01"), roofW: 0.55, ws: [2.35, 2.9], rs: [3.85, 4.45], side: [2.7, 3.9], door: [2.6, 3.75],
    lamp: "popup", tail: "square3", nose: 0.28, pn: 1.5, nr: 1.4, tailW: 0.9, fa: 0.3, scoop: 0.03, race: 1 }),
  coupe: () => B({ L: 4.5, W: 1.82, ax: [0.88, 3.48], r: 0.33,
    belt: P("0,.54 .15,.74 .9,.85 1.6,.89 3.0,.95 3.7,.99 4.35,.98 4.5,.84"), deck: P("0,.56 .15,.72 .9,.86 1.6,.95 3.7,1.01 4.35,1.01 4.5,.86"),
    roof: P("1.55,.94 2.25,1.31 2.75,1.35 3.2,1.29 3.9,1.0"), roofW: 0.56, ws: [1.55, 2.25], rs: [3.15, 3.8], side: [1.95, 3.3], bp: 2.85, door: [1.8, 2.85],
    lamp: "swept", tail: "slim", grille: "slot", nose: 0.76, pn: 2.8, fa: 0.35, haunch: 0.02 }),
  boxcoupe: () => B({ L: 4.3, W: 1.75, ax: [0.85, 3.32], r: 0.32,
    belt: P("0,.66 .08,.80 1.3,.89 3.2,.93 4.2,.94 4.3,.82"), deck: P("0,.68 .1,.82 1.3,.92 3.6,.97 4.3,.90"),
    roof: P("1.4,.92 1.95,1.33 2.5,1.36 3.0,1.31 3.6,.97"), roofW: 0.57, ws: [1.4, 1.95], rs: [3.0, 3.5], side: [1.75, 3.05], bp: 2.6, door: [1.6, 2.6],
    lamp: "round4", tail: "square", grille: "full", chrome: 1, nose: 0.9, tailW: 0.9, nr: 0.22, pn: 4, fa: 0.25 }),
  gtr: () => B({ L: 4.65, W: 1.94, ax: [0.95, 3.6], r: 0.35, floor: 0.14,
    belt: P("0,.60 .12,.78 .9,.88 1.7,.93 3.3,1.0 3.6,1.06,1 4.55,1.06 4.65,.92"), deck: P("0,.62 .15,.76 1.0,.88 1.8,.97 3.6,1.04 4.55,1.08 4.65,.94"),
    roof: P("1.65,.96,1 2.35,1.35,1 3.15,1.36,1 4.0,1.06"), roofW: 0.56, ws: [1.65, 2.35], rs: [3.2, 3.95], side: [2.05, 3.5], door: [1.9, 3.05],
    lamp: "swept", tail: "round4", grille: "full", nose: 0.84, tailW: 0.93, nr: 0.3, pn: 3.6, pt: 5, haunch: 0.035, diffuser: 1, arch: 2.4, fa: 0.3 }),
  evo: () => B({ L: 4.5, W: 1.82, ax: [0.86, 3.46], r: 0.33,
    belt: P("0,.62 .1,.80 .9,.89 1.4,.92 3.4,.99 3.7,1.04 4.4,1.04 4.5,.88"), deck: P("0,.64 .12,.78 1.4,.96 3.7,1.07 4.4,1.07 4.5,.9"),
    roof: P("1.4,.94,1 1.95,1.42,1 3.2,1.41,1 3.75,1.06"), roofW: 0.62, ws: [1.4, 1.95], rs: [3.25, 3.7], side: [1.72, 3.5], bp: 2.55, door: [1.62, 2.55], door2: 3.4,
    lamp: "slim", tail: "square", grille: "full", nose: 0.86, tailW: 0.93, nr: 0.25, pn: 4, pt: 5, fa: 0.25, splitter: 1 }),
  formal: L => B({ L: 5.05, W: 1.86, ax: [0.95, 3.95], r: 0.34,
    belt: P("0,.72 .08,.86 1.5,.95 3.9,1.0 5.0,.99 5.05,.86"), deck: P("0,.74 .1,.88 1.5,.98 4.0,1.04 5.0,1.02 5.05,.88"),
    roof: P("1.65,.98,1 2.2,1.46,1 3.5,1.45,1 3.98,1.04"), roofW: 0.62, ws: [1.65, 2.2], rs: [3.55, 3.93], side: [1.98, L.twoDoor ? 3.55 : 3.75], bp: L.twoDoor ? 3.0 : 2.82,
    door: L.twoDoor ? [1.9, 3.15] : [1.9, 2.82], door2: L.twoDoor ? 0 : 3.65,
    lamp: "square", tail: "square", grille: "full", chrome: 1, nose: 0.9, tailW: 0.92, nr: 0.22, tr: 0.25, pn: 4.5, pt: 5, fa: 0.2, waist: 0.01 }),
  sedan: L => B({ L: 4.8, W: 1.87, ax: [0.9, 3.75], r: 0.34,
    belt: P("0,.56 .12,.76 .95,.89 1.5,.93 3.4,.99 4.0,1.02 4.65,1.0 4.8,.84"), deck: P("0,.58 .12,.74 .95,.89 1.5,.98 4.0,1.05 4.65,1.04 4.8,.86"),
    roof: L.fastback ? P("1.5,.97 2.3,1.37 2.9,1.40 3.5,1.33 4.55,1.04") : P("1.45,.96 2.15,1.40 2.8,1.44 3.45,1.38 4.1,1.04"),
    roofW: 0.57, ws: [1.45, 2.2], rs: L.fastback ? [3.4, 4.4] : [3.4, 4.05], side: [1.85, 3.75], bp: 2.75, door: [1.75, 2.75], door2: 3.7,
    lamp: "swept", tail: "slim", grille: "slot", nose: 0.74, pn: 2.8, haunch: 0.015 }),
  wagon: L => B({ L: 4.85, W: 1.92, ax: [0.92, 3.8], r: 0.35,
    belt: P("0,.56 .12,.77 .95,.90 1.5,.94 3.4,.99 4.7,1.0 4.85,.86"), deck: P("0,.58 .12,.75 .95,.90 1.5,.98 4.7,1.02 4.85,.88"),
    roof: L.panamera ? P("1.5,.97 2.3,1.38 3.1,1.40 4.1,1.31 4.75,1.02") : P("1.5,.97 2.2,1.42 3.0,1.46 4.25,1.40 4.75,1.02"),
    roofW: 0.6, ws: [1.5, 2.2], rs: [4.3, 4.72], side: [1.9, 4.25], bp: 2.85, door: [1.8, 2.85], door2: 3.75,
    lamp: "swept", tail: "slim", grille: "slot", nose: 0.74, tailW: 0.9, pn: 2.8, roofRails: 1 }),
  hatch: () => B({ L: 3.95, W: 1.78, ax: [0.74, 3.15], r: 0.32,
    belt: P("0,.56 .1,.76 .8,.88 1.15,.92 3.0,1.0 3.75,1.03 3.95,.86"), deck: P("0,.58 .1,.74 .8,.90 1.15,.97 3.75,1.06 3.95,.88"),
    roof: P("1.05,.95 1.75,1.40 2.35,1.45 3.2,1.40 3.85,1.06"), roofW: 0.57, ws: [1.05, 1.75], rs: [3.35, 3.82], side: [1.45, 3.3], bp: 2.45, door: [1.35, 2.45],
    lamp: "swept", tail: "square", grille: "slot", nose: 0.74, tailW: 0.88, nr: 0.4, pn: 2.8, roofSpoiler: 1, fa: 0.4 }),
  ptfast: () => B({ L: 4.2, W: 1.8, ax: [0.72, 3.35], r: 0.33,
    belt: P("0,.52 .25,.76 .75,.90 1.3,.88 2,.96 3.4,1.06 4.0,1.02 4.2,.80"), deck: P("0,.58 .3,.84 1.3,.98 3.5,1.08 4.2,.84"),
    roof: P("1.35,.98 2.0,1.42 2.7,1.48 3.4,1.40 4.1,1.06"), roofW: 0.52, ws: [1.35, 2.0], rs: [3.5, 4.0], side: [1.75, 3.5], bp: 2.65, door: [1.65, 2.65],
    lamp: "round", tail: "square", grille: "oval", fa: 0.6, flare: 0.06, nose: 0.6, haunch: 0.05, waist: 0.08 }),
  mini: () => B({ L: 3.2, W: 1.52, ax: [0.55, 2.6], r: 0.29, floor: 0.17,
    belt: P("0,.56 .1,.72 .9,.82 1.0,.84 2.9,.86 3.2,.76"), deck: P("0,.58 .1,.74 .9,.85 3.0,.89 3.2,.78"),
    roof: P("0.95,.85 1.3,1.30,1 2.0,1.36 2.75,1.31,1 3.05,.88"), roofW: 0.56, ws: [0.95, 1.3], rs: [2.75, 3.03], side: [1.17, 2.8], bp: 2.1, door: [1.1, 2.1],
    lamp: "round", tail: "square", grille: "oval", chrome: 1, nose: 0.82, tailW: 0.9, nr: 0.3, pn: 3, fa: 0.2 }),
  fiat500: L => B({ L: 3.0, W: 1.5, ax: [0.55, 2.4], r: 0.29, floor: 0.17,
    belt: P("0,.50 .15,.72 .7,.84 1.0,.88 2.5,.90 3.0,.66"), deck: P("0,.52 .2,.76 .9,.92 2.6,.92 3.0,.68"),
    roof: P("0.85,.91 1.35,1.30 1.85,1.38 2.4,1.29 2.9,.82"), roofW: 0.5, ws: [0.85, 1.35], rs: [2.35, 2.75], side: [1.15, 2.45], door: [1.05, 2.1],
    lamp: "round", tail: "square", nose: 0.6, pn: 2.2, tailW: 0.7, tr: 0.6, chrome: (L.year && L.year < 1980) ? 1 : 0, fa: 0.3 }),
  bug: () => B({ L: 4.05, W: 1.6, ax: [0.8, 3.2], r: 0.33, floor: 0.2,
    belt: P("0,.44 .25,.68 .8,.84 1.3,.86 2.6,.86 3.2,.90 3.7,.72 4.05,.48"), deck: P("0,.46 .3,.70 .8,.82 1.3,.93 2.9,.94 3.5,.90 4.05,.50"),
    roof: P("1.3,.93 1.7,1.38 2.25,1.50 2.9,1.36 3.8,.72"), roofW: 0.46, ws: [1.3, 1.7], rs: [2.9, 3.35], side: [1.55, 2.95], bp: 2.4, door: [1.45, 2.4],
    lamp: "round911", tail: "round", chrome: 1, fa: 0.75, flare: 0.1, waist: 0.14, nose: 0.42, pn: 2, tailW: 0.5, tr: 0.8, runboard: 1, engineGrille: 1, engineBase: 3.55 }),
  suv: () => B({ L: 4.7, W: 1.96, ax: [0.92, 3.72], r: 0.39, floor: 0.26,
    belt: P("0,.74 .1,.98 .9,1.09 1.3,1.12 3.6,1.17 4.5,1.17 4.7,.98"), deck: P("0,.76 .12,.96 1.3,1.17 4.5,1.2 4.7,1.0"),
    roof: P("1.25,1.14 1.9,1.66 2.55,1.72 3.6,1.66 4.6,1.19"), roofW: 0.64, ws: [1.25, 1.95], rs: [3.95, 4.55], side: [1.6, 3.9], bp: 2.75, door: [1.55, 2.75], door2: 3.65,
    lamp: "slim", tail: "slim", grille: "full", nose: 0.82, tailW: 0.9, nr: 0.35, pn: 3, cladding: 1, roofSpoiler: 1, flare: 0.025 }),
  boxy: () => B({ L: 4.3, W: 1.94, ax: [0.82, 3.4], r: 0.42, floor: 0.34,
    belt: P("0,.98 .05,1.12 1.2,1.17,1 1.35,1.19 4.25,1.21 4.3,1.1"), deck: P("0,1.0 .05,1.16 1.2,1.21,1 1.35,1.23 4.3,1.23"),
    roof: P("1.3,1.21,1 1.55,1.90,1 2.2,1.95 4.15,1.93,1 4.28,1.24"), roofW: 0.82, foot: 0.92, ws: [1.3, 1.55], rs: [4.16, 4.27], side: [1.62, 4.0], bp: 2.55, pillars: [3.3], door: [1.5, 2.55], door2: 3.45,
    lamp: "round", tail: "square", grille: "full", arch: 4.5, nose: 0.95, tailW: 0.97, nr: 0.14, tr: 0.1, pn: 5, pt: 5, waist: 0, flare: 0, archTrim: 1, spare: 1, boxside: 1, fa: 0.15 }),
  lm002: () => B({ L: 4.9, W: 2.05, ax: [0.95, 4.0], r: 0.45, floor: 0.34,
    belt: P("0,.92 .1,1.08 1.5,1.14,1 4.8,1.17 4.9,1.0"), roof: P("1.5,1.17,1 2.05,1.82,1 3.2,1.80,1 3.4,1.2"), roofW: 0.72, foot: 0.9,
    ws: [1.5, 2.05], rs: [3.2, 3.38], side: [1.85, 3.2], bp: 2.6, door: [1.75, 2.6], lamp: "square", tail: "square", grille: "full", arch: 3.5,
    nose: 0.9, tailW: 0.94, nr: 0.2, pn: 4.5, archTrim: 1, boxside: 1, bed: [3.55, 4.7], scoop: 0.1 }),
  pickup: L => B({ L: 5.4, W: 2.0, ax: [0.98, 4.35], r: 0.42, floor: 0.32,
    belt: P("0,.86 .1,1.12 1.2,1.19 1.6,1.21 3.35,1.23 3.45,1.18,1 5.3,1.18 5.4,1.0"),
    roof: L.boxyNose ? P("1.5,1.21,1 1.9,1.85,1 3.2,1.84,1 3.4,1.22") : P("1.45,1.2 2.15,1.80 2.6,1.85 3.2,1.80 3.4,1.22"),
    roofW: 0.68, foot: 0.88, ws: [1.5, 2.15], rs: [3.2, 3.38], side: [1.9, 3.2], bp: 2.6, door: [1.75, 2.6],
    lamp: "square", tail: "square", grille: "full", arch: 3, nose: 0.9, tailW: 0.96, nr: 0.25, tr: 0.12, pn: 4, pt: 5, archTrim: 1, bed: [3.55, 5.25], fa: 0.2, boxside: 1 }),
  c10: () => B({ L: 5.0, W: 1.95, ax: [0.95, 3.95], r: 0.39, floor: 0.28,
    belt: P("0,.86 .08,1.04 1.5,1.10 1.65,1.12 3.05,1.12 3.15,1.08,1 4.9,1.08 5.0,.94"),
    roof: P("1.6,1.12 1.95,1.68 2.3,1.76 2.85,1.72 3.02,1.12"), roofW: 0.66, foot: 0.88, ws: [1.6, 1.95], rs: [2.86, 3.0], side: [1.85, 2.85], door: [1.75, 2.85],
    lamp: "round", tail: "square", grille: "full", chrome: 1, nose: 0.9, tailW: 0.96, nr: 0.25, pn: 4, pt: 5, bed: [3.25, 4.85], fa: 0.5 }),
  van: () => B({ L: 4.7, W: 1.95, ax: [0.82, 3.75], r: 0.35, floor: 0.16,
    belt: P("0,.66 .1,.92 .5,1.02 4.5,1.08 4.7,.9"), deck: P("0,.68 .15,.96 .6,1.10 4.6,1.12 4.7,.92"),
    roof: P("0.5,1.08 1.35,1.82 1.95,1.90 4.3,1.86 4.65,1.14"), roofW: 0.72, foot: 0.9, ws: [0.5, 1.35], rs: [4.35, 4.62], side: [0.95, 2.3], door: [1.0, 2.3],
    lamp: "slim", tail: "square", grille: "slot", nose: 0.7, tailW: 0.94, nr: 0.45, pn: 3, splitter: 1 }),
  buzz: L => B({ L: 4.4, W: 1.92, ax: [0.7, 3.65], r: 0.35, floor: 0.22,
    belt: P("0,.80 .1,1.02 .4,1.10 4.3,1.12 4.4,.92"), deck: P("0,.84 .12,1.06 .5,1.15 4.3,1.16 4.4,.96"),
    roof: P("0.3,1.12 0.85,1.80 1.35,1.92 4.05,1.90 4.38,1.18"), roofW: 0.74, foot: 0.9, ws: [0.3, 0.9], rs: [4.08, 4.34], side: [0.65, 3.95], bp: 1.75, pillars: [2.95], door: [0.75, 1.75], door2: 2.95,
    lamp: "round", tail: "square", nose: 0.82, tailW: 0.9, nr: 0.42, tr: 0.3, pn: 2.6, fa: 0.3, chrome: 1, vface: 1 }),
  cobra: () => B({ L: 4.0, W: 1.76, ax: [0.8, 2.95], r: 0.34, floor: 0.16,
    belt: P("0,.48 .2,.70 .8,.84 1.7,.70 2.3,.68 2.95,.85 3.7,.76 4.0,.60"), deck: P("0,.48 .3,.68 1.0,.80 1.8,.82 3.0,.82 4.0,.62"),
    lamp: "round911", tail: "round", grille: "oval", chrome: 1, fa: 0.6, flare: 0.09, waist: 0.1, nose: 0.55, pn: 2, tailW: 0.62, tr: 0.7, cockpit: [1.95, 2.9], screen: 1.9, door: [1.9, 2.55], sidepipe: 1 }),
  roadster: L => B({ L: 4.15, W: 1.76, ax: [0.82, 3.12], r: 0.33, floor: 0.15,
    belt: P("0,.46 .2,.66 .85,.81 1.7,.82 2.6,.82 3.1,.90 3.8,.86 4.15,.70"), deck: P("0,.46 .25,.60 .9,.76 1.7,.88 3.0,.88 3.8,.88 4.15,.72"),
    lamp: L.year && L.year < 1970 ? "lens" : "swept", tail: "slim", grille: "oval", chrome: L.year && L.year < 1970 ? 1 : 0,
    fa: 0.55, nose: 0.6, haunch: 0.04, waist: 0.04, cockpit: [1.8, 2.95], screen: 1.75, door: [1.75, 2.6] }),
  barchetta: L => B({ L: 4.3, W: 1.9, ax: [0.92, 3.35], r: 0.34, floor: 0.12,
    belt: P("0,.34 .25,.58 .9,.82 1.7,.68 2.4,.68 3.35,.86 4.0,.80 4.3,.62"), deck: P("0,.34 .3,.48 1.2,.66 1.8,.74 3.0,.82 3.6,.80 4.3,.64"),
    lamp: L.year && L.year < 1970 ? "lens" : "swept", tail: "round2", grille: "mouth", fa: 0.6, nose: 0.55, pn: 2, haunch: 0.04, waist: 0.06, cockpit: [1.85, 2.75], screen: 1.8, lowScreen: 1, hoop: 1, headrest: 1 }),
};

/* Bend a base body to a real car. sp = [re, body, length, width, height, wheelbase, front overhang (mm), extras].
   extras.c = cowl, windscreen top, rear screen top, rear screen foot, in metres behind the front axle
   extras.y = shoulder height at nose, front axle, door, rear axle, tail; anything else overrides the body. */
function fit(b, sp) {
  const [, , l, w, h, wb, fo, O = {}] = sp, L = l / 1000, H = h / 1000, a0 = fo / 1000, a1 = a0 + wb / 1000;
  const mx = x => lin([[0, 0], [b.ax[0], a0], [b.ax[1], a1], [b.L, L]], x);
  let cx = mx;
  if (b.ws) {
    const k0 = [b.ws[0], b.ws[1], b.rs[0], b.rs[1]], k1 = O.c ? O.c.map(v => a0 + v) : k0.map(mx);
    const e0 = b.roof[b.roof.length - 1][0], end = O.end ? a0 + O.end : Math.min(L - 0.04, k1[3] + (e0 - k0[3]) * (O.c ? 0.7 : 1));
    cx = x => lin([[0, 0], [k0[0], k1[0]], [k0[1], k1[1]], [k0[2], k1[2]], [k0[3], k1[3]], [Math.max(e0, k0[3] + 0.001), Math.max(end, k1[3] + 0.002)], [b.L + 1, L + 1]], x);
  }
  const belt0 = curve(b.belt), deck0 = b.deck ? curve(b.deck) : x => belt0(x) + 0.04;
  let top = 0, tx = 0; if (b.roof) for (const q of b.roof) if (q[1] > top) { top = q[1]; tx = q[0]; }
  const ky = b.roof ? clamp(H / top, 0.88, 1.14) : 1;
  const at = [0, b.ax[0], (b.ax[0] + b.ax[1]) / 2, b.ax[1], b.L];
  const dy = x => O.y ? lin(at.map((a, i) => [a, O.y[i] == null ? 0 : O.y[i] - belt0(a) * ky]), x) : 0;
  const warp = list => list.map(q => { const n = [mx(q[0]), q[1] * ky + dy(q[0])]; if (q[2]) n[2] = 1; return n; });
  const n = Object.assign({}, b, { L, W: w / 1000, ax: [a0, a1], belt: warp(b.belt) });
  if (b.deck) n.deck = warp(b.deck);
  if (O.hood && n.deck) n.deck = n.deck.map(q => q[0] < a0 + 0.9 && q[0] > 0.15 ? [q[0], q[1] + O.hood, ...q.slice(2)] : q);
  if (b.roof) {
    const d1 = n.deck ? curve(n.deck) : x => curve(n.belt)(x) + 0.04, peak = d1(cx(tx)), kh = (H - peak) / (top - deck0(tx));
    n.roof = b.roof.map(q => { const x = cx(q[0]), v = [x, d1(x) + Math.max(0, q[1] - deck0(q[0])) * kh]; if (q[2]) v[2] = 1; return v; });
    n.ws = b.ws.map(cx); n.rs = b.rs.map(cx); n.side = b.side.map(cx); if (b.bp) n.bp = cx(b.bp);
    if (b.pillars) n.pillars = b.pillars.map(cx);
  }
  for (const k of ["door", "cockpit", "bed"]) if (b[k]) n[k] = b[k].map(b.ws && k === "door" ? cx : mx);
  if (b.door2) n.door2 = cx(b.door2);
  if (b.screen) n.screen = mx(b.screen);
  if (b.engineBase) n.engineBase = mx(b.engineBase);
  if (n.door) n.door = [Math.max(n.door[0], a0 + b.r * 1.1 + 0.08), Math.min(n.door[1], a1 - 0.1)];
  n.r = clamp(b.r * Math.sqrt(L / b.L), b.r * 0.92, b.r * 1.06);
  for (const k in O) if (!["c", "y", "hood", "look", "open", "wing", "rim", "end"].includes(k)) n[k] = ["side", "door", "cockpit", "bed", "pillars"].includes(k) && O[k] ? O[k].map(v => a0 + v) : ["bp", "door2"].includes(k) && O[k] ? a0 + O[k] : O[k];
  return n;
}

/* open variants: a body with no roof gets a cockpit, a screen frame and seats */
function bodyFor(look) {
  let b = (BODIES[look.body] || BODIES.coupe)(look);
  if (SPECS[look.spec]) b = fit(b, SPECS[look.spec]);
  if (look.open && b.roof) {
    b.screen = b.ws[0]; b.screenTop = [b.ws[1], null];
    b.screenTopY = b.roofCurveY = curve(b.roof)(b.ws[1]) - 0.03;
    b.cockpit = [b.ws[0] + 0.12, Math.min(b.rs[1] - 0.25, b.ws[0] + 1.5)];
    b.roof = null; b.ws = b.rs = b.side = null; b.bp = null; b.folded = 1; b.door2 = 0;
  }
  return b;
}

/* ───────────────────────── 4. loft: one grid per body ───────────────────────── */
const SIDE_T = [0, 0.14, 0.22, 0.45, 0.68, 0.84, 0.93, 1];
const SIDE_Z = [[0, 0.93], [0.14, 0.968], [0.22, 0.982], [0.45, 1.0], [0.68, 0.99], [0.84, 0.972], [0.93, 0.954], [1, 0.928]];
const SIDE_Z_WEDGE = [[0, 0.91], [0.14, 0.938], [0.22, 0.954], [0.45, 1.0], [0.68, 0.981], [0.84, 0.969], [0.93, 0.962], [1, 0.957]];   // one fold
const SIDE_Z_BOX = [[0, 0.985], [0.14, 0.99], [0.22, 1], [0.45, 1], [0.68, 0.995], [0.84, 0.995], [0.93, 0.985], [1, 0.965]];

function shape(b, look) {
  const L = b.L, half = b.W / 2;
  const belt = curve(b.belt), deck = b.deck ? curve(b.deck) : x => belt(x) + 0.04;
  const roof = b.roof ? curve(b.roof) : null;
  const r = b.r * 1.1, Ra = r + 0.035, floor = b.floor + (look.lift ? 0.08 : 0);
  const zt = b.boxside ? SIDE_Z_BOX : b.angular ? SIDE_Z_WEDGE : SIDE_Z;
  const S = { b, L, half, r, Ra, floor, roof, deck };
  S.plan = x => {
    let w = half;
    if (x < b.nr) { const u = 1 - x / b.nr; w *= b.nose + (1 - b.nose) * Math.pow(Math.max(0, 1 - Math.pow(u, b.pn)), 1 / b.pn); }
    else if (x > L - b.tr) { const u = 1 - (L - x) / b.tr; w *= b.tailW + (1 - b.tailW) * Math.pow(Math.max(0, 1 - Math.pow(u, b.pt)), 1 / b.pt); }
    const mid = (b.ax[0] + b.ax[1]) / 2, span = (b.ax[1] - b.ax[0]) / 2 - 0.25;
    w -= b.waist * half * smooth(1 - Math.abs(x - mid) / span);
    return w;
  };
  S.lift = look.lift ? 0.08 : 0;
  S.belt = x => {
    let y = belt(x);
    for (const ax of b.ax) {
      const need = r + Ra + 0.045 - belt(ax);
      if (need > 0) y += need * Math.exp(-Math.pow((x - ax) / (Ra * 0.95), 4));
    }
    return y + S.lift;
  };
  /* game copy: rear bodywork ends high behind the wheels (tailUp metres above the floor); nose and tail are bowed and raked */
  const up = b.tailUp ? x => b.tailUp * smooth((x - b.ax[1]) / (Ra * 0.9)) : null;
  S.noseF = (z, y) => (b.noseBend || 0) * Math.pow(Math.abs(z) / half, 2) + (b.noseLean || 0) * (y - 0.3);
  S.tailF = (z, y) => L - (b.tailBend || 0) * Math.pow(Math.abs(z) / half, 2) + (b.tailLean || 0) * (y - 0.65);
  S.wx = (x, y, z) => !b.game ? x : x > L - 0.7 ? x + smooth((x - L + 0.7) / 0.7) * (S.tailF(z, y) - L) : x < 0.6 ? x + smooth((0.6 - x) / 0.6) * S.noseF(z, y) : x;
  S.corner = (x, z, y) => !b.cornerUp ? 0 : b.cornerUp * smooth((x - b.ax[1] - Ra * 0.8) / 0.25) * smooth((Math.abs(z) - 0.56) / 0.26) * clamp(1 - (y - S.sill(x)) / 0.32, 0, 1);
  S.lo = x => {
    const endN = Math.max(0, 1 - x / 0.45), endT = Math.max(0, 1 - (L - x) / 0.5);
    let y = floor + endN * endN * 0.07 + (up ? up(x) : endT * endT * 0.13);
    for (const ax of b.ax) {
      const d = Math.abs(x - ax);
      if (d <= Ra) y = Math.max(y, r + S.lift * 0.5 + Ra * Math.pow(1 - Math.pow(d / Ra, b.arch), 1 / b.arch));
    }
    return Math.min(y, S.belt(x) - 0.04);
  };
  S.sill = x => floor + Math.pow(Math.max(0, 1 - x / 0.45), 2) * 0.07 + (up ? up(x) : Math.pow(Math.max(0, 1 - (L - x) / 0.5), 2) * 0.13);
  /* half width of the body side at (x, height y) */
  S.sideZ = (x, y) => {
    const s = S.sill(x), bt = S.belt(x), t = clamp((y - s) / (bt - s), 0, 1);
    let z = S.plan(x) * lin(zt, t);
    for (const ax of b.ax) {
      const d = Math.hypot(x - ax, y - r);
      if (Math.abs(x - ax) < Ra + 0.16) z += b.flare * smooth(1 - Math.max(0, d - Ra) / 0.14);
    }
    if (b.haunch) z += b.haunch * Math.exp(-Math.pow((x - b.ax[1]) / 0.55, 2)) * smooth((t - 0.3) / 0.5) * (t > 0.97 ? 0.5 : 1);
    return z;
  };
  S.rim = end => { const sec = section(S, end ? L : 0), o = []; for (let j = 1; j <= J.mid; j++) o.push(rimPoint(sec, j, 1)); return o; };
  /* cabin */
  let hmax = 0, r0 = 0, r1 = 0;
  if (roof) {
    r0 = b.roof[0][0]; r1 = b.roof[b.roof.length - 1][0];
    for (let x = r0; x <= r1; x += 0.05) hmax = Math.max(hmax, roof(x) - deck(x));
  }
  S.h = x => !roof || x <= r0 || x >= r1 ? 0 : Math.max(0, roof(x) + S.lift - deck(x) - S.lift);
  S.hmax = hmax || 1;
  return S;
}

/* cross-section at x: points [z,y] from inner sill lip up over to the centreline */
const N_SIDE = SIDE_T.length;               // points 1..8 are the side
function section(S, x, stripe) {
  const b = S.b, lo = S.lo(x), sill = S.sill(x), bt = S.belt(x), d = S.deck(x) + S.lift, p = S.plan(x);
  const pts = [];
  const y1 = Math.max(lo, sill);
  pts.push([S.sideZ(x, y1) - 0.09, y1]);
  for (const t of SIDE_T) { const y = Math.max(y1, sill + (bt - sill) * t); pts.push([S.sideZ(x, y), y]); }
  const zE = S.sideZ(x, bt);
  pts.push([zE - 0.022 * p, bt + 0.022]);                 // shoulder round
  const zb = zE - 0.065 * p, yb = bt + 0.032;
  pts.push([zb, yb]);
  const zf = Math.min(b.foot * p, zb - 0.015);
  const deckY = z => d + (yb - d) * smooth((Math.abs(z) / zb - b.fa) / (1 - b.fa));
  for (const f of [0.34, 0.67]) { const z = lerp(zb, zf, f); pts.push([z, deckY(z)]); }
  const h = S.h(x), k = smooth(h / S.hmax);
  const zr = lerp(zf * 0.96, Math.min(b.roofW, zf * 0.97), k);
  const cab = (z, f) => pts.push([z, deckY(z) + h * f]);
  cab(zf, 0);
  cab(lerp(zf, zr, 0.04) - 0.004, 0.07);
  cab(lerp(zf, zr, 0.55) + 0.012, 0.52);
  cab(lerp(zf, zr, 0.93) + 0.006, 0.86);
  cab(zr, 0.935);
  cab(zr * 0.88, 0.972);
  const sa = stripe ? (stripe.type === "twin" ? 0.075 : 0.02) : 0.1;
  const sb = stripe ? (stripe.type === "twin" ? 0.26 : 0.2) : 0.3;
  cab(Math.min(sb, zr * 0.8), 0.99);
  cab(Math.min(sa, zr * 0.3), 0.999);
  cab(0, 1);
  if (b.cornerUp && x > b.ax[1]) for (let j = 0; j < 9; j++) pts[j][1] += S.corner(x, pts[j][0], pts[j][1]);
  return pts;
}
/* indices into a section */
const LO_J = [0, 1, 2, 3, 5, 7, 8, 10, 13, 14, 16, 18, 19, 20, 21];   // profile points kept at low detail
const FAR_J = [0, 1, 3, 8, 10, 13, 14, 16, 18, 21];                       // and for cars seen across the car park
const J = { lip: 0, sill: 1, side3: 3, belt: 8, foot: 13, glass0: 14, glass1: 16, rail: 17, corner: 18, sb: 19, sa: 20, mid: 21 };

function stations(S, look, hi, far) {
  const b = S.b, L = S.L, xs = new Set();
  const add = x => { if (x >= 0 && x <= L) xs.add(Math.round(x * 2000) / 2000); };
  const n = hi ? 62 : far ? 4 : b.game ? 9 : 12;
  for (let i = 0; i <= n; i++) add((i / n) * L);
  const ne = hi ? 9 : far ? 1 : 3;
  for (let i = 0; i <= ne; i++) { const t = 1 - Math.cos((i / ne) * PI / 2); add(t * b.nr * 0.8); add(L - t * b.tr * 0.8); }
  const na = hi ? 14 : far ? 3 : b.game ? 4 : 5;
  for (const ax of b.ax) {
    for (let i = 0; i <= na; i++) add(ax - S.Ra * Math.cos((i / na) * PI));
    if (!far) { add(ax - S.Ra - 0.002); add(ax + S.Ra + 0.002); }
    if (hi) for (const k of [1.14, 1.32]) { add(ax - S.Ra * k); add(ax + S.Ra * k); }
  }
  for (const list of [b.ws, b.rs, b.side, b.cockpit, far ? null : b.door, b.bed]) if (list) list.forEach(add);
  if (b.bp && !far) { add(b.bp - 0.045); add(b.bp + 0.045); }
  if (b.pillars) b.pillars.forEach(p => { add(p - 0.045); add(p + 0.045); });
  if (b.cockpit) { add(b.cockpit[0] + 0.012); add(b.cockpit[1] - 0.012); }
  if (b.bed) { add(b.bed[0] + 0.012); add(b.bed[1] - 0.012); }
  for (const p of (b.roof || [])) add(p[0]);
  for (const p of b.belt) if (p[2]) add(p[0]);
  return [...xs].sort((a, c) => a - c);
}

/* which paint slot a grid quad belongs to. j = lower point index, x = quad centre */
function region(S, look, j, x) {
  const b = S.b, inR = r => r && x > r[0] && x < r[1], h = S.h(x);
  if (j === J.lip) return "dark";
  if (look.twoMode === "canopy" && b.roof && j >= J.glass0 && h > 0.012 && x < b.rs[1] + 0.02 && !(h > 0.07 && (j < J.glass1 && inR(b.side) && !(b.bp && Math.abs(x - b.bp) < 0.045) || j >= J.corner && (inR(b.ws) || inR(b.rs))))) return "carbon";
  if (h > 0.07) {
    if (j >= J.glass0 && j < J.glass1 && inR(b.side)) {
      const pil = (b.bp && Math.abs(x - b.bp) < 0.045) || (b.pillars && b.pillars.some(p => Math.abs(x - p) < 0.045));
      return pil ? (b.boxside || b.chrome ? pick(S, look, j, x) : "dark") : "glass";
    }
    if (j >= J.corner && (inR(b.ws) || inR(b.rs))) return "glass";
  }
  if (b.cockpit && inR(b.cockpit) && j >= J.foot - 1) return "interior";
  if (b.bed && inR(b.bed) && j >= 11) return "dark";
  return pick(S, look, j, x);
}
function pick(S, look, j, x) {
  const b = S.b, h = S.h(x);
  if (j <= 2 && (b.cladding || (look.carbon && j <= 1))) return "dark";
  if ((j === 2 || j === 1) && look.side) return "side";
  if (j >= 1 && j <= 3 && look.lower) return "lower";
  if (look.two) {
    const m = look.twoMode;
    if (m === "roof" && ((b.roof && h > S.hmax * 0.6 && j >= J.glass0) || (look.open && j >= J.foot && x > b.cockpit[1]))) return "two";
    if (m === "hood" && j >= J.foot - 2 && x < (b.ws ? b.ws[0] : b.L * 0.36)) return "two";
    if (m === "rear" && (x > (b.door ? b.door[1] : b.L * 0.6) || (h > 0.07 && j >= J.glass0))) return "two";
    if (m === "doors" && b.door && x > b.door[0] && x < (b.door2 || b.door[1]) && j >= 2 && j < J.foot) return "two";
  }
  if (look.stripe && (j === J.sb || (look.stripe.type === "single" && j === J.sa)) && !(b.bed && x > b.bed[0] - 0.02)) return "stripe";
  return "paint";
}

/* A bag collects triangles per material slot. Normals are smoothed within one piece up to a crease angle. */
function Bag() { this.slots = {}; }
Bag.prototype.put = function (slot, p, n, uv) {
  const s = this.slots[slot] || (this.slots[slot] = { p: [], n: [], uv: [] });
  s.p.push(p[0], p[1], p[2]); s.n.push(n[0], n[1], n[2]); s.uv.push(uv ? uv[0] : 0, uv ? uv[1] : 0);
};
/* tris: [[a,b,c,slot,uvs?], ...] with a b c as [x,y,z], counter-clockwise seen from outside */
Bag.prototype.piece = function (tris, creaseDeg) {
  const cos = Math.cos((creaseDeg || 38) * PI / 180), at = new Map(), faces = [];
  const kk = v => (Math.round(v[0] * 1000) + 8000) * 16000 * 16000 + (Math.round(v[1] * 1000) + 8000) * 16000 + (Math.round(v[2] * 1000) + 8000);
  for (const t of tris) {
    const [a, b, c] = t;
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, len = Math.hypot(nx, ny, nz);
    if (len < 1e-9) continue;
    const wx = c[0] - b[0], wy = c[1] - b[1], wz = c[2] - b[2];
    const la = ux * ux + uy * uy + uz * uz, lb = vx * vx + vy * vy + vz * vz, lc = wx * wx + wy * wy + wz * wz;
    const f = { t, w: [1 / (la * lb + 1e-12), 1 / (la * lc + 1e-12), 1 / (lb * lc + 1e-12)], n: [nx, ny, nz], u: [nx / len, ny / len, nz / len], keys: [kk(a), kk(b), kk(c)] };
    faces.push(f);
    f.keys.forEach((k, i) => { const l = at.get(k), e = [f, f.w[i]]; if (l) l.push(e); else at.set(k, [e]); });
  }
  for (const f of faces) for (let i = 0; i < 3; i++) {
    let x = 0, y = 0, z = 0;
    for (const [g, w] of at.get(f.keys[i])) if (g.u[0] * f.u[0] + g.u[1] * f.u[1] + g.u[2] * f.u[2] > cos) { x += g.n[0] * w; y += g.n[1] * w; z += g.n[2] * w; }
    const l = Math.hypot(x, y, z) || 1;
    this.put(f.t[3], f.t[i], [x / l, y / l, z / l], f.t[4] && f.t[4][i]);
  }
};
/* add a ready THREE geometry (already transformed) */
Bag.prototype.geom = function (slot, g) {
  const gg = g.index ? g.toNonIndexed() : g, p = gg.attributes.position.array, n = gg.attributes.normal.array;
  for (let i = 0; i < p.length; i += 3) this.put(slot, [p[i], p[i + 1], p[i + 2]], [n[i], n[i + 1], n[i + 2]]);
  g.dispose(); if (gg !== g) gg.dispose();
};
Bag.prototype.geometries = function () {
  const out = {};
  for (const k in this.slots) {
    const s = this.slots[k], g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(s.p, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(s.n, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(s.uv, 2));
    g.computeBoundingSphere();
    out[k] = g;
  }
  return out;
};

/* game copy: point j of an end outline turned inwards round a small radius, t = 0..1; [z, y, how far out] */
function rimPoint(sec, j, t) {
  const p = sec[j], y0 = sec[1][1], y1 = sec[J.mid][1], a = t * PI / 2, d = RIM * (1 - Math.cos(a)), w = clamp((p[1] - (y0 + y1) / 2) / ((y1 - y0) / 2), -1, 1);
  return [Math.max(0, p[0] - d * Math.min(1, p[0] / 0.2)), p[1] - d * w * Math.abs(w), RIM * Math.sin(a)];
}
/* the body shell, nose and tail caps and floor */
function loft(bag, S, look, hi) {
  const far = bag.far, xs = stations(S, look, hi, far), L = S.L, X = x => L / 2 - x;
  const secs = xs.map(x => section(S, x, look.stripe));
  const tris = [];
  const V = (i, j, s) => [X(S.wx(xs[i], secs[i][j][1], secs[i][j][0])), secs[i][j][1], s * secs[i][j][0]];
  const js = hi ? secs[0].map((p, j) => j) : far ? FAR_J : LO_J;
  const quad = (a, b, c, d, slot, flip) => {   // a=(i,j) b=(i,j+1) c=(i+1,j) d=(i+1,j+1)
    if (!flip) tris.push([a, b, c, slot], [c, b, d, slot]); else tris.push([a, c, b, slot], [c, d, b, slot]);
  };
  for (let i = 0; i < xs.length - 1; i++) {
    const xm = (xs[i] + xs[i + 1]) / 2;
    for (let n = 0; n < js.length - 1; n++) {
      const j = js[n], j2 = js[n + 1], slot = region(S, look, j, xm);
      for (const s of [1, -1]) {
        const a = V(i, j, s), b = V(i, j2, s), c = V(i + 1, j, s), d = V(i + 1, j2, s);
        if (slot === "interior" && j >= J.foot - 1) { // open cockpit: drop the floor of the tub
          for (const [v, ii, jj] of [[a, i, j], [b, i, j2], [c, i + 1, j], [d, i + 1, j2]]) v[1] = tubY(S, xs[ii], jj, v[1]);
        }
        if (S.b.bed && slot === "dark" && j >= 11) for (const [v, ii, jj] of [[a, i, j], [b, i, j2], [c, i + 1, j], [d, i + 1, j2]]) v[1] = bedY(S, xs[ii], jj, v[1]);
        quad(a, b, c, d, slot, s < 0);
      }
    }
    // floor: flat underbody, stepping up into the wheel wells without poking through a low bonnet
    const U = (i2, k, sg) => {
      const x = xs[i2], lip = secs[i2][0], zi = Math.max(0.1, lip[0] - 0.3), up = Math.min(lip[1], S.deck(x) + S.lift - 0.1);
      const y = k === 1 ? up : S.sill(x);
      return k === 0 ? V(i2, 0, sg) : [X(S.wx(x, y, zi)), y, sg * zi];
    };
    for (const [k1, k2, s1, s2] of [[0, 1, 1, 1], [1, 2, 1, 1], [2, 2, 1, -1], [2, 1, -1, -1], [1, 0, -1, -1]]) {
      const a = U(i, k1, s1), b = U(i, k2, s2), c = U(i + 1, k1, s1), d = U(i + 1, k2, s2);
      tris.push([a, c, b, "dark"], [c, d, b, "dark"]);
    }
  }
  // game copy: nose and tail stay open behind a rounded edge; the panels are fitted in section 5b
  if (S.b.game) for (const [i, nose] of [[0, true], [xs.length - 1, false]]) {
    const n = hi ? 4 : 2, C = (k, j, s) => { const q = rimPoint(secs[i], j, k / n), x = (nose ? S.noseF(q[0], q[1]) - q[2] : S.tailF(q[0], q[1]) + q[2]); return [X(x), q[1], s * q[0]]; };
    for (let k = 0; k < n; k++) {
      for (let m = 1; m < js.length - 1; m++) for (const s of [1, -1]) quad(C(k, js[m], s), C(k, js[m + 1], s), C(k + 1, js[m], s), C(k + 1, js[m + 1], s), pick(S, look, js[m], xs[i]), nose ? s > 0 : s < 0);
      const a = C(k, 1, 1), b = C(k, 1, -1), c = C(k + 1, 1, 1), d = C(k + 1, 1, -1);
      if (nose) { tris.push([a, b, c, "dark"], [c, b, d, "dark"]); continue; }
      const nb = hi ? 14 : 6, B2 = (p, q, m) => { const t2 = m / nb, z = lerp(p[2], q[2], t2); return m === 0 ? p : m === nb ? q : [p[0], Math.min(p[1], S.sill(L) + S.corner(L, z, S.sill(L)) + 0.004), z]; };
      for (let m = 0; m < nb; m++) tris.push([B2(a, b, m), B2(c, d, m), B2(a, b, m + 1), "dark"], [B2(c, d, m), B2(c, d, m + 1), B2(a, b, m + 1), "dark"]);
    }
  }
  // end caps: the outline shrinks in rings toward the middle and bulges outward
  else for (const [i, nose] of [[0, true], [xs.length - 1, false]]) {
    const out = secs[i], yc = (S.lo(xs[i]) + S.deck(xs[i]) + S.lift) / 2, bulge = nose ? 0.05 : 0.035;
    const rings = hi ? [1, 0.93, 0.78, 0.45, 0] : far ? [1, 0] : [1, 0.8, 0];
    const C = (k, j, s) => {
      const f = rings[k];
      return [X(xs[i]) + (nose ? 1 : -1) * bulge * Math.sqrt(1 - f * f), yc + (out[j][1] - yc) * f, s * out[j][0] * f];
    };
    for (let k = 0; k < rings.length - 1; k++) for (let n = 1; n < js.length - 1; n++) for (const s of [1, -1]) {
      const j = js[n], j2 = js[n + 1], a = C(k, j, s), b = C(k, j2, s), c = C(k + 1, j, s), d = C(k + 1, j2, s);
      const slot = j <= 2 && k === 0 ? "dark" : (look.twoMode === "rear" && !nose ? "two" : "paint");
      quad(a, b, c, d, slot, nose ? s > 0 : s < 0);
    }
    // close the strip between the lip and the middle under the cap
    for (let k = 0; !far && k < rings.length - 1; k++) {
      const a = C(k, 1, 1), b = C(k, 1, -1), c = C(k + 1, 1, 1), d = C(k + 1, 1, -1);
      if (nose) tris.push([a, b, c, "dark"], [c, b, d, "dark"]); else tris.push([a, c, b, "dark"], [c, d, b, "dark"]);
    }
  }
  bag.piece(tris, S.b.angular ? 15 : 40);   // angular bodies keep their folds
}
function tubY(S, x, j, y) {
  const c = S.b.cockpit;
  return j >= 16 || (j >= J.foot && x > c[0] + 0.006 && x < c[1] - 0.006) ? (x > c[0] + 0.006 && x < c[1] - 0.006 && j >= J.foot ? y - 0.22 : y) : y;
}
function bedY(S, x, j, y) { const c = S.b.bed; return j >= 13 && x > c[0] + 0.006 && x < c[1] - 0.006 ? y - 0.34 : y; }

/* ───────────────────────── 5. details that sit on the surface ───────────────────────── */
function surfaces(S) {
  const L = S.L, cache = new Map();
  const sec = x => { const k = Math.round(x * 500); let v = cache.get(k); if (!v) cache.set(k, v = section(S, x)); return v; };
  return {
    /* height of the top surface at (x, z) */
    topY(x, z) {
      const s = sec(clamp(x, 0, L)), az = Math.abs(z);
      for (let j = J.belt; j < J.mid; j++) {
        const a = s[j], b = s[j + 1];
        if (az <= a[0] + 1e-6 && az >= b[0] - 1e-6) return lerp(b[1], a[1], (az - b[0]) / (a[0] - b[0] || 1e-6));
      }
      return az > s[J.belt][0] ? s[J.belt][1] : s[J.mid][1];
    },
    /* x of the nose (end=0) or tail (end=1) face at (y, z) */
    faceX(end, y, z) {
      const az = Math.abs(z), x0 = end ? L : 0, dir = end ? -1 : 1;
      let x = x0;
      if (S.plan(x0) - 0.02 < az) { let lo = 0, hi = L / 3; for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (S.plan(x0 + dir * m) - 0.02 < az) lo = m; else hi = m; } x = x0 + dir * hi; }
      // the face also leans where the bonnet or boot drops toward the end
      let lo = 0, hi = 0.8;
      const top = d => this.topY(x0 + dir * d, az);
      if (top(Math.abs(x - x0)) < y) { for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (top(m) < y) lo = m; else hi = m; } x = x0 + dir * hi; }
      const yc = (S.lo(x0) + S.deck(x0)) / 2, f = clamp(Math.max(az / S.plan(x0), Math.abs(y - yc) / ((S.deck(x0) - S.lo(x0)) / 2 || 1)), 0, 1);
      const bulge = x === x0 ? (end ? 0.035 : 0.05) * Math.sqrt(1 - f * f) : 0;
      return x - dir * bulge;
    },
  };
}

/* A patch is a grid over (p,q) in [-1,1]² mapped onto a surface; shape "disc" rounds it into an ellipse. */
function patch(bag, slot, fn, opt) {
  opt = opt || {};
  const coarse = bag.coarse, nu = coarse ? Math.ceil((opt.nu || 6) / 3) + (opt.disc ? 1 : 0) : opt.nu || 6,
    nv = coarse ? Math.ceil((opt.nv || 6) / 3) + (opt.disc ? 1 : 0) : opt.nv || 6, tris = [], disc = opt.disc;
  const at = (i, j) => {
    let p = (i / nu) * 2 - 1, q = (j / nv) * 2 - 1;
    if (disc) { const pp = p * Math.sqrt(1 - q * q / 2), qq = q * Math.sqrt(1 - p * p / 2); p = pp; q = qq; }
    return fn(p, q);
  };
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
    const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1);
    const uv = (ii, jj) => [opt.mirrorU ? 1 - ii / nu : ii / nu, jj / nv];
    tris.push([a, b, c, slot, [uv(i, j), uv(i + 1, j), uv(i, j + 1)]], [b, d, c, slot, [uv(i + 1, j), uv(i + 1, j + 1), uv(i, j + 1)]]);
  }
  bag.piece(tris, 45);
}
/* Patch helpers. All coordinates are body coordinates (x from the nose). side = +1 or -1. */
function Painter(bag, S) {
  const F = surfaces(S), L = S.L, X = x => L / 2 - x;
  return {
    F,
    /* on the top surface, centred (cx,cz), half sizes hx,hz, optional turn and extra height */
    top(slot, cx, cz, hx, hz, o) {
      o = o || {};
      const off = o.off === undefined ? 0.006 : o.off;
      patch(bag, slot, (p, q) => {
        const x = cx + p * hx, z = cz + q * hz + (o.skew || 0) * p;
        const bump = o.bump ? o.bump * Math.pow(Math.max(0, (1 - p * p * p * p) * (1 - q * q * q * q)), 0.5) : 0;
        return [X(x), F.topY(x, z) + off + bump, z];
      }, o);
    },
    /* on a body side: p runs nose→tail on the right (+z) side, q upward */
    side(slot, s, x0, x1, y0, y1, o) {
      o = o || {};
      patch(bag, slot, (p, q) => {
        const x = lerp(x0, x1, s < 0 ? (p + 1) / 2 : (1 - p) / 2) + (o.lean || 0) * q;
        const yy = lerp(typeof y0 === "function" ? y0(x) : y0, typeof y1 === "function" ? y1(x) : y1, (q + 1) / 2);
        const y = clamp(yy, Math.max(S.lo(x), S.sill(x)), S.belt(x));
        return [X(x), y, s * (S.sideZ(x, y) + (o.off === undefined ? 0.007 : o.off))];
      }, o);
    },
    /* on the nose (end 0) or tail (end 1) face, centred (cz,cy) */
    face(slot, end, cz, cy, hz, hy, o) {
      o = o || {};
      const off = o.off === undefined ? 0.012 : o.off;
      patch(bag, slot, (p, q) => {
        const z = cz + (end ? -p : p) * -hz + (o.skew || 0) * q, y = cy + q * hy + (o.tilt || 0) * p * Math.sign(cz || 1);
        const x = F.faceX(end, y, z);
        return [X(x) + (end ? -off : off), y, z];
      }, o);
    },
  };
}

function box(bag, slot, w, h, d, x, y, z, rz, ry, rx) {
  const g = new THREE.BoxGeometry(w, h, d);
  g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0)), new THREE.Vector3(1, 1, 1)));
  bag.geom(slot, g);
}
function ball(bag, slot, sx, sy, sz, x, y, z, seg) {
  const g = new THREE.SphereGeometry(1, bag.coarse ? 8 : seg || 14, bag.coarse ? 5 : Math.max(6, (seg || 14) >> 1));
  g.scale(sx, sy, sz); g.translate(x, y, z); bag.geom(slot, g);
}
function tube(bag, slot, pts, radius, seg) {
  if (bag.coarse) seg = Math.ceil((seg || 24) / 3);
  const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], p[2])), false, "catmullrom", 0.15);
  bag.geom(slot, new THREE.TubeGeometry(c, seg || 24, radius, bag.coarse ? 4 : 6, false));
}
/* extrude a side profile [[x,y]...] (final coords) across z0..z1 */
function slab(bag, slot, pts, z0, z1, bevel) {
  const sh = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1])));
  const b = bevel || 0.006;
  const g = new THREE.ExtrudeGeometry(sh, { depth: Math.max(0.004, z1 - z0 - 2 * b), bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, steps: 1 });
  g.translate(0, 0, z0 + b); bag.geom(slot, g);
}

function lamps(bag, S, look, D, hi) {
  const b = S.b, W = S.half, L = S.L, X = x => L / 2 - x;
  const noseY = (S.lo(0) + S.deck(0)) / 2, tailY = (S.lo(L) + S.deck(L)) / 2;
  const nb = b.belt[0][1], n2 = S.belt(0.3);
  const round = (end, z, y, r, slot) => {
    D.face("chrome", end, z, y, r * 1.22, r * 1.22, { disc: 1, off: 0.012 });
    D.face(slot, end, z, y, r, r, { disc: 1, off: 0.022 });
  };
  for (const s of [1, -1]) {
    const pw = S.plan(0.25);
    switch (b.lamp) {
      case "round911": { const x = 0.33, z = s * pw * 0.69;
        D.top(b.chrome ? "chrome" : "dark", x, z, 0.125, 0.1, { disc: 1, off: 0.012 });
        D.top("lens", x, z, 0.105, 0.082, { disc: 1, off: 0.022, bump: 0.022 }); break; }
      case "oval911": D.top("dark", 0.36, s * pw * 0.68, 0.16, 0.095, { disc: 1, off: 0.012, skew: s * 0.025 });
        D.top("lens", 0.36, s * pw * 0.68, 0.135, 0.075, { disc: 1, off: 0.022, skew: s * 0.022, bump: 0.016 }); break;
      case "egg": D.top("lens", 0.34, s * pw * 0.66, 0.16, 0.09, { disc: 1, off: 0.02, skew: s * 0.04, bump: 0.01 }); break;
      case "swept": D.top("dark", 0.34, s * pw * 0.7, 0.21, 0.04, { disc: 1, off: 0.012, skew: s * 0.1 });
        D.top("lens", 0.33, s * pw * 0.7, 0.17, 0.022, { disc: 1, off: 0.022, skew: s * 0.082 }); break;
      case "slim": D.face("dark", 0, s * S.plan(0) * 0.8, nb + 0.06, W * 0.2, 0.05, { tilt: 0.02 });
        D.face("lamp", 0, s * S.plan(0) * 0.8, nb + 0.062, W * 0.17, 0.03, { tilt: 0.02, off: 0.018 }); break;
      case "popup": D.top("dark", 0.55, s * pw * 0.58, 0.17, 0.2, { off: 0.004 }); D.top("paint", 0.55, s * pw * 0.58, 0.158, 0.188, { off: 0.009 });
        D.face("lamp", 0, s * S.plan(0) * 0.55, nb - 0.02, W * 0.13, 0.03); break;
      case "lens": D.top("chrome", 0.36, s * pw * 0.68, 0.19, 0.1, { disc: 1, off: 0.012, skew: s * 0.035 });
        D.top("lens", 0.36, s * pw * 0.68, 0.16, 0.08, { disc: 1, off: 0.022, bump: 0.022, skew: s * 0.03 }); break;
      case "lensbar": D.face("lamp", 0, s * S.plan(0) * 0.6, n2 - 0.12, W * 0.28, 0.065, { disc: 1 }); break;
      case "round": round(0, s * S.plan(0) * 0.7, n2 - 0.13, 0.105, "lamp"); break;
      case "round4": round(0, s * S.plan(0) * 0.78, nb + 0.02, 0.078, "lamp"); round(0, s * S.plan(0) * 0.55, nb + 0.02, 0.066, "lamp"); break;
      case "square": D.face("chrome", 0, s * S.plan(0) * 0.72, nb + 0.0, W * 0.17, 0.085);
        D.face("lamp", 0, s * S.plan(0) * 0.72, nb + 0.0, W * 0.15, 0.065, { off: 0.02 }); break;
      /* long lamp swept back along the wing: 458, LaFerrari, 12Cilindri era */
      case "tear": D.top("dark", 0.5, s * S.plan(0.5) * 0.76, 0.33, 0.05, { disc: 1, off: 0.009, skew: s * 0.07 });
        D.top("lamp", 0.46, s * S.plan(0.46) * 0.755, 0.25, 0.024, { disc: 1, off: 0.02, skew: s * 0.055 }); break;
      /* hollow eye socket with a thin light inside: McLaren */
      case "socket": D.top("dark", 0.42, s * S.plan(0.42) * 0.72, 0.21, 0.105, { disc: 1, off: 0.012, skew: s * 0.05 });
        D.top("lamp", 0.37, s * S.plan(0.37) * 0.79, 0.15, 0.024, { disc: 1, off: 0.024, skew: s * 0.05 }); break;
      /* Lamborghini Y */
      case "y": { const z = s * S.plan(0.3) * 0.72;
        D.top("dark", 0.36, z, 0.19, 0.14, { off: 0.01, skew: s * 0.07 });
        D.top("lamp", 0.27, z, 0.1, 0.014, { off: 0.022, skew: s * 0.05 });
        D.top("lamp", 0.43, z + s * 0.055, 0.09, 0.013, { off: 0.022, skew: s * 0.05 });
        D.top("lamp", 0.43, z - s * 0.02, 0.09, 0.013, { off: 0.022, skew: -s * 0.045 }); break; }
      /* four points in a dark square: current Porsche */
      case "four": { const z = s * S.plan(0.32) * 0.72;
        D.top("dark", 0.34, z, 0.155, 0.1, { disc: 1, off: 0.012, skew: s * 0.02 });
        for (const [u, v] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) D.top("lamp", 0.34 + u * 0.055, z + v * 0.034, 0.028, 0.02, { disc: 1, off: 0.024 }); break; }
      /* two round lamps behind one cover: BMW, Skyline */
      case "twin": { const y = nb + 0.03, zc = S.plan(0) * 0.76;
        D.face("dark", 0, s * zc, y, W * 0.23, 0.068, { off: 0.012, tilt: 0.008 });
        for (const k of [-0.095, 0.07]) D.face("lamp", 0, s * (zc + k), y, 0.05, 0.05, { disc: 1, off: 0.022 }); break; }
      /* one wide light bar */
      case "strip": if (s > 0) D.face("lamp", 0, 0, nb + 0.05, S.plan(0) * 0.94, 0.012, { nu: 16, off: 0.02 });
        D.face("dark", 0, s * S.plan(0) * 0.78, nb + 0.0, W * 0.17, 0.032, { off: 0.012 }); break;
      /* pairs stacked one behind the other: Zonda */
      case "stack": for (const [x, k, r] of [[0.3, 0.66, 0.062], [0.46, 0.74, 0.07]]) { D.top("chrome", x, s * S.plan(x) * k, r * 1.25, r * 1.1, { disc: 1, off: 0.012 }); D.top("lens", x, s * S.plan(x) * k, r, r * 0.88, { disc: 1, off: 0.026, bump: 0.02 }); } break;
      /* row of square LED eyes: Chiron */
      case "eyes": D.face("dark", 0, s * S.plan(0) * 0.8, nb + 0.07, W * 0.25, 0.046, { off: 0.01, tilt: 0.02 });
        for (let k = 0; k < 4; k++) D.face("lamp", 0, s * (S.plan(0) * 0.8 + (k - 1.5) * 0.085), nb + 0.07 + (k - 1.5) * 0.009, 0.028, 0.022, { off: 0.02 }); break;
      /* three slashes beside the lamp: Mustang */
      case "tri": D.face("dark", 0, s * S.plan(0) * 0.8, nb + 0.03, W * 0.2, 0.062, { off: 0.022, tilt: 0.01 });
        for (let k = 0; k < 3; k++) D.face("lamp", 0, s * (S.plan(0) * 0.7 + k * 0.075), nb + 0.03, 0.017, 0.045, { off: 0.032, skew: s * 0.018 }); break;
      case "tall": D.top("dark", 0.36, s * S.plan(0.36) * 0.76, 0.24, 0.07, { disc: 1, off: 0.012, skew: s * 0.045 });
        for (const x of [0.25, 0.4]) D.top("lamp", x, s * S.plan(x) * (0.72 + (x - 0.25) * 0.4), 0.058, 0.045, { disc: 1, off: 0.024, bump: 0.01 }); break;
      case "biground": round(0, s * S.plan(0) * 0.76, nb + 0.0, 0.115, "lamp"); break;
      case "none": break;
      case "vertlamp": D.face("dark", 0, s * S.plan(0) * 0.86, nb - 0.02, W * 0.075, 0.13, { off: 0.014 }); D.face("lamp", 0, s * S.plan(0) * 0.86, nb - 0.02, W * 0.05, 0.11, { off: 0.024 }); break;
      case "slimtop": D.top("dark", 0.42, s * S.plan(0.42) * 0.78, 0.2, 0.035, { disc: 1, off: 0.01, skew: s * 0.09 }); D.top("lamp", 0.4, s * S.plan(0.4) * 0.775, 0.16, 0.013, { off: 0.022, skew: s * 0.075 }); break;
      case "band": if (s > 0) D.face("dark", 0, 0, nb + 0.04, S.plan(0) * 0.95, 0.055, { nu: 16, off: 0.012 }); D.face("lamp", 0, s * S.plan(0) * 0.72, nb + 0.045, W * 0.15, 0.014, { off: 0.024 }); break;
      case "square2": D.top("dark", 0.36, s * pw * 0.68, 0.11, 0.2, { off: 0.012, skew: s * 0.02 }); D.top("lens", 0.36, s * pw * 0.68, 0.085, 0.175, { off: 0.022, skew: s * 0.02 }); break;
      case "twintop": D.top("dark", 0.42, s * S.plan(0.42) * 0.74, 0.22, 0.105, { disc: 1, off: 0.01, skew: s * 0.03 });
        for (const [x, k] of [[0.32, 0.72], [0.5, 0.75]]) D.top("lamp", x, s * S.plan(x) * k, 0.072, 0.06, { disc: 1, off: 0.024, bump: 0.02 }); break;
      case "round4b": round(0, s * S.plan(0) * 0.6, nb + 0.0, 0.1, "lamp"); round(0, s * S.plan(0) * 0.87, nb - 0.02, 0.07, "lamp"); break;
      case "claw": for (const k of [0.62, 0.72, 0.82]) D.top("lamp", 0.34 + (k - 0.62) * 0.5, s * S.plan(0.34) * k, 0.11, 0.013, { off: 0.022, skew: s * 0.05 }); break;
      case "lmp": D.top("dark", 0.55, s * S.plan(0.55) * 0.76, 0.3, 0.095, { disc: 1, off: 0.007, skew: -s * 0.02 });
        D.top("lamp", 0.55, s * S.plan(0.55) * 0.76, 0.24, 0.035, { disc: 1, off: 0.022, bump: 0.012 }); break;
    }
    const tz = S.plan(L), ty = b.belt[b.belt.length - 1][1] + S.lift;
    switch (b.tail) {
      case "round": round(1, s * tz * 0.7, ty - 0.05, 0.08, "tail"); break;
      case "round2": round(1, s * tz * 0.74, ty - 0.06, 0.068, "tail"); round(1, s * tz * 0.45, ty - 0.06, 0.068, "tail"); break;
      case "strip2": if (s > 0) { D.face("dark", 1, 0, ty - 0.05, tz * 0.97, 0.034, { nu: 14, off: 0.01 }); D.face("tail", 1, 0, ty - 0.05, tz * 0.95, 0.014, { nu: 14, off: 0.018 }); } break;
      case "xtail": for (const k of [1, -1]) D.face("tail", 1, s * tz * 0.45, ty - 0.12, tz * 0.4, 0.013, { off: 0.018, tilt: k * 0.09, nu: 8 }); break;
      case "round6": for (const k of [0.84, 0.64, 0.44]) round(1, s * tz * k, ty - 0.08, 0.05, "tail"); break;
      case "stack3": D.face("dark", 1, s * tz * 0.7, ty - 0.1, 0.085, 0.15, { disc: 1, off: 0.01 }); for (const k of [-1, 0, 1]) round(1, s * tz * 0.7, ty - 0.1 + k * 0.088, 0.036, "tail"); break;
      case "tunnel": D.face("tail", 1, s * tz * 0.66, ty - 0.14, tz * 0.26, 0.13, { disc: 1, off: 0.012 }); D.face("dark", 1, s * tz * 0.66, ty - 0.14, tz * 0.235, 0.11, { disc: 1, off: 0.022 }); break;
      case "fan": D.face("tail", 1, s * tz * 0.6, ty - 0.03, tz * 0.35, 0.014, { off: 0.016 }); if (s > 0) round(1, 0, ty - 0.18, 0.13, "dark"); break;
      case "claw2": for (const k of [0.66, 0.78, 0.9]) D.face("tail", 1, s * tz * k, ty - 0.08, 0.013, 0.07, { off: 0.018, skew: s * 0.03 }); break;
      case "one": round(1, s * tz * 0.7, ty - 0.09, 0.085, "tail"); break;
      case "vert": D.face("tail", 1, s * tz * 0.9, ty - 0.1, W * 0.045, 0.15); break;
      case "ytail": for (const k of [0.8, 0.52]) { D.face("tail", 1, s * tz * k, ty - 0.06, W * 0.1, 0.012, { off: 0.018 }); D.face("tail", 1, s * (tz * k + 0.05), ty - 0.095, 0.014, 0.04, { off: 0.018, skew: s * 0.03 }); } break;
      case "arc": D.face("tail", 1, s * tz * 0.72, ty - 0.03, W * 0.24, 0.011, { off: 0.016, tilt: 0.05 }); D.face("tail", 1, s * tz * 0.93, ty - 0.12, 0.012, 0.08, { off: 0.016 }); break;
      case "ell": D.face("tail", 1, s * tz * 0.74, ty - 0.06, W * 0.21, 0.05, { off: 0.012 }); D.face("dark", 1, s * tz * 0.66, ty - 0.04, W * 0.13, 0.016, { off: 0.022 }); break;
      case "wide": D.face("dark", 1, s * tz * 0.5, ty - 0.07, tz * 0.48, 0.07, { off: 0.01, nu: 8 }); D.face("tail", 1, s * tz * 0.52, ty - 0.07, tz * 0.43, 0.045, { off: 0.018, nu: 8 }); break;
      case "round4": round(1, s * tz * 0.74, ty - 0.08, 0.075, "tail"); round(1, s * tz * 0.45, ty - 0.08, 0.075, "tail"); break;
      case "square": D.face("tail", 1, s * tz * 0.74, ty - 0.08, W * 0.13, b.boxside ? 0.14 : 0.075); break;
      case "square3": for (const k of [0.82, 0.66, 0.5]) D.face("tail", 1, s * tz * k, ty - 0.08, W * 0.055, 0.1); break;
      case "slim": D.face("tail", 1, s * tz * 0.62, ty - 0.04, W * 0.3, 0.032, { tilt: 0.015 }); break;
    }
  }
  if (b.tail === "bar") { D.face("dark", 1, 0, b.belt[b.belt.length - 1][1] - 0.05 + S.lift, S.plan(L) * 0.92, 0.06, { nu: 14, off: 0.008 });
    D.face("tail", 1, 0, b.belt[b.belt.length - 1][1] - 0.04 + S.lift, S.plan(L) * 0.88, 0.028, { nu: 14, off: 0.016 }); }

  /* grilles and intakes on the nose */
  const g = b.grille, pn = S.plan(0);
  if (g === "full") { D.face("chrome", 0, 0, nb, pn * 0.93, 0.115, { nu: 12 }); D.face("dark", 0, 0, nb, pn * 0.9, 0.095, { nu: 12, off: 0.018 });
    for (const s of [1, -1]) { if (b.lamp === "round4") { round(0, s * pn * 0.72, nb, 0.072, "lamp"); round(0, s * pn * 0.48, nb, 0.06, "lamp"); }
      else if (b.lamp === "round") round(0, s * pn * 0.7, nb, 0.095, "lamp"); else if (b.lamp === "square") D.face("lamp", 0, s * pn * 0.72, nb, W * 0.13, 0.065, { off: 0.026 });
      else if (b.lamp === "slim") D.face("lamp", 0, s * pn * 0.7, nb + 0.04, W * 0.16, 0.028, { off: 0.026 }); } }
  else if (g === "kidney" || g === "kidneybig" || g === "kidneytall") {
    const [hz, hy, dz] = g === "kidneybig" ? [0.13, 0.19, 0.145] : g === "kidneytall" ? [0.05, 0.15, 0.06] : [0.12, 0.062, 0.128], y = g === "kidneybig" ? nb - 0.09 : nb + 0.02;
    for (const s of [1, -1]) { D.face("chrome", 0, s * dz, y, hz + 0.012, hy + 0.012, { disc: g === "kidneytall" ? 1 : 0, off: 0.02 }); D.face("dark", 0, s * dz, y, hz, hy, { disc: g === "kidneytall" ? 1 : 0, off: 0.029 }); }
  }
  else if (g === "frame") { D.face("chrome", 0, 0, nb - 0.09, 0.4, 0.17, { off: 0.018, nu: 8 }); D.face("dark", 0, 0, nb - 0.09, 0.38, 0.152, { off: 0.027, nu: 8 }); }
  else if (g === "star" || g === "bars") { const y = nb - 0.08, hz = pn * 0.56;
    D.face("chrome", 0, 0, y, hz + 0.014, 0.112, { off: 0.018, nu: 10 }); D.face("dark", 0, 0, y, hz, 0.1, { off: 0.026, nu: 10 });
    if (g === "bars") for (let k = -5; k <= 5; k++) D.face("chrome", 0, k * hz / 6, y, 0.006, 0.094, { off: 0.034, nu: 1 }); else D.face("chrome", 0, 0, y, hz, 0.01, { off: 0.034, nu: 10 });
    D.face("chrome", 0, 0, y, 0.082, 0.082, { disc: 1, off: 0.044 }); D.face("dark", 0, 0, y, 0.066, 0.066, { disc: 1, off: 0.05 });
    for (const a of [90, 210, 330]) { const c = Math.cos(a * PI / 180), n = Math.sin(a * PI / 180); D.face("chrome", 0, c * 0.032, y + n * 0.032, 0.011 + Math.abs(c) * 0.022, 0.011 + Math.abs(n) * 0.024, { disc: 1, off: 0.056 }); } }
  else if (g === "cross") { const y = nb - 0.06; D.face("dark", 0, 0, y, pn * 0.5, 0.095, { off: 0.018, nu: 8 }); D.face("paint", 0, 0, y, 0.02, 0.095, { off: 0.028 }); D.face("paint", 0, 0, y, pn * 0.5, 0.018, { off: 0.028, nu: 8 }); }
  else if (g === "seven") for (let k = -3; k <= 3; k++) D.face("dark", 0, k * 0.105, nb - 0.06, 0.034, 0.13, { off: 0.02 });
  else if (g === "aston") { const y = nb - 0.075; D.face("chrome", 0, 0, y, 0.47, 0.095, { disc: 1, off: 0.016, nu: 12 }); D.face("chrome", 0, 0, y + 0.035, 0.36, 0.085, { off: 0.02, nu: 8 }); D.face("dark", 0, 0, y, 0.45, 0.08, { disc: 1, off: 0.028, nu: 12 }); D.face("dark", 0, 0, y + 0.035, 0.34, 0.072, { off: 0.031, nu: 8 });
    for (const k of [-1, 0, 1]) D.face("chrome", 0, 0, y + 0.01 + k * 0.042, 0.35, 0.005, { off: 0.038, nu: 8, nv: 1 }); }
  else if (g === "trident") { const y = noseY - 0.02; D.face("dark", 0, 0, y, pn * 0.5, 0.115, { disc: 1, nu: 12 }); for (const k of [-1, 0, 1]) D.face("chrome", 0, k * 0.045, y + 0.012, 0.008, 0.055, { off: 0.026 }); D.face("chrome", 0, 0, y - 0.03, 0.055, 0.009, { off: 0.026 }); }
  else if (g === "alfa") { const y = nb - 0.08; D.face("chrome", 0, 0, y, 0.125, 0.15, { disc: 1, off: 0.02 }); D.face("dark", 0, 0, y + 0.01, 0.1, 0.12, { disc: 1, off: 0.03 }); for (const s of [1, -1]) D.face("dark", 0, s * pn * 0.48, y - 0.05, pn * 0.24, 0.035, { off: 0.016 }); }
  else if (g === "mesh") { D.face("chrome", 0, 0, nb - 0.06, pn * 0.5, 0.14, { off: 0.018, nu: 8 }); D.face("dark", 0, 0, nb - 0.06, pn * 0.48, 0.125, { off: 0.026, nu: 8 }); D.face("chrome", 0, 0, nb - 0.06, 0.008, 0.125, { off: 0.034, nu: 1 }); }
  else if (g === "spindle") { D.face("dark", 0, 0, nb - 0.03, pn * 0.42, 0.09, { off: 0.018, nu: 8 }); D.face("dark", 0, 0, nb - 0.21, pn * 0.58, 0.1, { off: 0.018, nu: 8 }); }
  else if (g === "hex") { D.face("dark", 0, 0, nb - 0.03, pn * 0.56, 0.06, { off: 0.018, nu: 8 }); D.face("dark", 0, 0, nb - 0.2, pn * 0.66, 0.085, { off: 0.018, nu: 8 }); }
  else if (g === "wide") { D.face("dark", 0, 0, nb - 0.17, pn * 0.8, 0.085, { off: 0.018, nu: 12 }); }
  else if (g === "slot2") { D.face("dark", 0, 0, nb + 0.01, pn * 0.92, 0.095, { off: 0.008, nu: 12 }); }
  else if (g === "kidneywide") for (const s of [1, -1]) { D.face("chrome", 0, s * pn * 0.34, noseY, pn * 0.3, 0.075, { off: 0.018, disc: 1 }); D.face("dark", 0, s * pn * 0.34, noseY, pn * 0.28, 0.06, { off: 0.027, disc: 1 }); }
  else if (g === "kidneylow") for (const s of [1, -1]) D.face("dark", 0, s * 0.062, nb - 0.05, 0.05, 0.038, { off: 0.018 });
  else if (g === "sq") D.face("dark", 0, 0, nb - 0.15, pn * 0.58, 0.14, { off: 0.018, nu: 8 });
  else if (g === "frame2") { D.face("dark", 0, 0, nb - 0.11, pn * 0.46, 0.115, { off: 0.018, nu: 8 }); }
  else if (g === "split") for (const s of [1, -1]) D.face("dark", 0, s * pn * 0.3, nb - 0.08, pn * 0.26, 0.05, { off: 0.018, tilt: 0.02 });
  else if (g === "eggcrate") { D.face("chrome", 0, 0, noseY - 0.02, pn * 0.52, 0.09, { off: 0.016, nu: 8 }); D.face("dark", 0, 0, noseY - 0.02, pn * 0.5, 0.078, { off: 0.024, nu: 8 }); for (let k = -4; k <= 4; k++) D.face("chrome", 0, k * pn * 0.1, noseY - 0.02, 0.003, 0.076, { off: 0.03, nu: 1 }); }
  else if (g === "oval") { D.face("chrome", 0, 0, noseY - 0.01, pn * 0.52, 0.11, { disc: 1, nu: 12 }); D.face("dark", 0, 0, noseY - 0.01, pn * 0.48, 0.09, { disc: 1, nu: 12, off: 0.018 }); }
  else if (g === "mouth") D.face("dark", 0, 0, noseY - 0.02, pn * 0.5, 0.075, { disc: 1, nu: 12 });
  else if (g === "slot") D.face("dark", 0, 0, noseY - 0.01, pn * 0.6, 0.065, { nu: 10 });
  if (b.frontIntake) { for (const s of [1, -1]) D.face("dark", 0, s * pn * 0.66, S.lo(0) + 0.09, pn * 0.25, 0.07, { disc: 1, tilt: 0.02 });
    D.face("dark", 0, 0, S.lo(0) + 0.07, pn * 0.34, 0.05); }
  else if (g !== "full") D.face("dark", 0, 0, S.lo(0) + 0.06, pn * 0.7, 0.035, { nu: 10 });
}

function details(bag, S, look, hi) {
  const b = S.b, D = Painter(bag, S), W = S.half, L = S.L, X = x => L / 2 - x, F = D.F;
  if (!b.game) lamps(bag, S, look, D, hi);
  if (look.horseshoe) { const y = (S.lo(0) + S.deck(0)) / 2 + 0.02;
    D.face("chrome", 0, 0, y, 0.17, 0.155, { disc: 1, off: 0.022 }); D.face("dark", 0, 0, y, 0.135, 0.125, { disc: 1, off: 0.032 }); }
  const belt = S.belt, floorY = S.floor;

  /* wheel wells and underbody */
  for (const ax of b.ax) {
    const zIn = S.sideZ(ax, S.r) - 0.07, rr = S.Ra + 0.006;
    for (const s of [1, -1]) {
      const g = new THREE.CylinderGeometry(rr, rr, 0.32, hi ? 20 : 10, 1, false, PI / 2, PI);
      g.rotateX(PI / 2); g.scale(1, clamp(((b.game ? Math.min(F.topY(ax, zIn - 0.32), F.topY(ax - 0.25, zIn - 0.32), F.topY(ax + 0.25, zIn - 0.32), S.belt(ax)) : S.belt(ax)) - 0.05 - S.r) / rr, b.game ? 0.6 : 0.5, 1), 1); g.translate(X(ax), S.r + S.lift * 0.5, s * (zIn - 0.16));
      bag.geom("dark", g);
    }
    if (b.archTrim) for (const s of [1, -1]) {
      const pts = [], n = 16, rad = S.Ra + 0.035;
      for (let i = 0; i <= n; i++) {
        const c = Math.cos((i / n) * PI), sn = Math.sin((i / n) * PI);
        const dx = Math.sign(c) * Math.pow(Math.abs(c), 2 / b.arch) * rad, dy = Math.pow(sn, 2 / b.arch) * rad;
        pts.push([X(ax) + dx, S.r + S.lift * 0.5 + dy, s * (S.sideZ(ax + dx * 0.9, belt(ax) - 0.1) + 0.01)]);
      }
      tube(bag, "dark", pts, 0.045, 24);
    }
  }
  box(bag, "dark", b.ax[1] - b.ax[0], Math.max(0.06, S.r - floorY), W * 1.1, X((b.ax[0] + b.ax[1]) / 2), (S.r + floorY) / 2, 0);

  /* door shut lines */
  if (hi && b.door) for (const s of [1, -1]) {
    const [d0, d1] = b.door, sillT = x => S.sill(x) + 0.09, top = x => belt(x) - 0.005;
    for (const x of [d0, d1, b.door2].filter(Boolean)) D.side("shut", s, x - 0.006, x + 0.006, sillT, top, { nu: 1, nv: 8, off: 0.004 });
    D.side("shut", s, d0, b.door2 || d1, x => sillT(x) - 0.006, x => sillT(x) + 0.006, { nu: 10, nv: 1, off: 0.004 });
    D.side(b.chrome ? "chrome" : "shut", s, d1 - 0.2, d1 - 0.07, x => belt(x) - 0.12, x => belt(x) - 0.095, { nu: 3, nv: 1, off: 0.012 });
  }
  /* bonnet and boot shut lines */
  const hoodEnd = b.ws ? b.ws[0] - 0.06 : b.screen ? b.screen - 0.06 : 0;
  if (hi && hoodEnd > 0.8 && !b.cab && !b.game) for (const s of [1, -1]) {
    patch(bag, "shut", (p, q) => { const x = lerp(0.42, hoodEnd, (p + 1) / 2), z = s * S.plan(x) * 0.5 + q * 0.005; return [X(x), F.topY(x, z) + 0.004, z]; }, { nu: 14, nv: 1 });
  }
  /* mirrors */
  const mx = b.ws ? b.ws[0] + 0.3 : b.screen ? b.screen + 0.15 : 0;
  if (mx && !b.race) for (const s of [1, -1]) {
    const y = belt(mx) + 0.08, z = S.sideZ(mx, belt(mx)) + 0.07;
    ball(bag, b.game ? "mirror" : look.accent ? "accent" : look.two && look.twoMode === "roof" ? "two" : "paint", 0.075, 0.058, 0.105, X(mx), y + 0.02, s * z, 12);
    box(bag, b.game ? "mirror" : "dark", 0.06, 0.025, 0.14, X(mx), y - 0.025, s * (z - 0.07));
  }
  if (b.game) return GAME[b.game](Kit(bag, S, hi), S, hi, bag);
  /* plates and exhausts */
  D.face("plate", 1, 0, S.lo(L) + 0.2, 0.17, 0.052, { off: 0.016 });
  if (!b.race) D.face("plate", 0, 0, S.lo(0) + 0.14, 0.15, 0.04, { off: 0.022 });
  if (hi && b.exh === undefined) for (const s of [1, -1]) {
    const g = new THREE.CylinderGeometry(0.055, 0.055, 0.16, 12); g.rotateZ(PI / 2); g.translate(X(L - 0.04), S.lo(L) + 0.02, s * W * 0.34); bag.geom("chrome", g);
    D.face("dark", 1, s * W * 0.34, S.lo(L) + 0.03, 0.04, 0.035, { disc: 1, off: 0.05 });
  }
  /* bumpers */
  if (b.chrome || b.blackBumper) {
    const slot = b.blackBumper ? "trim" : "chrome";
    for (const end of [0, 1]) {
      const y = S.lo(end ? L : 0) + (end ? 0.13 : 0.11), pts = [], w = S.plan(end ? L : 0);
      for (let i = -8; i <= 8; i++) {
        const z = (i / 8) * (w * 1.02), x = F.faceX(end, y + 0.02, z * 0.97);
        pts.push([X(x) + (end ? -0.035 : 0.035), y, z]);
      }
      tube(bag, slot, pts, b.blackBumper ? 0.06 : 0.038, 32);
    }
  }
  /* sill: rocker shadow line */
  for (const s of [1, -1]) D.side("dark", s, b.ax[0] + S.Ra + 0.02, b.ax[1] - S.Ra - 0.02, x => S.sill(x), x => S.sill(x) + 0.055, { nu: 14, nv: 2, off: 0.004 });

  /* side intakes */
  if (b.sideIntake) for (const s of [1, -1]) {
    const x1 = b.ax[1] - S.Ra - 0.06, x0 = x1 - (b.sideIntake > 1 ? 0.62 : 0.34);
    const mid = x => S.sill(x) + (belt(x) - S.sill(x)) * 0.58;
    D.side("dark", s, x0, x1, x => mid(x) - 0.01 - (x - x0) * 0.28, x => mid(x) + 0.03 + (x - x0) * 0.24, { nu: 8, nv: 4 });
  }
  if (b.boxIntakes) for (const s of [1, -1]) {
    const x = b.ax[1] - 0.5, y = belt(x), z = S.sideZ(x, y) - 0.17;
    slab(bag, "paint", [[X(x - 0.28), y - 0.03], [X(x + 0.05), y + 0.16], [X(x + 0.45), y + 0.14], [X(x + 0.45), y - 0.03]].reverse(), Math.min(s * (z - 0.14), s * (z + 0.14)), Math.max(s * (z - 0.14), s * (z + 0.14)), 0.015);
    box(bag, "dark", 0.012, 0.14, 0.22, X(x - 0.1), y + 0.07, s * z, -1.05);
  }
  if (b.strakes) for (const s of [1, -1]) {
    for (let k = 0; k < 5; k++) D.side("dark", s, b.door[0] + 0.45, b.ax[1] - S.Ra - 0.03, x => belt(x) - 0.36 + k * 0.062, x => belt(x) - 0.335 + k * 0.062, { nu: 10, nv: 1, off: 0.012 });
  }
  if (b.gills) for (const s of [1, -1]) for (let k = 0; k < b.gills; k++) { const x = b.ax[0] + S.Ra + 0.12 + k * 0.1; D.side("dark", s, x, x + 0.045, belt(x) - 0.27, belt(x) - 0.08, { nu: 2, nv: 4, lean: 0.03 }); }
  if (b.sidegill) for (const s of [1, -1]) for (let k = 0; k < 4; k++) { const x = b.ax[0] + S.Ra + 0.1 + k * 0.085; D.side("dark", s, x, x + 0.035, belt(x) - 0.3, belt(x) - 0.14, { nu: 2, nv: 4 }); }

  /* louvres and engine grille on the rear deck */
  if (b.engineGrille) { const x = b.engineBase || L - 0.52; D.top("dark", x, 0, 0.17, W * 0.42, { off: 0.008, nv: 10 });
    for (let k = -2; k <= 2; k++) D.top("chrome", x + k * 0.062, 0, 0.007, W * 0.4, { off: 0.013, nu: 1, nv: 10 }); }
  if (b.louvres) for (let k = 0; k < 6; k++) D.top("dark", b.rs[0] + 0.12 + k * 0.13, 0, 0.035, 0.4, { off: 0.012, nu: 2, nv: 6 });
  if (b.roofScoop) { const x = b.ws[1] + 0.3, y = F.topY(x, 0); slab(bag, "paint", [[X(x - 0.2), F.topY(x - 0.2, 0) + 0.085], [X(x - 0.2), F.topY(x - 0.2, 0) - 0.02], [X(x + 0.8), F.topY(x + 0.8, 0) - 0.03], [X(x + 0.75), F.topY(x + 0.75, 0) + 0.03], [X(x + 0.2), F.topY(x + 0.2, 0) + 0.09]], -0.12, 0.12, 0.02); box(bag, "dark", 0.012, 0.062, 0.18, X(x - 0.226), F.topY(x - 0.2, 0) + 0.045, 0); }
  /* bonnet scoop */
  if (b.scoop && !look.open) {
    const cx = (b.ax[0] + (b.ws ? b.ws[0] : L * 0.36)) / 2 + 0.12;
    D.top(look.two && look.twoMode === "hood" ? "two" : look.stripe ? "stripe" : "paint", cx, 0, 0.42, 0.3, { bump: b.scoop, off: 0.002, nu: 10, nv: 8 });
    box(bag, "dark", 0.012, b.scoop * 0.55, 0.38, X(cx - 0.33), F.topY(cx - 0.33, 0) + b.scoop * 0.5, 0);
  }
  if (b.splitter) box(bag, "dark", 0.3, 0.035, S.plan(0.2) * 1.9, X(0.12), S.lo(0) - 0.02, 0);
  if (look.accent) {
    box(bag, "accent", 0.22, 0.03, S.plan(0.2) * 1.7, X(0.1), S.lo(0) - 0.005, 0);
    for (const s of [1, -1]) D.side("accent", s, b.ax[0] + S.Ra + 0.02, b.ax[1] - S.Ra - 0.02, x => S.sill(x) + 0.05, x => S.sill(x) + 0.095, { nu: 14, nv: 1 });
  }
  if (b.diffuser) { D.face("dark", 1, 0, S.lo(L) + 0.04, S.plan(L) * 0.8, 0.075, { nu: 10, off: 0.01 });
    for (let k = -2; k <= 2; k++) box(bag, "dark", 0.22, 0.11, 0.015, X(L - 0.08), S.lo(L) - 0.005, k * 0.22); }
  if (b.runboard) for (const s of [1, -1]) box(bag, "trim", b.ax[1] - b.ax[0] - S.Ra * 2 + 0.1, 0.05, 0.2, X((b.ax[0] + b.ax[1]) / 2), S.floor + 0.02, s * (S.plan(2) * 0.98));
  if (b.spare) {
    const x = X(L) - 0.17, y = 0.98;
    const g = new THREE.CylinderGeometry(0.34, 0.34, 0.2, 24); g.rotateZ(PI / 2); g.translate(x, y, 0.08); bag.geom("tyre", g);
    const h = new THREE.CylinderGeometry(0.19, 0.19, 0.22, 16); h.rotateZ(PI / 2); h.translate(x, y, 0.08); bag.geom("rim", h);
  }
  if (b.roofRails || (b.boxside && b.lamp === "round")) for (const s of [1, -1]) {
    const x0 = b.roof[1][0] + 0.15, x1 = b.roof[b.roof.length - 2][0] - 0.1, pts = [];
    for (let i = 0; i <= 8; i++) { const x = lerp(x0, x1, i / 8), z = b.roofW * 0.78; pts.push([X(x), F.topY(x, z) + (i && i < 8 ? 0.055 : 0.005), s * z]); }
    tube(bag, "trim", pts, 0.018, 24);
  }
  if (b.boxside && b.spare) { // Defender cues: alpine lights, wheel-arch tops, bonnet hinges
    for (const s of [1, -1]) D.top("glass", 2.9, s * b.roofW * 0.8, 0.4, 0.045, { off: 0.008, nu: 6, nv: 2 });
    box(bag, "trim", 0.55, 0.02, 0.9, X(1.0), F.topY(1.0, 0) + 0.012, 0);
  }
  if (b.roofSpoiler && b.rs) { const x = b.rs[0] - 0.02; box(bag, "paint", 0.24, 0.035, b.roofW * 1.7, X(x + 0.05), F.topY(x, 0) + 0.01, 0, -0.04); }
  if (b.vface) for (const s of [1, -1]) { D.side("paint2v", s, 0.05, 0.9, x => S.belt(x) - 0.45 + x * 0.3, x => S.belt(x) - 0.01, { nu: 8, nv: 6, off: 0.005 }); }

  /* signature parts, switched on per model in data/specs.js */
  if (b.snorkel && b.rs) for (const s of [1, -1]) { const x = b.rs[0] + 0.02, y = F.topY(x + 0.1, 0.27); ball(bag, "chrome", 0.33, 0.085, 0.125, X(x + 0.2), y, s * 0.3, 16); box(bag, "dark", 0.02, 0.1, 0.17, X(x - 0.07), y + 0.015, s * 0.3, 0.2); }
  if (b.cline && b.door) for (const s of [1, -1]) { const pts = [], x0 = b.door[0] + 0.05, xe = b.ax[1] - S.Ra - 0.1;
    const zz = (x, y) => S.sideZ(x, Math.min(y, belt(x))) + 0.014;
    pts.push([X(x0), S.sill(x0) + 0.12, s * zz(x0, S.sill(x0) + 0.12)]); pts.push([X(lerp(x0, xe, 0.6)), S.sill(x0) + 0.12, s * zz(lerp(x0, xe, 0.6), S.sill(x0) + 0.12)]); pts.push([X(xe), S.sill(xe) + 0.3, s * zz(xe, S.sill(xe) + 0.3)]); pts.push([X(xe - 0.04), belt(xe) - 0.03, s * zz(xe - 0.04, belt(xe) - 0.03)]);
    tube(bag, "chrome", pts, 0.022, 28); D.side("dark", s, xe - 0.2, xe, x => S.sill(x) + 0.2, x => belt(x) - 0.05, { nu: 4, nv: 6 }); }
  if (b.blade && b.door) for (const s of [1, -1]) { const x0 = b.door[1] + 0.03, x1 = Math.min(x0 + 0.3, b.ax[1] - S.Ra * 0.75); D.side(b.blade === 2 ? "trim" : "rim", s, x0, x1, x => S.sill(x) + 0.08, x => belt(x) - 0.004, { nu: 4, nv: 8, off: 0.01 }); D.side("dark", s, x1 - 0.05, x1, x => S.sill(x) + 0.12, x => belt(x) - 0.06, { nu: 1, nv: 6, off: 0.016 }); }
  if (b.channel && b.door) for (const s of [1, -1]) { const x0 = b.door[1] - 0.42, x1 = b.ax[1] - S.Ra - 0.03, u = x => clamp((x - x0) / (x1 - x0), 0, 1), m = x => lerp(S.sill(x), belt(x), 0.42 + 0.14 * u(x));
    D.side("dark", s, x0, x1, x => m(x) - 0.012 - 0.1 * Math.sqrt(u(x)), x => m(x) + 0.012 + 0.13 * Math.pow(u(x), 0.8), { nu: 14, nv: 6, off: 0.006 }); }
  if (b.hoodscoop) { const x = b.ws ? b.ws[0] - 0.42 : 1.1; ball(bag, "paint", 0.3, 0.075, 0.3, X(x), F.topY(x, 0) + 0.004, 0, 18); box(bag, "dark", 0.02, 0.055, 0.4, X(x - 0.25), F.topY(x - 0.25, 0) + 0.035, 0, 0.3); }
  if (b.nostrils) for (const s of [1, -1]) D.top("dark", b.ax[0] * (b.nostrils === 2 ? 0.62 : 0.78), s * W * 0.3, 0.12, 0.12, { off: 0.008, skew: s * 0.05 });
  if (b.hoodvent) for (const s of [1, -1]) D.top("dark", b.ax[0] + 0.28, s * W * 0.3, 0.14, 0.075, { off: 0.008, skew: s * 0.03 });
  if (b.louvArch) for (const s of [1, -1]) for (let k = 0; k < 4; k++) D.top("dark", b.ax[0] - 0.13 + k * 0.085, s * S.plan(b.ax[0]) * 0.83, 0.02, 0.085, { off: 0.008, nu: 1 });
  if (b.quarter) for (const s of [1, -1]) D.side("dark", s, b.ax[0] + S.Ra + 0.07, b.ax[0] + S.Ra + 0.33, x => belt(x) - 0.27, x => belt(x) - 0.13, { nu: 3, nv: 3, lean: 0.03 });
  if (b.strakeside) for (const s of [1, -1]) D.side("chrome", s, b.ax[0] + S.Ra + 0.09, b.ax[0] + S.Ra + 0.45, x => belt(x) - 0.2, x => belt(x) - 0.185, { nu: 4, nv: 1, off: 0.014 });
  if (b.rearlouv && b.rs) for (let k = 0; k < 6; k++) { const x = lerp(b.rs[0] + 0.06, b.rs[1] - 0.06, k / 5); D.top("trim", x, 0, 0.028, b.roofW * 0.72, { off: 0.03, nu: 1, nv: 6 }); }
  if (b.exh && hi) { const n = Math.abs(b.exh), y = S.lo(L) + (b.exh < 0 ? 0.24 : 0.09); for (let k = 0; k < n; k++) { const z = n === 4 ? (k % 2 - 0.5) * 0.13 : (k - (n - 1) / 2) * 0.13, yy = y + (n === 4 ? (k >> 1) * 0.12 : 0);
    const g = new THREE.CylinderGeometry(0.056, 0.056, 0.14, 14); g.rotateZ(PI / 2); g.translate(X(F.faceX(1, yy, z)) - 0.02, yy, z); bag.geom("chrome", g);
    const d = new THREE.CylinderGeometry(0.044, 0.044, 0.01, 12); d.rotateZ(PI / 2); d.translate(X(F.faceX(1, yy, z)) - 0.093, yy, z); bag.geom("dark", d); } }
  if (b.wide) for (const ax of b.ax) for (const s of [1, -1]) { const pts = []; for (let i = 0; i <= 18; i++) { const a = (i / 18) * PI, x = ax - Math.cos(a) * (S.Ra + 0.03), y = S.r + S.lift * 0.5 + Math.sin(a) * (S.Ra + 0.03); pts.push([X(x), y, s * (S.sideZ(x, Math.min(y, belt(x) - 0.03)) + 0.005)]); } tube(bag, b.wide === 2 ? "trim" : "paint", pts, 0.05, 28); }
  if (b.canards && hi) for (const s of [1, -1]) for (const k of [0, 1]) box(bag, "trim", 0.24, 0.012, 0.13, X(0.26), S.lo(0.1) + 0.12 + k * 0.13, s * (S.plan(0.2) + 0.02), -0.25);
  if (b.twotone) for (const s of [1, -1]) D.side("two", s, b.ax[0] + S.Ra, b.ax[1] - S.Ra, x => S.sill(x), x => S.sill(x) + 0.2, { nu: 14, nv: 2 });
  if (b.splitwin && b.rs) patch(bag, "paint", (p, q) => { const x = lerp(b.rs[0] - 0.03, b.rs[1] + 0.03, (p + 1) / 2), z = q * 0.035; return [X(x), F.topY(x, z) + 0.012, z]; }, { nu: 10, nv: 1 });
  if (b.bubble && b.ws && b.roof) for (const s of [1, -1]) { const x = (b.ws[1] + b.rs[0]) / 2; ball(bag, look.stripe ? "stripe" : "paint", (b.rs[0] - b.ws[1]) / 2 + 0.06, 0.03, 0.2, X(x), F.topY(x, 0.27) - 0.006, s * 0.27, 18); }
  if (b.quarterscoop) for (const s of [1, -1]) for (const [y0, h] of [[-0.27, 0.13], [0.07, 0.1]]) { const x = b.ax[1] - S.Ra - 0.02; if (y0 < 0) { D.side("dark", s, x - 0.14, x + 0.02, xx => belt(xx) + y0, xx => belt(xx) + y0 + h, { nu: 2, nv: 3, off: 0.014 }); } }
  if (b.hookside && b.door) for (const s of [1, -1]) { const x = b.door[1] + 0.04; D.side("dark", s, x, x + 0.09, xx => S.sill(xx) + 0.24, xx => belt(xx) - 0.24, { nu: 2, nv: 4, off: 0.012, lean: 0.02 }); D.side("shut", s, b.door[0], x, xx => belt(xx) - 0.25, xx => belt(xx) - 0.238, { nu: 8, nv: 1, off: 0.008 }); }
  if (b.fence) for (const s of [1, -1]) slab(bag, "trim", [[X(0.35), F.topY(0.35, W * 0.7) - 0.01], [X(1.1), F.topY(1.1, W * 0.7) - 0.01], [X(1.05), F.topY(1.1, W * 0.7) + 0.05], [X(0.45), F.topY(0.4, W * 0.7) + 0.05]].reverse(), s * W * 0.7 - 0.008, s * W * 0.7 + 0.008, 0.003);
  if (b.louvside) for (const s of [1, -1]) { const x0 = b.ax[0] + S.Ra + 0.09; D.side("dark", s, x0, x0 + 0.34, x => belt(x) - 0.33, x => belt(x) - 0.13, { nu: 4, nv: 3, off: 0.01 }); for (let k = 0; k < 3; k++) D.side("chrome", s, x0, x0 + 0.34, x => belt(x) - 0.29 + k * 0.055, x => belt(x) - 0.278 + k * 0.055, { nu: 3, nv: 1, off: 0.018 }); }
  if (b.nostrils3) for (const k of [-1, 0, 1]) D.top("dark", 0.2, k * 0.12, 0.04, 0.045, { disc: 1, off: 0.01 });
  if (b.discs) for (const s of [1, -1]) { const g = new THREE.CylinderGeometry(S.r * 0.72, S.r * 0.72, 0.012, 32); g.rotateX(PI / 2); g.translate(X(b.ax[0]), S.r, s * (S.sideZ(b.ax[0], S.r) + 0.02)); bag.geom("trim", g); }
  if (b.finroof && b.rs) { const x0 = b.rs[0] - 0.05; slab(bag, "paint", [[X(x0), F.topY(x0, 0) - 0.03], [X(L - 0.3), F.topY(L - 0.3, 0) - 0.03], [X(L - 0.3), F.topY(L - 0.3, 0) + 0.2], [X(x0 + 0.45), F.topY(x0 + 0.1, 0) + 0.02]].reverse(), -0.013, 0.013, 0.004); }

  /* Koenigsegg One:1: exposed carbon panels and thin orange stripes */
  if (b.one1) {
    const ws = b.ws[0], rs1 = b.rs[1];
    D.top("carbon", (0.3 + ws - 0.08) / 2, 0, (ws - 0.38) / 2, 0.3, { off: 0.009, nu: 14, nv: 8 });       // bonnet centre
    D.top("carbon", (rs1 - 0.45 + L - 0.12) / 2, 0, (L - 0.12 - rs1 + 0.45) / 2, 0.5, { off: 0.011, nu: 14, nv: 8 });  // engine cover
    D.face("carbon", 1, 0, S.lo(L) + 0.26, S.plan(L) * 0.86, 0.15, { off: 0.014, nu: 14 });
    D.face("orange", 1, 0, S.lo(L) + 0.43, S.plan(L) * 0.84, 0.01, { off: 0.02, nu: 14 });
    for (const s of [1, -1]) {
      const x1 = b.ax[1] - S.Ra - 0.02, x0 = x1 - 0.55, mid = x => S.sill(x) + (belt(x) - S.sill(x)) * 0.55;
      D.side("carbon", s, x0, x1, x => mid(x) - 0.08 - (x - x0) * 0.3, x => mid(x) + 0.06 + (x - x0) * 0.3, { nu: 10, nv: 6, off: 0.012 });
      D.side("dark", s, x0 + 0.14, x1 - 0.04, x => mid(x) - 0.05 - (x - x0) * 0.22, x => mid(x) + 0.03 + (x - x0) * 0.22, { nu: 8, nv: 4, off: 0.02 });
      D.side("carbon", s, b.ax[0] + S.Ra, b.ax[1] - S.Ra, x => S.sill(x), x => S.sill(x) + 0.09, { nu: 14, nv: 1, off: 0.01 });
      D.side("orange", s, b.ax[0] + S.Ra, b.ax[1] - S.Ra, x => S.sill(x) + 0.1, x => S.sill(x) + 0.122, { nu: 18, nv: 1, off: 0.016 });
      D.side("orange", s, b.ax[1] + S.Ra, L - 0.08, x => S.sill(x) + 0.1, x => S.sill(x) + 0.122, { nu: 5, nv: 1, off: 0.016 });
      box(bag, "orange", 0.3, 0.012, 0.02, X(0.12), S.lo(0) - 0.004, s * S.plan(0.2) * 0.95);
    }
  }

  /* open cars */
  if (b.cockpit) cockpit(bag, S, look, D, hi);
  if (b.sidepipe) for (const s of [1, -1]) tube(bag, "chrome", [[X(b.ax[0] + S.Ra), S.floor + 0.08, s * (W * 0.9)], [X(b.ax[0] + S.Ra + 0.12), S.floor + 0.03, s * (W * 0.97)], [X(b.ax[1] - S.Ra - 0.05), S.floor + 0.03, s * (W * 0.97)]], 0.055, 20);

  wings(bag, S, look, D);

  if (look.lightbar && (b.roof || b.cockpit)) {
    const x = b.roof ? b.roof[1][0] + 0.25 : b.cockpit[1], y = F.topY(x, 0) + 0.045;
    box(bag, "trim", 0.2, 0.04, 0.9, X(x), y - 0.025, 0); box(bag, "tail", 0.18, 0.09, 0.34, X(x), y + 0.02, 0.24); box(bag, "blue", 0.18, 0.09, 0.34, X(x), y + 0.02, -0.24);
  }
}

function cockpit(bag, S, look, D, hi) {
  const b = S.b, L = S.L, X = x => L / 2 - x, F = D.F, W = S.half;
  const [c0, c1] = b.cockpit, floor = F.topY(c0 - 0.03, 0) - 0.22;
  for (const s of [1, -1]) {                       // seats
    const x = lerp(c0, c1, 0.68), z = s * W * 0.32;
    box(bag, "seat", 0.14, 0.34, 0.34, X(x), floor + 0.2, z, 0.22);
    ball(bag, "seat", 0.07, 0.08, 0.11, X(x + 0.06), floor + 0.4, z, 10);
    if (b.headrest || b.folded) { const px = c1 + 0.2; ball(bag, "paint", 0.3, 0.1, 0.19, X(px), F.topY(px, z) - 0.005, z, 16); }
  }
  const sw = new THREE.TorusGeometry(0.13, 0.022, 6, 18); sw.rotateY(PI / 2); sw.rotateZ(-0.35); sw.translate(X(c0 + 0.22), floor + 0.25, W * 0.32); bag.geom("trim", sw);
  if (b.folded && !b.headrest) { const x = c1 + 0.14; ball(bag, "seat", 0.2, 0.09, S.plan(x) * 0.66, X(x), F.topY(x, 0) - 0.005, 0, 18); }
  if (b.screen && !b.screenless) {                 // windscreen: frame tube and pane
    const x0 = b.screen + 0.04, low = b.lowScreen;
    const x1 = b.screenTop ? b.screenTop[0] - 0.05 : x0 + (low ? 0.16 : 0.34), y1 = b.screenTopY || F.topY(x0, 0) + (low ? 0.17 : 0.36);
    const zb = S.plan(x0) * (low ? 0.62 : 0.76), zt = zb * 0.86, y0 = F.topY(x0, zb);
    const frame = [[X(x0), y0, zb], [X(x1), y1 - 0.02, zt], [X(x1 + 0.04), y1, zt * 0.7], [X(x1 + 0.05), y1 + 0.005, 0], [X(x1 + 0.04), y1, -zt * 0.7], [X(x1), y1 - 0.02, -zt], [X(x0), y0, -zb]];
    tube(bag, b.chrome ? "chrome" : "trim", frame, 0.026, 40);
    patch(bag, "pane", (p, q) => { const t = (q + 1) / 2; return [X(lerp(x0 - 0.03, x1, t) + 0.05 * t * p * p), lerp(F.topY(x0 - 0.03, p * zb), y1, t), p * lerp(zb, zt, t)]; }, { nu: 8, nv: 3 });
  }
  if (b.hoop) for (const s of [1, -1]) { const x = c1 + 0.06, y = F.topY(x, W * 0.32) - 0.02, z = s * W * 0.32;
    tube(bag, "chrome", [[X(x), y, z - 0.14], [X(x), y + 0.22, z - 0.1], [X(x), y + 0.25, z], [X(x), y + 0.22, z + 0.1], [X(x), y, z + 0.14]], 0.028, 20); }
}

function wings(bag, S, look, D) {
  const b = S.b, L = S.L, X = x => L / 2 - x, F = D.F, W = S.half, w = look.wing;
  const paint = look.carbon || look.blackWing ? "trim" : look.accent ? "accent" : look.two && look.twoMode === "rear" ? "two" : "paint";
  const tailY = F.topY(L - 0.2, 0);
  const plank = (slot, x, y, chord, th, half, tilt) => {   // aerofoil blade
    const c = chord, pts = [[0, 0], [0.12 * c, th * 0.75], [0.45 * c, th], [c, th * 0.55], [c, 0.1 * th], [0.4 * c, -th * 0.35]];
    const t = tilt || 0.1;
    slab(bag, slot, pts.map(([u, v]) => [X(x) - u * Math.cos(t) + v * Math.sin(t), y + u * Math.sin(t) + v * Math.cos(t)]).reverse(), -half, half, 0.008);
  };
  const strut = (slot, x, y0, y1, z, chord) => slab(bag, slot, [[X(x), y0], [X(x + chord), y0], [X(x + chord + 0.09), y1], [X(x + 0.07), y1]].reverse(), z - 0.018, z + 0.018, 0.004);
  if (w === "gt") {
    const x = L - 0.42, y = tailY + 0.3 - (b.roof && b.roof[b.roof.length - 1][0] > L - 0.4 ? 0.02 : 0);
    plank(paint, x, y, 0.34, 0.035, W * 0.86, 0.1);
    for (const s of [1, -1]) { strut("trim", x, F.topY(x + 0.1, W * 0.4) - 0.04, y + 0.02, s * W * 0.42, 0.1); box(bag, "trim", 0.36, 0.16, 0.018, X(x + 0.19), y + 0.02, s * W * 0.87); }
  } else if (w === "whale") {
    const x = L - 0.66, y = F.topY(x, 0);
    slab(bag, paint, [[X(x), y - 0.03], [X(L + 0.02), y + 0.07], [X(L), y + 0.02], [X(L - 0.2), F.topY(L - 0.2, 0) - 0.05]].reverse(), -W * 0.6, W * 0.6, 0.012);
    box(bag, "trim", 0.1, 0.045, W * 1.22, X(L - 0.03), y + 0.08, 0, 0.12);
  } else if (w === "duck") {
    const x = L - 0.5, y = F.topY(x, 0) - 0.02;
    slab(bag, look.blackWing ? "trim" : look.accent ? "accent" : "paint", [[X(x), y], [X(L - 0.02), F.topY(L - 0.05, 0) + 0.17], [X(L), F.topY(L - 0.05, 0) + 0.1], [X(L - 0.12), F.topY(L - 0.12, 0) - 0.04]].reverse(), -W * 0.58, W * 0.58, 0.012);
  } else if (w === "tall") {
    const x = L - 0.42, y = tailY + 0.68;
    plank(paint, x, y, 0.36, 0.045, W * 0.98, 0.06);
    for (const s of [1, -1]) slab(bag, paint, [[X(x - 0.34), tailY - 0.05], [X(x + 0.08), tailY - 0.05], [X(x + 0.33), y + 0.03], [X(x + 0.1), y + 0.03]].reverse(), s * W * 0.86 - 0.03, s * W * 0.86 + 0.03);
  } else if (w === "lmp") {
    const x = L - 0.3, y = Math.max(tailY + 0.34, 1.0);
    plank(paint, x, y, 0.36, 0.035, W * 0.94, 0.1);
    for (const s of [1, -1]) {
      slab(bag, paint, [[X(L - 0.62), F.topY(L - 0.6, W * 0.9) - 0.1], [X(L + 0.04), tailY - 0.14], [X(L + 0.08), y + 0.11], [X(L - 0.28), y + 0.11]].reverse(), s * W * 0.95 - 0.014, s * W * 0.95 + 0.014, 0.005);
      strut("trim", L - 0.36, tailY - 0.06, y, s * W * 0.2, 0.09);
    }
    if (look.fin) { const x0 = b.rs[0] - 0.1; slab(bag, paint, [[X(x0), F.topY(x0, 0) - 0.04], [X(L - 0.2), tailY - 0.04], [X(L - 0.2), y - 0.06], [X(x0 + 0.5), F.topY(x0 + 0.1, 0) + 0.03]].reverse(), -0.014, 0.014, 0.004); }
    box(bag, "dark", 0.34, 0.1, 0.16, X(b.rs[0] - 0.2), F.topY(b.rs[0] - 0.2, 0) + 0.02, 0);
  } else if (w === "integrated") {                       // F40
    const y = tailY + 0.26, x = L - 0.34;
    plank("paint", x, y, 0.36, 0.05, W * 0.93, 0.03);
    for (const s of [1, -1]) slab(bag, "paint", [[X(x - 0.35), F.topY(x - 0.35, W * 0.88) - 0.08], [X(L - 0.02), tailY - 0.08], [X(L), y + 0.05], [X(x + 0.02), y + 0.05]].reverse(), s * W * 0.9 - 0.035, s * W * 0.9 + 0.035);
  } else if (w === "v") {
    const x = L - 0.55, y = tailY + 0.3;
    plank(paint, x, y, 0.32, 0.035, W * 0.8, 0.08);
    for (const s of [1, -1]) strut(paint, x, tailY - 0.05, y + 0.01, s * W * 0.42, 0.12);
  } else if (w === "swan") {                            // hung from above: 992 GT3, GT3 RS, GT3 racers
    const x = L - 0.4, y = tailY + (b.bigWing ? 0.33 : 0.27);
    plank(look.wingPaint ? "paint" : "trim", x, y, 0.36, 0.035, W * 0.92, 0.1);
    if (b.bigWing) plank("trim", x + 0.27, y + 0.09, 0.16, 0.025, W * 0.92, 0.35);
    for (const s of [1, -1]) { tube(bag, "trim", [[X(x - 0.12), F.topY(x - 0.12, W * 0.4) - 0.03, s * W * 0.4], [X(x - 0.02), y + 0.02, s * W * 0.4], [X(x + 0.14), y + 0.075, s * W * 0.4], [X(x + 0.2), y + 0.05, s * W * 0.4]], 0.018, 14); box(bag, "trim", 0.4, 0.2, 0.018, X(x + 0.2), y + 0.0, s * W * 0.93); }
  } else if (w === "ped") {                             // body-colour wing on legs: Evo, STI, Supra, Escort
    const x = L - 0.36, y = tailY + 0.2;
    plank(paint, x, y, 0.27, 0.04, W * 0.78, 0.08);
    for (const s of [1, -1]) slab(bag, paint, [[X(x), tailY - 0.05], [X(L - 0.06), tailY - 0.05], [X(L - 0.08), y + 0.02], [X(x + 0.04), y + 0.02]].reverse(), s * W * 0.74 - 0.02, s * W * 0.74 + 0.02);
  } else if (w === "low") {                             // low full-width blade: Viper ACR look, F50 era, SV
    const x = L - 0.38, y = tailY + 0.13;
    plank(paint, x, y, 0.3, 0.035, W * 0.84, 0.1);
    for (const s of [1, -1]) strut(paint, x, tailY - 0.05, y + 0.01, s * W * 0.5, 0.1);
  } else if (w === "lip") {
    plank(paint, L - 0.26, F.topY(L - 0.16, 0) + 0.012, 0.22, 0.028, S.plan(L - 0.1) * 0.84, 0.2);
  } else if (w === "loop") {                             // 959
    const x = L - 0.5, y = tailY + 0.17;
    plank(paint, x, y, 0.4, 0.05, W * 0.8, 0.04);
    for (const s of [1, -1]) slab(bag, paint, [[X(x - 0.35), F.topY(x - 0.35, W * 0.75) - 0.06], [X(L - 0.04), tailY - 0.1], [X(L - 0.08), y + 0.04], [X(x + 0.04), y + 0.04]].reverse(), s * W * 0.76 - 0.05, s * W * 0.76 + 0.05, 0.02);
  } else if (b.spoiler) plank("trim", L - 0.3, tailY + 0.06, 0.24, 0.03, W * 0.8, 0.15);
}

/* ── painted markings: canvas textures on conforming patches ── */
function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4;
  return t;
}
function decalTex(kind, look) {
  if (kind === "num") return canvasTex(128, 128, g => {
    g.fillStyle = "#F4F3EE"; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill();
    g.fillStyle = "#101113"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = `800 ${look.number.length > 2 ? 62 : 82}px "Barlow Condensed","Arial Narrow",sans-serif`;
    g.fillText(look.number, 64, 69, 108);
  });
  const lv = look.livery, col = lv.color;
  return canvasTex(512, 192, (g, w, h) => {
    g.fillStyle = col;
    if (lv.type === "flames") {
      const flame = (y, len, th, fill) => { g.fillStyle = fill; g.beginPath(); g.moveTo(0, y - th);
        g.bezierCurveTo(len * 0.35, y - th * 1.5, len * 0.45, y + th * 0.3, len, y - th * 0.4);
        g.bezierCurveTo(len * 0.6, y + th * 0.3, len * 0.4, y + th * 1.3, 0, y + th); g.fill(); };
      flame(48, 400, 30, col); flame(100, 500, 34, col); flame(152, 360, 28, col);
      flame(56, 250, 15, "#FFE45A"); flame(104, 330, 17, "#FFE45A"); flame(150, 220, 13, "#FFE45A");
    } else if (lv.type === "shark") {
      g.fillStyle = "#F4F3EE"; g.beginPath(); g.moveTo(0, 70); g.quadraticCurveTo(200, 50, 330, 120); g.quadraticCurveTo(180, 185, 0, 150); g.fill();
      g.fillStyle = "#B5121B"; g.beginPath(); g.moveTo(0, 88); g.quadraticCurveTo(190, 78, 290, 120); g.quadraticCurveTo(170, 160, 0, 135); g.fill();
      g.fillStyle = "#F4F3EE"; for (let x = 8; x < 240; x += 28) { g.beginPath(); g.moveTo(x, 87); g.lineTo(x + 14, 112); g.lineTo(x + 28, 87); g.fill(); g.beginPath(); g.moveTo(x, 142); g.lineTo(x + 14, 118); g.lineTo(x + 28, 142); g.fill(); }
      g.beginPath(); g.arc(330, 55, 24, 0, 7); g.fill(); g.fillStyle = "#101113"; g.beginPath(); g.arc(324, 55, 10, 0, 7); g.fill();
    } else if (lv.type === "dots") {
      for (let x = 0; x < w; x += 22) for (let y = 0; y < h; y += 22) { const r = 9 * Math.max(0, x / w - 0.1); g.beginPath(); g.arc(x, y + (x / 22 % 2) * 11, r, 0, 7); g.fill(); }
    } else {
      const cols = lv.type === "m" ? ["#3FA9E0", "#1D3C8F", "#D81F2A"] : lv.type === "rainbow" ? ["#D81F2A", "#F08A1C", "#F6C500", "#2E9E4A", "#1D6FC0", "#5B3A9E"] : [col, col];
      let x = lv.type === "band" ? 190 : 140;
      const bw = lv.type === "rainbow" ? 38 : lv.type === "m" ? 52 : 120;
      cols.forEach((c, i) => {
        const wid = lv.type === "band" ? (i ? 34 : 130) : bw;
        g.fillStyle = c; g.beginPath(); g.moveTo(x, h); g.lineTo(x + wid, h); g.lineTo(x + wid + 150, 0); g.lineTo(x + 150, 0); g.fill();
        x += wid + (lv.type === "band" ? 22 : 0);
      });
    }
  });
}
function decals(bag, S, look) {
  const b = S.b, D = Painter(bag, S), L = S.L, belt = S.belt, lv = look.livery;
  const doorX = b.door ? (b.door[0] + (b.door2 ? b.door2 : b.door[1])) / 2 : (b.ax[0] + b.ax[1]) / 2;
  if (lv) for (const s of [1, -1]) {
    const flam = lv.type === "flames" || lv.type === "shark";
    const x0 = flam ? (lv.type === "shark" ? 0.1 : b.ax[0] - 0.35) : lv.type === "dots" ? doorX - 0.6 : b.ax[1] - 1.7;
    const x1 = flam ? Math.min(b.ax[1], x0 + 2.0) : Math.min(L - 0.1, lv.type === "dots" ? L - 0.3 : b.ax[1] + 0.35);
    D.side("livery", s, x0, x1, x => Math.max(S.lo(x), S.sill(x) + 0.05), x => belt(x) - 0.015, { nu: 40, nv: 8, off: 0.006, mirrorU: s > 0 });
    if (flam && lv.type === "flames") D.top("livery", 0.9, s * S.plan(0.9) * 0.45, 0.55, 0.22, { off: 0.007, nu: 16, nv: 6 });
  }
  if (look.number) {
    const sz = Math.min(0.3, (belt(doorX) - S.sill(doorX)) * 0.46), y = S.sill(doorX) + (belt(doorX) - S.sill(doorX)) * 0.53;
    for (const s of [1, -1]) D.side("num", s, doorX - sz, doorX + sz, y - sz, y + sz, { nu: 10, nv: 10, off: 0.014, disc: 0 });
    const hx = (b.ax[0] + (b.ws ? b.ws[0] : b.screen || 1.4)) / 2;
    if (b.ws || b.screen) patch(bag, "num", (p, q) => { const x = hx + p * 0.24, z = q * 0.24; return [L / 2 - x, D.F.topY(x, z) + 0.012 + (b.scoop ? b.scoop : 0), z]; }, { nu: 8, nv: 8 });
  }
}

/* ── wheels ── */
function wheelSlots(rimStyle, r, premium, lod) {
  const hi = lod === "hi";
  const bag = new Bag(), tw = r * 0.76, lo = !hi, far = lod === "far", rr = r * (rimStyle === "steel" ? 0.6 : 0.69), seg = far ? 8 : lo ? 12 : 36;
  const lathe = (slot, prof, s) => { const g = new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(p[0], p[1])), s || seg); g.rotateX(PI / 2); bag.geom(slot, g); };
  const h = tw / 2;
  if (far) {
    lathe("tyre", [[rr, -h], [r, -h + 0.04], [r, h - 0.04], [rr, h]]);
    lathe("rim", [[rr, h], [0.001, h - 0.03]]);
    return bag.geometries();
  }
  lathe("tyre", lo ? [[rr, -h], [r - 0.03, -h], [r, -h + 0.045], [r, h - 0.045], [r - 0.03, h], [rr, h]]
    : [[rr, -h], [r - 0.04, -h], [r - 0.012, -h + 0.012], [r, -h + 0.045], [r, h - 0.045], [r - 0.012, h - 0.012], [r - 0.04, h], [rr, h]]);
  lathe("rim", lo ? [[rr + 0.004, h - 0.03], [rr - 0.02, h + 0.006], [rr - 0.036, h - 0.06]]
    : [[rr + 0.004, h - 0.03], [rr + 0.002, h + 0.002], [rr - 0.02, h + 0.008], [rr - 0.034, h - 0.008], [rr - 0.036, h - 0.06]]);   // lip
  lathe("well", lo ? [[rr - 0.036, h - 0.06], [0.001, h - 0.075]] : [[rr - 0.036, h - 0.06], [rr - 0.04, h - 0.12], [0.001, h - 0.12]]);
  if (lo) {
    lathe("rim", [[rr - 0.03, h - 0.03], [rr * 0.45, h - 0.05], [0.001, h - 0.012]]);
    return bag.geometries();
  }
  const zf = h - 0.045, face = rr - 0.03;
  const spoke = (ang, w0, w1, r0, r1, z, twist) => {
    const sh = new THREE.Shape([new THREE.Vector2(r0, -w0), new THREE.Vector2(r1, -w1 + (twist || 0)), new THREE.Vector2(r1, w1 + (twist || 0)), new THREE.Vector2(r0, w0)]);
    const g = new THREE.ExtrudeGeometry(sh, { depth: 0.02, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.008, bevelSegments: 1 });
    g.translate(0, 0, z - 0.01); g.rotateZ(ang); bag.geom("rim", g);
  };
  const each = (n, fn) => { for (let i = 0; i < n; i++) fn((i / n) * PI * 2 + 0.3, i); };
  if (rimStyle === "five") each(5, a => spoke(a, r * 0.085, r * 0.15, 0.03, face, zf));
  else if (rimStyle === "split") each(5, a => { spoke(a - 0.1, r * 0.04, r * 0.05, 0.03, face, zf, -r * 0.05); spoke(a + 0.1, r * 0.04, r * 0.05, 0.03, face, zf, r * 0.05); });
  else if (rimStyle === "ten") each(10, a => spoke(a, r * 0.04, r * 0.05, 0.03, face, zf));
  else if (rimStyle === "mesh") each(8, a => { spoke(a, r * 0.025, r * 0.025, 0.04, face, zf, r * 0.2); spoke(a, r * 0.025, r * 0.025, 0.04, face, zf, -r * 0.2); });
  else if (rimStyle === "wire") { each(28, (a, i) => spoke(a, 0.004, 0.004, 0.04, face, zf - (i % 2) * 0.025, (i % 2 ? 1 : -1) * r * 0.16));
    box(bag, "rim", 0.19, 0.03, 0.025, 0, 0, h + 0.006, 0.5); }
  else if (rimStyle === "turbofan") { lathe("rim", [[face, h - 0.035], [rr * 0.5, h - 0.012], [0.001, h - 0.012]]);
    each(12, a => { const g = new THREE.BoxGeometry(rr * 0.42, 0.016, 0.01); g.rotateZ(0.5); g.translate(rr * 0.62, 0, h - 0.008); g.rotateZ(a); bag.geom("well", g); }); }
  else if (rimStyle === "steel") { lathe("rim", [[face, h - 0.05], [rr * 0.55, h - 0.022], [rr * 0.36, h - 0.04], [rr * 0.2, h - 0.01], [0.001, h - 0.005]]);
    each(6, a => { const g = new THREE.CircleGeometry(rr * 0.17, 12); g.translate(rr * 0.66, 0, h - 0.02); g.rotateZ(a); bag.geom("well", g); }); }
  else if (rimStyle === "cap" || rimStyle === "disc5") { lathe("rim", [[face, h - 0.05], [rr * 0.56, h - 0.045], [rr * 0.5, h - 0.02], [rr * 0.25, h + 0.012], [0.001, h + 0.018]]);
    each(rimStyle === "cap" ? 10 : 6, a => { const g = new THREE.CircleGeometry(rr * 0.085, 8); g.translate(rr * 0.72, 0, h - 0.043); g.rotateZ(a); bag.geom("well", g); }); }
  lathe("rim", [[r * 0.14, h - 0.06], [r * 0.13, h - 0.028], [r * 0.08, h - 0.016], [0.001, h - 0.012]], 16);
  each(5, a => { const g = new THREE.CircleGeometry(0.011, 6); g.translate(r * 0.085, 0, h - 0.005); g.rotateZ(a); bag.geom("well", g); });
  const disc = new THREE.CylinderGeometry(rr * 0.76, rr * 0.76, 0.02, 24); disc.rotateX(PI / 2); disc.translate(0, 0, h - 0.105); bag.geom("disc", disc);
  if (premium) { const c = new THREE.RingGeometry(rr * 0.5, rr * 0.8, 10, 1, 2.3, 1.2); c.translate(0, 0, h - 0.088); bag.geom("caliper", c); }
  return bag.geometries();
}
const wheelCache = new Map();
function wheelGeo(style, r, premium, lod) {
  const k = [style, r.toFixed(3), +premium, lod].join("|");
  let v = wheelCache.get(k); if (!v) wheelCache.set(k, v = wheelSlots(style, r, premium, lod));
  return v;
}
function addWheel(bag, geo, x, y, z, flip) {
  for (const k in geo) {
    const g = geo[k].clone(); if (flip) g.rotateY(PI); g.translate(x, y, z); bag.geom(k, g);
  }
}

/* ───────────────────────── 5b. game copy: the five race cars, with a hand-shaped nose, tail and wing ─────────────────────────
   Only bodies with b.game use this. Flat outlines ([u,v] loops, holes allowed) are laid on the curved body:
   rear/front [z,y], side [x,y], top [z,x]; "off" lifts them off the surface, "depth" gives them an edge going in. */
const rect = (u0, v0, u1, v1) => [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];
const ell = (cu, cv, ru, rv, n) => { const o = []; for (let i = 0; i < n; i++) { const a = (i + 0.5) / n * PI * 2; o.push([cu + ru * Math.cos(a), cv + rv * Math.sin(a)]); } return o; };
const mir = (pts, s) => pts.map(p => [p[0] * s, p[1]]);
/* a line of even width along a path */
function ribbon(path, w, w1) {
  const a = [], b = [], n = path.length;
  path.forEach((p, i) => {
    const q = path[Math.max(0, i - 1)], r = path[Math.min(n - 1, i + 1)], dx = r[0] - q[0], dy = r[1] - q[1], l = Math.hypot(dx, dy) || 1, h = (w1 === undefined ? w : lerp(w, w1, i / (n - 1))) / 2;
    a.push([p[0] - dy / l * h, p[1] + dx / l * h]); b.unshift([p[0] + dy / l * h, p[1] - dx / l * h]);
  });
  return a.concat(b);
}
function sheet(bag, slot, loops, map, ref, o) {
  o = o || {};
  if (!Array.isArray(loops[0][0])) loops = [loops];
  const k = bag.coarse ? 3.8 : 1, du = (o.du || 0.09) * k, dv = (o.dv || 0.5) * k, off = o.off || 0, edges = [], us = [];
  for (const lp of loops) lp.forEach((p, i) => { const q = lp[(i + 1) % lp.length]; us.push(p[0]); if (Math.abs(p[0] - q[0]) > 1e-6) edges.push(p[0] < q[0] ? [p, q] : [q, p]); });
  us.sort((a, b) => a - b);
  const U = [us[0]];
  for (const u of us) { const last = U[U.length - 1], gap = u - last; if (gap < 1e-4) continue; const n = Math.ceil(gap / du - 1e-6); for (let i = 1; i <= n; i++) U.push(last + gap * i / n); }
  const nrm = (u, v) => {
    const e = 0.004, a = map(u - e, v, off), b = map(u + e, v, off), c = map(u, v - e, off), d = map(u, v + e, off);
    const x1 = b[0] - a[0], y1 = b[1] - a[1], z1 = b[2] - a[2], x2 = d[0] - c[0], y2 = d[1] - c[1], z2 = d[2] - c[2];
    let n = [y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2]; const l = Math.hypot(n[0], n[1], n[2]) || 1, f = (n[0] * ref[0] + n[1] * ref[1] + n[2] * ref[2] < 0 ? -1 : 1) / l;
    return [n[0] * f, n[1] * f, n[2] * f];
  };
  const tri = (a, b, c, na, nb, nc) => {                       // wind it so the front faces the normal
    const x1 = b[0] - a[0], y1 = b[1] - a[1], z1 = b[2] - a[2], x2 = c[0] - a[0], y2 = c[1] - a[1], z2 = c[2] - a[2];
    const d = (y1 * z2 - z1 * y2) * na[0] + (z1 * x2 - x1 * z2) * na[1] + (x1 * y2 - y1 * x2) * na[2];
    bag.put(slot, a, na); if (d >= 0) { bag.put(slot, b, nb); bag.put(slot, c, nc); } else { bag.put(slot, c, nc); bag.put(slot, b, nb); }
  };
  const at = (e, u) => lerp(e[0][1], e[1][1], (u - e[0][0]) / (e[1][0] - e[0][0]));
  for (let i = 0; i < U.length - 1; i++) {
    const u0 = U[i], u1 = U[i + 1], um = (u0 + u1) / 2;
    const cr = edges.filter(e => e[0][0] <= um && e[1][0] >= um).sort((a, b) => at(a, um) - at(b, um));
    for (let c = 0; c + 1 < cr.length; c += 2) {
      const a0 = at(cr[c], u0), a1 = at(cr[c], u1), b0 = at(cr[c + 1], u0), b1 = at(cr[c + 1], u1), n = Math.max(1, Math.ceil(Math.max(b0 - a0, b1 - a1) / dv));
      for (let j = 0; j < n; j++) {
        const q = [[u0, lerp(a0, b0, j / n)], [u1, lerp(a1, b1, j / n)], [u0, lerp(a0, b0, (j + 1) / n)], [u1, lerp(a1, b1, (j + 1) / n)]], p = q.map(w => map(w[0], w[1], off)), m = q.map(w => nrm(w[0], w[1]));
        tri(p[0], p[1], p[2], m[0], m[1], m[2]); tri(p[1], p[3], p[2], m[1], m[3], m[2]);
      }
    }
  }
  if (!o.depth) return;
  const inside = (u, v) => { let c = 0; for (const e of edges) if (e[0][0] <= u && e[1][0] > u && at(e, u) < v) c++; return c & 1; };
  const wall = o.wall || slot, keep = slot; slot = wall;
  for (const lp of loops) lp.forEach((p, i) => {
    const q = lp[(i + 1) % lp.length], len = Math.hypot(q[0] - p[0], q[1] - p[1]); if (len < 1e-5) return;
    const m = Math.max(1, Math.ceil(len / (du * 1.5))), nu = -(q[1] - p[1]) / len, nv = (q[0] - p[0]) / len, um = (p[0] + q[0]) / 2, vm = (p[1] + q[1]) / 2, sg = inside(um + nu * 0.002, vm + nv * 0.002) ? -1 : 1;
    const e = 0.004, o0 = map(um, vm, off), o1 = map(um + nu * sg * e, vm + nv * sg * e, off), l = Math.hypot(o1[0] - o0[0], o1[1] - o0[1], o1[2] - o0[2]) || 1, n = [(o1[0] - o0[0]) / l, (o1[1] - o0[1]) / l, (o1[2] - o0[2]) / l];
    for (let j = 0; j < m; j++) {
      const a = [lerp(p[0], q[0], j / m), lerp(p[1], q[1], j / m)], b = [lerp(p[0], q[0], (j + 1) / m), lerp(p[1], q[1], (j + 1) / m)];
      const A = map(a[0], a[1], off), B2 = map(b[0], b[1], off), C = map(a[0], a[1], off - o.depth), D2 = map(b[0], b[1], off - o.depth);
      tri(A, B2, C, n, n, n); tri(B2, D2, C, n, n, n);
    }
  });
  slot = keep;
}
const RIM = 0.035;                                              // radius of the rounded edge round nose and tail
function Kit(bag, S, hi) {
  const L = S.L, X = x => L / 2 - x, F = surfaces(S), coarse = !hi;
  const rearX = (z, y) => S.tailF(z, y) + RIM, noseX = (z, y) => S.noseF(z, y) - RIM;
  const maps = {
    rear: (u, v, o) => [X(rearX(u, v) + o), v, u], front: (u, v, o) => [X(noseX(u, v) - o), v, u],
    top: (u, v, o) => { const y = F.topY(v, u); return [X(S.wx(v, y, u)), y + o, u]; },
  };
  const edgeY = z => S.sill(L) + S.corner(L, z, S.sill(L)) + 0.004;
  const above = l => {
    if (!l.some(p => p[1] < edgeY(p[0]) + 0.16)) return l;
    const o = [];
    l.forEach((p, i) => { const q = l[(i + 1) % l.length], n = Math.min(p[1], q[1]) < edgeY(0.9) ? Math.ceil(Math.abs(q[0] - p[0]) / (coarse ? 0.22 : 0.08)) : 1; for (let k = 0; k < Math.max(1, n); k++) { const z = lerp(p[0], q[0], k / Math.max(1, n)), y = lerp(p[1], q[1], k / Math.max(1, n)); o.push([z, Math.max(y, edgeY(z))]); } });
    return o;
  };
  const K = {
    X, F, coarse, rearX, noseX, glow: bag.glow || (bag.glow = []),
    /* nothing on the tail hangs below its lower edge, which rises towards the corners */
    rear: (slot, loops, off, depth, o) => sheet(bag, slot, (Array.isArray(loops[0][0]) ? loops : [loops]).map(l => above(l)), maps.rear, [-1, 0, 0], Object.assign({ off, depth }, o)),
    front: (slot, loops, off, depth, o) => sheet(bag, slot, loops, maps.front, [1, 0, 0], Object.assign({ off, depth }, o)),
    top: (slot, loops, off, depth, o) => sheet(bag, slot, loops, maps.top, [0, 1, 0], Object.assign({ off: off === undefined ? 0.008 : off, depth, dv: 0.09, du: 0.07 }, o)),
    side: (s, slot, loops, off, depth, o) => sheet(bag, slot, loops, (u, v, d) => { const z = S.sideZ(u, v) + d; return [X(S.wx(u, v, z)), v, s * z]; }, [0, 0, s], Object.assign({ off: off === undefined ? 0.008 : off, depth, dv: 0.07, du: 0.08 }, o)),
    both: fn => { fn(1); fn(-1); },
    /* outline of the nose (0) or tail (1) opening, optionally pulled in by m metres */
    outline(end, m) {
      const r = S.rim(end), n = [];
      for (const p of r) n.push([Math.max(0, p[0] - (m || 0)), p[1]]);
      const y0 = n[0][1] + (m || 0), top = n.map(p => [p[0], clamp(p[1], y0, Math.max(y0 + 0.01, p[1] - (p[1] > y0 + 0.1 ? m || 0 : 0)))]);
      const z1 = top[0][0], low = []; if (end) for (let i = 1, k = coarse ? 8 : 18; i < k; i++) { const z = lerp(-z1, z1, i / k); low.push([z, Math.min(edgeY(z), top[0][1])]); }
      return top.concat(top.slice(0, -1).reverse().map(p => [-p[0], p[1]]), low);
    },
    /* painted surround with openings; an opening may run out through the bottom edge */
    frame(end, holes, depth) {
      const out = K.outline(end); let y0 = 9; for (const p of out) y0 = Math.min(y0, p[1]);
      K[end ? "rear" : "front"]("paint", [out, ...holes.map(h => end ? h : h.map(p => [p[0], Math.max(y0, p[1])]))], 0, depth, { wall: "dark" });
    },
    /* thin bars clipped to an outline: reads as a grille */
    slats(where, slot, loop, n, th, off) {
      let y0 = 9, y1 = -9; for (const p of loop) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
      if (coarse) n = Math.ceil(n / 2);
      for (let i = 0; i < n; i++) {
        const y = lerp(y0, y1, (i + 0.5) / n), xs = [];
        loop.forEach((p, k) => { const q = loop[(k + 1) % loop.length]; if ((p[1] <= y) !== (q[1] <= y)) xs.push(lerp(p[0], q[0], (y - p[1]) / (q[1] - p[1]))); });
        xs.sort((a, b) => a - b);
        for (let k = 0; k + 1 < xs.length; k += 2) if (xs[k + 1] - xs[k] > 0.02) K[where](slot, rect(xs[k], y - th / 2, xs[k + 1], y + th / 2), off, 0, { du: 0.16 });
      }
    },
    /* open pipe pointing back, end flush with the tail + out */
    pipe(z, y, r, len, out, slot, sy) {
      const x = rearX(z, y) + out, g = new THREE.LatheGeometry([[r * 0.97, 0], [r, len - 0.012], [r * 0.95, len], [r * 0.86, len - 0.004], [r * 0.82, len * 0.35]].map(p => new THREE.Vector2(p[0], p[1])), coarse ? 8 : 24);
      g.scale(1, 1, 1); g.rotateZ(PI / 2); if (sy) g.scale(1, 1, sy); g.translate(X(x - len), y, z); bag.geom(slot || "pipe", g);
      const d = new THREE.CircleGeometry(r * 0.84, coarse ? 8 : 20); d.rotateY(-PI / 2); if (sy) d.scale(1, 1, sy); d.translate(X(x - len * 0.6), y, z); bag.geom("well", d);
    },
    /* flat part standing along the car, cut from a side outline [x,y] */
    fin(slot, pts, z, th) {
      if (!coarse) return slab(bag, slot, pts.map(p => [X(p[0]), p[1]]), z - th / 2, z + th / 2, Math.min(0.004, th / 3));
      const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p => new THREE.Vector2(X(p[0]), p[1]))), { depth: th, bevelEnabled: false, steps: 1 }); g.translate(0, 0, z - th / 2); bag.geom(slot, g);
    },
    /* wing blade: curved section swept across the car. droop bends the tips, sweep pulls them back */
    blade(slot, x, y, chord, half, tilt, o) {
      o = o || {};
      const n = coarse ? 4 : 24, th = o.th || 0.03, cs = [[0, 0.1], [0.06, 0.55], [0.25, 1], [0.55, 0.85], [1, 0.12], [1, 0], [0.55, 0.1], [0.2, -0.15]], tris = [], c = Math.cos(tilt), s = Math.sin(tilt);
      const at = (i, j) => { const u = i / n * 2 - 1, q = cs[j % cs.length], a = q[0] * chord, h = q[1] * th - (o.camber || 0.03) * 4 * q[0] * (1 - q[0]) * chord * 2; return [X(x + a * c - h * s + (o.sweep || 0) * u * u), y + a * s + h * c + (o.droop || 0) * Math.pow(Math.abs(u), o.pow || 2), u * half]; };
      for (let i = 0; i < n; i++) for (let j = 0; j < cs.length; j++) { const a = at(i, j), b = at(i + 1, j), d = at(i, j + 1), e = at(i + 1, j + 1); tris.push([a, b, d, slot], [b, e, d, slot]); }
      bag.piece(tris, 40);
    },
    /* the under-tail: a ramp between the rear wheels with upright fins */
    diffuser(o) {
      if (coarse) o.n = Math.min(5, o.n);
      const x0 = S.b.ax[1] + 0.14, x1 = L + RIM + (o.out || 0.02), y0 = 0.12, y1 = o.y, w = o.w, slot = o.slot || "carbon", xs = x1 - 0.42;
      K.fin("dark", [[x0, y0], [xs, lerp(y0, y1, 0.45)], [x1, y1 - 0.012], [x1, y1 + 0.012], [xs, y1 + 0.1], [x0, y1 + 0.12]], 0, w * 2);
      K.fin(slot, [[x1 - 0.05, y1 - 0.012], [x1 + 0.006, y1 - 0.004], [x1 + 0.006, y1 + 0.014], [x1 - 0.05, y1 + 0.016]], 0, w * 2 + 0.02);        // crisp trailing edge
      for (let i = 0; i < o.n; i++) {
        const n = o.n, z = lerp(-w, w, i / (n - 1)), edge = i === 0 || i === o.n - 1, low = edge ? 0.2 : 0.22;
        K.fin(slot, [[x0 + 0.1, 0.1], [x0 + 0.1, 0.2], [x1 - 0.02, y1 + (edge ? 0.03 : 0)], [x1 + (edge ? 0.015 : -0.01), y1 - 0.02], [x1 - (edge ? 0.05 : 0.10), low + 0.03], [x1 - 0.16, low], [x1 - 0.4, low - 0.07]], z, edge ? 0.026 : 0.014);
      }
    },
    lens(loops, off, core) { K.rear("tail", loops, off, 0.012); if (core && hi) K.rear("tail2", core, off + 0.004); else if (core) K.rear("tail2", core, off + 0.006); },
    /* short word in plain strokes on the tail, centred on z, h high */
    text(str, z, y, h, slot, off) {
      if (coarse) return; const w = h * 0.55, adv = h * 0.78; let at = z - (str.length - 1) * adv / 2 - w / 2;
      for (const c of str) { for (const st of STROKES[c] || []) K.rear(slot, ribbon(st.map(([u, v]) => [at + u * w, y + v * h]), h * 0.16), off); at += adv; }
    },
    halo(z, y, rz, ry) { K.glow.push([X(rearX(z, y) + 0.06), y, z, rz, ry]); },
  };
  return K;
}
const STROKES = { G: [[[1, 0.85], [0.75, 1], [0.2, 1], [0, 0.8], [0, 0.2], [0.2, 0], [0.8, 0], [1, 0.2], [1, 0.48], [0.55, 0.48]]], T: [[[0, 1], [1, 1]], [[0.5, 1], [0.5, 0]]], 6: [[[0.95, 1], [0.3, 0.95], [0, 0.6], [0, 0.2], [0.2, 0], [0.8, 0], [1, 0.2], [1, 0.42], [0.8, 0.58], [0.05, 0.55]]], 3: [[[0, 1], [0.8, 1], [1, 0.85], [1, 0.65], [0.8, 0.53], [0.3, 0.53]], [[0.8, 0.53], [1, 0.4], [1, 0.15], [0.8, 0], [0, 0]]] };
/* upper-case S and V as outlines, x running to the right, 1 high */
const LETTERS = { S: [[0, 0], [0.62, 0], [0.7, 0.08], [0.7, 0.5], [0.62, 0.58], [0.22, 0.58], [0.22, 0.8], [0.7, 0.8], [0.7, 1], [0.08, 1], [0, 0.92], [0, 0.46], [0.08, 0.38], [0.48, 0.38], [0.48, 0.2], [0, 0.2]],
  V: [[0.28, 0], [0.5, 0], [0.8, 1], [0.57, 1], [0.39, 0.32], [0.22, 1], [0, 1]] };

/* far cars: a dark dish with five plain spokes instead of the bare cone */
function gameWheelLo(geo, r) {
  const h = r * 0.38, rr = r * 0.69, bag = new Bag(), z = h - 0.02;
  for (const k in geo) if (k !== "rim") bag.slots[k] = null;
  for (let i = 0; i < 5; i++) { const a = i / 5 * PI * 2, c = Math.cos(a), s = Math.sin(a), p = (u, v) => [c * u - s * v, s * u + c * v, z], q = [p(0.02, -r * 0.09), p(rr - 0.02, -r * 0.12), p(rr - 0.02, r * 0.12), p(0.02, r * 0.09)]; for (const k of [0, 1, 2, 0, 2, 3]) (bag.put("rim", q[k], [0, 0, 1])); }
  for (let i = 0; i < 12; i++) { const a = i / 12 * PI * 2, b = (i + 1) / 12 * PI * 2, q = [[rr - 0.03, a], [rr + 0.004, a], [rr + 0.004, b], [rr - 0.03, b]].map(([u, t]) => [u * Math.cos(t), u * Math.sin(t), h + 0.004]); for (const k of [0, 1, 2, 0, 2, 3]) bag.put("rim", q[k], [0, 0, 1]); }
  const disc = new THREE.CircleGeometry(rr, 12); disc.translate(0, 0, h - 0.05); bag.geom("dish", disc);
  const out = {}; for (const k in geo) if (k === "tyre") out[k] = geo[k];
  for (const k in bag.slots) if (!bag.slots[k]) delete bag.slots[k];
  const mine = bag.geometries(); out.rim = mine.rim; out.well = mine.dish; return out;
}

const GAME = {
  /* Koenigsegg One:1 */
  one1(K, S, hi, bag) {
    const L = S.L, ax = S.b.ax;
    /* tail: silver surround, carbon panel set in, ring lights in dark bowls, one big central pipe */
    const low = [[-0.60, 0.40], [-0.55, 0.545], [0.55, 0.545], [0.60, 0.40]], panel = [[-0.80, 0.79], [-0.83, 0.69], [-0.72, 0.60], [-0.34, 0.585], [0.34, 0.585], [0.72, 0.60], [0.83, 0.69], [0.80, 0.79], [0.5, 0.825], [-0.5, 0.825]];
    const out = K.outline(1);
    K.rear("dark", out, -0.13);
    K.frame(1, [panel, low], 0.05);
    K.rear("carbon", panel, -0.05); K.slats("rear", "slat", [[-0.5, 0.62], [-0.5, 0.79], [0.5, 0.79], [0.5, 0.62]], 5, 0.012, -0.035);
    K.rear("orange", ribbon([[-0.74, 0.588], [-0.34, 0.572], [0.34, 0.572], [0.74, 0.588]], 0.009), 0.004);
    K.both(s => {
      K.rear("dark", ell(s * 0.665, 0.70, 0.105, 0.088, hi ? 24 : 10), -0.03, 0.02);
      K.lens([ell(s * 0.665, 0.70, 0.092, 0.076, hi ? 28 : 10), ell(s * 0.665, 0.70, 0.052, 0.040, hi ? 28 : 10)], -0.012, [ell(s * 0.665, 0.70, 0.080, 0.065, hi ? 28 : 10), ell(s * 0.665, 0.70, 0.068, 0.054, hi ? 28 : 10)]);
      K.rear("lens", ell(s * 0.665, 0.70, 0.028, 0.022, hi ? 14 : 6), -0.02);
      K.halo(s * 0.665, 0.70, 0.2, 0.17);
      /* outlet and carbon corner under the light */
      K.rear("dark", [[s * 0.66, 0.44], [s * 0.70, 0.55], [s * 0.86, 0.60], [s * 0.88, 0.47]], 0.003);
    });
    K.rear("carbon", [low, ell(0, 0.475, 0.125, 0.105, 20)], -0.03, 0.05);
    K.pipe(0, 0.475, 0.092, 0.2, 0.05, "pipe", 1.12);
    K.diffuser({ w: 0.65, y: 0.365, n: 7, out: 0.04 });
    /* engine cover: carbon spine with louvres between silver shoulders */
    const x0 = 2.98, x1 = L - 0.14;
    K.top("carbon", [[-0.40, x0], [0.40, x0], [0.46, 3.6], [0.60, x1], [-0.60, x1], [-0.46, 3.6]], 0.007);
    for (let i = 0; i < 5; i++) K.top("well", rect(-0.24, 3.42 + i * 0.09, 0.24, 3.46 + i * 0.09), 0.012);
    K.both(s => { K.top("well", [[s * 0.52, 3.72], [s * 0.66, 3.80], [s * 0.70, 4.12], [s * 0.58, 4.10]], 0.009); K.top("orange", ribbon([[s * 0.415, x0], [s * 0.475, 3.6], [s * 0.615, x1]], 0.01), 0.009); });
    /* roof intake */
    K.fin("carbon", [[2.42, 1.13], [2.44, 1.205], [2.7, 1.21], [3.4, 1.02], [3.4, 0.95], [2.8, 1.08]], 0, 0.24); box(bag, "well", 0.014, 0.05, 0.19, K.X(2.425), 1.172, 0);
    /* wing hung from above on two swan necks */
    const wx = L - 0.42, wy = 1.165;
    K.blade("carbon", wx, wy, 0.32, 0.88, 0.1, { droop: -0.035, pow: 3, th: 0.032 }); K.blade("carbon", wx + 0.3, wy + 0.05, 0.13, 0.86, 0.42, { droop: -0.035, pow: 3, th: 0.018 });
    K.both(s => {
      K.fin("carbon", ribbon([[3.42, 0.93], [3.62, 1.08], [3.82, 1.21], [4.0, 1.255], [4.18, 1.235], [4.26, 1.185]], 0.085, 0.05), s * 0.36, 0.022);
      K.fin("carbon", [[wx - 0.06, 1.05], [wx - 0.03, 1.2], [L + 0.05, 1.27], [L + 0.07, 1.1], [L - 0.1, 1.0]], s * 0.885, 0.014);
      K.fin("orange", [[wx - 0.03, 1.2], [wx - 0.02, 1.208], [L + 0.05, 1.278], [L + 0.05, 1.27]], s * 0.885, 0.016);
    });
    /* sides: carbon intake behind the door, orange line on the sill */
    K.both(s => {
      const a = ax[1] - S.Ra - 0.03;
      K.side(s, "carbon", [[a - 0.72, 0.56], [a - 0.25, 0.42], [a, 0.40], [a, 0.80], [a - 0.2, 0.79]], 0.008);
      K.side(s, "well", [[a - 0.45, 0.555], [a - 0.18, 0.48], [a - 0.03, 0.47], [a - 0.03, 0.74], [a - 0.18, 0.73]], 0.013);
      K.side(s, "carbon", rect(ax[0] + S.Ra + 0.01, S.floor, a, S.floor + 0.10), 0.012, 0.02);
      K.side(s, "orange", rect(ax[0] + S.Ra + 0.01, S.floor + 0.105, a, S.floor + 0.122), 0.012);
    });
    /* nose */
    const nose = K.outline(0), mouth = [[0.25, 0.215], [0.29, 0.32], [0.52, 0.375], [0.665, 0.36], [0.645, 0.215]], mid = [[-0.20, 0.215], [-0.17, 0.27], [0.17, 0.27], [0.20, 0.215]];
    K.front("dark", nose, -0.12); K.frame(0, [mouth, mir(mouth, -1), mid], 0.06);
    K.both(s => { K.slats("front", "slat", mir(mouth, s), 4, 0.012, -0.05);
      K.top("dark", [[s * 0.60, 0.20], [s * 0.70, 0.17], [s * 0.80, 0.36], [s * 0.82, 0.62], [s * 0.74, 0.56], [s * 0.66, 0.36]], 0.008);
      K.top("lamp", ribbon([[s * 0.665, 0.215], [s * 0.735, 0.36], [s * 0.785, 0.56]], 0.022), 0.014); K.top("lens", ell(s * 0.70, 0.33, 0.03, 0.05, 12), 0.013);
      K.top("well", [[s * 0.30, 0.74], [s * 0.52, 0.70], [s * 0.54, 0.84], [s * 0.32, 0.94]], 0.012); });
    K.top("carbon", [[-0.16, 0.16], [0.16, 0.16], [0.34, 1.04], [-0.34, 1.04]], 0.007);
    box(bag, "carbon", 0.30, 0.022, 1.74, K.X(0.13), 0.135, 0); box(bag, "orange", 0.012, 0.024, 1.2, K.X(-0.022), 0.135, 0);
  },

  /* Mercedes-AMG GT 63 PRO */
  amg(K, S, hi, bag) {
    const L = S.L, ax = S.b.ax, out = K.outline(1), n = hi ? 1 : 0;
    const slot = [[0.27, 0.755], [0.27, 0.80], [0.55, 0.822], [0.80, 0.822], [0.835, 0.79], [0.80, 0.757], [0.52, 0.752]];
    const low = [[-0.74, 0.34], [-0.72, 0.49], [-0.50, 0.535], [0.50, 0.535], [0.72, 0.49], [0.74, 0.34]], plate = rect(-0.27, 0.60, 0.27, 0.715);
    K.rear("dark", out, -0.13);
    K.frame(1, [slot, mir(slot, -1), low, plate], 0.04);
    K.rear("dark", plate, -0.03); K.rear("plate", rect(-0.24, 0.612, 0.24, 0.70), -0.022);
    K.both(s => {
      K.rear("dark", mir(slot, s), -0.035);
      const a = [[s * 0.285, 0.765], [s * 0.285, 0.795], [s * 0.55, 0.814], [s * 0.79, 0.814], [s * 0.82, 0.79], [s * 0.79, 0.765], [s * 0.52, 0.760]];
      K.lens(a, -0.014, null);
      for (const [p, q] of [[0.31, 0.45], [0.49, 0.63], [0.67, 0.79]]) K.rear("tail2", rect(s * p, 0.779, s * q, 0.793), -0.008);
      for (const z of [0.36, 0.50, 0.64, 0.76]) K.halo(s * z, 0.788, 0.15, 0.09);
      K.rear("dark", [[s * 0.80, 0.545], [s * 0.815, 0.70], [s * 0.845, 0.70], [s * 0.865, 0.53]], 0.003);
      /* twin pipes each side */
      for (const z of [0.40, 0.545]) K.pipe(s * z, 0.435, 0.050, 0.16, 0.03, "chrome", 1.22);
    });
    K.rear("trim", low, -0.02, 0.05); K.text("GT 63", 0, 0.625, 0.062, "well", -0.017);
    K.rear("plate", [ell(0, 0.775, 0.045, 0.045, hi ? 20 : 8), ell(0, 0.775, 0.038, 0.038, hi ? 20 : 8)], 0.006); for (const a of [90, 210, 330]) K.rear("plate", ribbon([[0, 0.775], [0.04 * Math.cos(a * PI / 180), 0.775 + 0.04 * Math.sin(a * PI / 180)]], 0.011, 0.003), 0.006);
    K.rear("trim", [[-0.80, 0.342], [-0.80, 0.375], [0.80, 0.375], [0.80, 0.342]], 0.010, 0.03);
    K.diffuser({ w: 0.64, y: 0.315, n: 7, out: 0.0 });
    /* boot line and fixed wing on two stands */
    K.top("shut", ribbon([[-0.70, L - 0.10], [-0.64, L - 0.42], [0.64, L - 0.42], [0.70, L - 0.10]], 0.007), 0.004);
    const wx = L - 0.36, wy = 1.13;
    K.blade("carbon", wx, wy, 0.31, 0.80, 0.12, { droop: -0.05, pow: 4, th: 0.032 });
    K.both(s => { K.fin("carbon", [[L - 0.36, 0.93], [L - 0.30, 1.14], [L - 0.16, 1.16], [L - 0.16, 0.93]], s * 0.46, 0.022); K.fin("carbon", [[wx - 0.02, 1.02], [wx, 1.12], [wx + 0.32, 1.165], [wx + 0.34, 1.05]], s * 0.80, 0.014); });
    /* sides */
    K.both(s => {
      const a = ax[0] + S.Ra;
      K.side(s, "well", [[a + 0.04, 0.60], [a + 0.05, 0.77], [a + 0.34, 0.74], [a + 0.30, 0.66]], 0.008); K.side(s, "chrome", ribbon([[a + 0.06, 0.70], [a + 0.32, 0.70]], 0.008), 0.014);
      K.side(s, "trim", rect(a + 0.01, S.floor - 0.02, ax[1] - S.Ra - 0.01, S.floor + 0.07), 0.03, 0.05);
    });
    /* nose: upright-bar grille leaning back, wide lower intakes */
    const nose = K.outline(0), gr = [[-0.47, 0.335], [-0.41, 0.60], [-0.34, 0.625], [0.34, 0.625], [0.41, 0.60], [0.47, 0.335]], side = [[0.51, 0.26], [0.52, 0.40], [0.66, 0.46], [0.71, 0.42], [0.69, 0.26]], lip = [[-0.44, 0.215], [-0.46, 0.285], [0.46, 0.285], [0.44, 0.215]];
    K.front("dark", nose, -0.13); K.frame(0, [gr, side, mir(side, -1), lip], 0.06);
    const bars = hi ? 15 : 7; for (let i = 0; i < bars; i++) { const u = (i + 0.5) / bars * 2 - 1; K.front("chrome", ribbon([[u * 0.45, 0.35], [u * 0.375, 0.61]], 0.011), -0.022, hi ? 0.03 : 0); }
    K.front("chrome", [gr, gr.map(([z, y]) => [z * 0.965, 0.48 + (y - 0.48) * 0.95])], 0.004, 0.02);
    K.front("chrome", [ell(0, 0.48, 0.085, 0.085, hi ? 28 : 10), ell(0, 0.48, 0.074, 0.074, hi ? 28 : 10)], 0.004, 0.02); for (const a of [90, 210, 330]) K.front("chrome", ribbon([[0, 0.48], [0.077 * Math.cos(a * PI / 180), 0.48 + 0.077 * Math.sin(a * PI / 180)]], 0.02, 0.004), 0.004, 0.01);
    K.both(s => { K.slats("front", "slat", mir(side, s), 3, 0.012, -0.05);
      K.top("dark", [[s * 0.555, 0.20], [s * 0.60, 0.11], [s * 0.76, 0.20], [s * 0.86, 0.46], [s * 0.87, 0.60], [s * 0.74, 0.40]], 0.008);
      K.top("lens", [[s * 0.60, 0.19], [s * 0.70, 0.20], [s * 0.78, 0.34], [s * 0.72, 0.34]], 0.012); K.top("lamp", ribbon([[s * 0.585, 0.215], [s * 0.73, 0.385], [s * 0.855, 0.57]], 0.016), 0.015); });
    /* two long bonnet bulges with outlets */
    K.both(s => { K.top("shut", ribbon([[s * 0.36, 0.28], [s * 0.44, 1.0], [s * 0.46, 1.62]], 0.01), 0.004); K.top("well", [[s * 0.50, 1.10], [s * 0.60, 1.08], [s * 0.60, 1.34], [s * 0.52, 1.38]], 0.009); });
    box(bag, "carbon", 0.24, 0.022, 1.72, K.X(0.11), 0.155, 0);
  },

  /* Lamborghini Murciélago LP 670-4 SV */
  sv(K, S, hi, bag) {
    const L = S.L, ax = S.b.ax, out = K.outline(1);
    const band = [[-0.86, 0.72], [-0.80, 0.875], [0.80, 0.875], [0.86, 0.72], [0.62, 0.655], [-0.62, 0.655]], low = [[-0.76, 0.39], [-0.70, 0.49], [-0.34, 0.575], [0.34, 0.575], [0.70, 0.49], [0.76, 0.39]];
    K.rear("dark", out, -0.14);
    K.frame(1, [band, low], 0.06);
    K.rear("well", band, -0.07); K.slats("rear", "slat", band, 9, 0.010, -0.05);
    if (hi) for (let i = -7; i <= 7; i++) K.rear("slat", ribbon([[i * 0.105 - 0.03, 0.66], [i * 0.105 + 0.03, 0.87]], 0.008), -0.046);
    K.both(s => {
      /* arrow lights: a wedge of lens with a bright Y in it */
      K.rear("dark", [[s * 0.42, 0.765], [s * 0.60, 0.868], [s * 0.815, 0.868], [s * 0.845, 0.72], [s * 0.60, 0.672]], -0.034, 0.02);
      K.lens([[s * 0.455, 0.765], [s * 0.61, 0.852], [s * 0.80, 0.852], [s * 0.70, 0.765], [s * 0.815, 0.728], [s * 0.61, 0.69]], -0.018, null);
      for (const p of [[[0.49, 0.766], [0.60, 0.766]], [[0.60, 0.766], [0.755, 0.836]], [[0.60, 0.766], [0.745, 0.722]]]) K.rear("tail2", ribbon(p.map(q => [s * q[0], q[1]]), 0.015), -0.012);
      K.halo(s * 0.64, 0.77, 0.28, 0.16);
      K.rear("dark", [[s * 0.60, 0.555], [s * 0.86, 0.60], [s * 0.88, 0.50], [s * 0.76, 0.51]], 0.003);
    });
    K.rear("well", low, -0.04, 0.05); K.slats("rear", "slat", [[-0.60, 0.42], [-0.34, 0.565], [0.34, 0.565], [0.60, 0.42]], 5, 0.010, -0.03);
    /* one wide six-sided exhaust */
    const hex = k => [[-0.21 * k, 0.45], [-0.13 * k, 0.45 + 0.085 * k], [0.13 * k, 0.45 + 0.085 * k], [0.21 * k, 0.45], [0.13 * k, 0.45 - 0.085 * k], [-0.13 * k, 0.45 - 0.085 * k]];
    K.rear("pipe", [hex(1), hex(0.84)], 0.03, 0.10); K.rear("well", hex(0.9), -0.02);
    if (hi) for (const z of [-0.105, -0.035, 0.035, 0.105]) K.pipe(z, 0.45, 0.030, 0.05, -0.01, "pipe");
    K.diffuser({ w: 0.64, y: 0.36, n: 6, out: 0.0 });
    /* engine cover: three six-sided panes stepping down between the shoulders */
    K.top("carbon", [[-0.40, 2.86], [0.40, 2.86], [0.50, 3.9], [0.56, L - 0.10], [-0.56, L - 0.10], [-0.50, 3.9]], 0.007);
    for (let i = 0; i < 3; i++) { const c = 3.08 + i * 0.37, h = k => [[-0.33 * k, c], [-0.21 * k, c - 0.15 * k], [0.21 * k, c - 0.15 * k], [0.33 * k, c], [0.21 * k, c + 0.15 * k], [-0.21 * k, c + 0.15 * k]]; K.top("trim", [h(1), h(0.86)], 0.032, 0.026); K.top("glass", h(0.88), 0.016); }
    K.both(s => K.top("well", [[s * 0.60, 3.02], [s * 0.72, 3.10], [s * 0.80, 3.50], [s * 0.66, 3.46]], 0.009));
    /* tall fixed wing */
    const wx = L - 0.37, wy = 1.25;
    K.blade("carbon", wx, wy, 0.36, 0.92, 0.09, { th: 0.034 });
    K.both(s => {
      K.fin("carbon", [[L - 0.40, 0.95], [L - 0.27, 1.26], [L - 0.10, 1.28], [L - 0.13, 0.95]], s * 0.50, 0.03);
      K.fin("carbon", [[wx - 0.05, 1.13], [wx - 0.02, 1.30], [wx + 0.37, 1.33], [wx + 0.41, 1.17], [wx + 0.25, 1.10]], s * 0.92, 0.016);
    });
    /* sides: intake, orange flash, SV */
    K.both(s => {
      const a = ax[1] - S.Ra - 0.02, f = ax[0] + S.Ra + 0.02;
      K.side(s, "well", [[a - 0.42, 0.62], [a - 0.04, 0.50], [a - 0.02, 0.80], [a - 0.16, 0.80]], 0.010);
      K.side(s, "orange", [[f, 0.27], [f + 0.20, 0.31], [a - 0.42, 0.40], [a, 0.42], [a, 0.36], [a - 0.36, 0.33], [f + 0.24, 0.235], [f, 0.215]], 0.010);
      K.side(s, "orange", [[ax[1] + 0.05, 0.875], [ax[1] - 0.30, 0.845], [L - 0.06, 0.80], [L - 0.06, 0.74], [ax[1] + 0.42, 0.80], [ax[1] + 0.2, 0.86]].slice(0, 1).concat([[ax[1] + 0.40, 0.84], [L - 0.05, 0.82], [L - 0.05, 0.765], [ax[1] + 0.40, 0.80]]), 0.010);
      const w = 0.17, x0 = f + 0.34; let at = 0; for (const c of ["S", "V"]) { K.side(s, "orange", LETTERS[c].map(([x, y]) => [s > 0 ? x0 + 0.29 - (at + x) * w : x0 + (at + x) * w, 0.45 + y * w]), 0.011, 0, { du: 0.2, dv: 0.3 }); at += 0.86; }
      K.side(s, "carbon", rect(f - 0.01, S.floor - 0.01, a + 0.01, S.floor + 0.07), 0.014, 0.03);
    });
    /* nose */
    const nose = K.outline(0), mouth = [[0.20, 0.205], [0.28, 0.335], [0.66, 0.365], [0.70, 0.29], [0.63, 0.205]];
    K.front("dark", nose, -0.14); K.frame(0, [mouth, mir(mouth, -1)], 0.07);
    K.both(s => { K.slats("front", "slat", mir(mouth, s), 4, 0.012, -0.055);
      K.top("dark", [[s * 0.60, 0.30], [s * 0.76, 0.26], [s * 0.85, 0.52], [s * 0.82, 0.74], [s * 0.70, 0.58]], 0.007); K.top("lens", ell(s * 0.735, 0.44, 0.05, 0.075, 14), 0.013); K.top("lamp", ribbon([[s * 0.77, 0.30], [s * 0.835, 0.54], [s * 0.81, 0.69]], 0.018), 0.013); });
    box(bag, "carbon", 0.30, 0.022, 1.80, K.X(0.13), 0.135, 0);
  },

  /* McLaren P1 GTR */
  p1(K, S, hi, bag) {
    const L = S.L, ax = S.b.ax, out = K.outline(1);
    const edge = [[0.0, 0.838], [0.40, 0.842], [0.66, 0.825], [0.80, 0.775], [0.835, 0.70], [0.80, 0.60], [0.74, 0.54]];
    const hole = edge.concat([[0.72, 0.30], [-0.72, 0.30]], edge.slice(1).reverse().map(p => [-p[0], p[1]]));
    K.rear("dark", out, -0.16);
    K.frame(1, [hole], 0.05);
    const mesh = edge.map(p => [p[0] * 0.99, p[1]]).concat([[0.60, 0.50], [-0.60, 0.50]], edge.slice(1).reverse().map(p => [-p[0] * 0.99, p[1]]));
    K.rear("well", mesh, -0.10); K.slats("rear", "slat", mesh, 11, 0.009, -0.075);
    if (hi) for (let i = -8; i <= 8; i++) K.rear("slat", ribbon([[i * 0.088, 0.51], [i * 0.092, 0.80 - Math.max(0, Math.abs(i) - 6) * 0.04]], 0.007), -0.07);
    /* the light: one thin line round the edge of the opening on each side */
    K.both(s => {
      const line = [[0.24, 0.822], [0.42, 0.822], [0.64, 0.806], [0.77, 0.762], [0.805, 0.70], [0.775, 0.615], [0.72, 0.555]].map(p => [s * p[0], p[1]]);
      K.lens(ribbon(line, 0.034), -0.006, ribbon(line.map(p => [p[0] * 0.998, p[1]]), 0.014));
      for (const [z, y] of [[0.34, 0.822], [0.50, 0.818], [0.66, 0.80], [0.77, 0.75], [0.79, 0.66], [0.75, 0.585]]) K.halo(s * z, y, 0.13, 0.10);
      K.rear("dark", ribbon([[s * 0.86, 0.55], [s * 0.885, 0.70]], 0.03), 0.003);
    });
    /* twin pipes high in the middle */
    K.rear("trim", [[-0.20, 0.655], [-0.17, 0.80], [0.17, 0.80], [0.20, 0.655]], -0.05, 0.03);
    for (const s of [1, -1]) K.pipe(s * 0.078, 0.725, 0.062, 0.18, 0.05, "pipe");
    /* deep diffuser */
    K.rear("carbon", [[-0.71, 0.41], [-0.70, 0.515], [0.70, 0.515], [0.71, 0.41]], -0.03, 0.05);
    K.both(s => K.rear("carbon", [[s * 0.715, 0.41], [s * 0.735, 0.55], [s * 0.82, 0.63], [s * 0.905, 0.63], [s * 0.89, 0.50], [s * 0.82, 0.41]], 0.006, 0.03)); K.rear("tail", rect(-0.02, 0.555, 0.02, 0.62), -0.02, 0.02);
    K.diffuser({ w: 0.66, y: 0.385, n: 8, out: 0.02 });
    /* engine cover: black spine with slots, roof intake */
    K.top("carbon", [[-0.17, 2.55], [0.17, 2.55], [0.30, 3.2], [0.44, 3.8], [0.52, L - 0.16], [-0.52, L - 0.16], [-0.44, 3.8], [-0.30, 3.2]], 0.007);
    for (let i = 0; i < 6; i += hi ? 1 : 2) K.both(s => K.top("well", [[s * 0.07, 3.50 + i * 0.1], [s * (0.27 + i * 0.02), 3.44 + i * 0.1], [s * (0.27 + i * 0.02), 3.48 + i * 0.1], [s * 0.07, 3.545 + i * 0.1]], 0.012));
    K.fin("carbon", [[2.32, 1.15], [2.34, 1.235], [2.6, 1.24], [3.35, 1.05], [3.35, 0.98], [2.8, 1.10]], 0, 0.22); box(bag, "well", 0.014, 0.055, 0.17, K.X(2.325), 1.20, 0);
    /* fixed wing on two posts */
    const wx = L - 0.36, wy = 1.24;
    K.blade("carbon", wx, wy, 0.33, 0.90, 0.1, { th: 0.034, droop: 0.03, pow: 2 }); K.blade("carbon", wx + 0.29, wy + 0.055, 0.12, 0.89, 0.4, { th: 0.018, droop: 0.03, pow: 2 });
    K.both(s => {
      K.fin("carbon", [[L - 0.56, 0.86], [L - 0.27, 1.25], [L - 0.12, 1.26], [L - 0.28, 0.86]], s * 0.34, 0.026);
      K.fin("carbon", [[wx - 0.05, 1.12], [wx - 0.02, 1.31], [L + 0.07, 1.36], [L + 0.09, 1.18], [L - 0.08, 1.08]], s * 0.90, 0.014); K.fin("accent2", [[wx - 0.045, 1.13], [wx - 0.03, 1.21], [L + 0.075, 1.27], [L + 0.082, 1.19], [L - 0.08, 1.09]], s * 0.90, 0.018);
    });
    /* sides: open channel behind the door, red sweep with a black edge */
    K.both(s => {
      const a = ax[1] - S.Ra - 0.02, f = ax[0] + S.Ra + 0.02;
      K.side(s, "well", [[f + 0.42, 0.60], [f + 0.95, 0.50], [a, 0.47], [a, 0.80], [a - 0.30, 0.75]], 0.009);
      K.side(s, "accent2", [[f, 0.44], [f + 0.42, 0.44], [a - 0.2, 0.385], [a, 0.385], [a, 0.445], [a - 0.16, 0.445], [f + 0.42, 0.555], [f, 0.60]], 0.011);
      const r = ax[1]; K.side(s, "accent2", [[r - 0.30, 0.87], [r + 0.08, 0.90], [r + 0.42, 0.83], [L - 0.05, 0.74], [L - 0.05, 0.62], [r + 0.46, 0.74], [r + 0.30, 0.82], [r + 0.02, 0.865]], 0.011);
      K.side(s, "trim", [[r + 0.44, 0.72], [L - 0.05, 0.60], [L - 0.05, 0.56], [r + 0.44, 0.66]], 0.011);
      K.side(s, "carbon", rect(f - 0.01, S.floor - 0.02, a + 0.01, S.floor + 0.05), 0.03, 0.05);
    });
    /* nose */
    const nose = K.outline(0), mouth = [[0.29, 0.205], [0.34, 0.30], [0.54, 0.36], [0.665, 0.34], [0.645, 0.205]], mid = [[-0.24, 0.20], [-0.22, 0.30], [0.22, 0.30], [0.24, 0.20]];
    K.front("dark", nose, -0.13); K.frame(0, [mouth, mir(mouth, -1), mid], 0.06);
    K.both(s => { K.slats("front", "slat", mir(mouth, s), 4, 0.012, -0.05);
      K.top("dark", [[s * 0.54, 0.26], [s * 0.70, 0.18], [s * 0.82, 0.36], [s * 0.84, 0.60], [s * 0.74, 0.70], [s * 0.60, 0.50]], 0.008); K.top("lamp", ribbon([[s * 0.60, 0.30], [s * 0.74, 0.32], [s * 0.80, 0.44], [s * 0.79, 0.60]], 0.02), 0.014);
      K.top("well", [[s * 0.18, 0.72], [s * 0.48, 0.66], [s * 0.50, 0.86], [s * 0.24, 0.96]], 0.010);
      K.top("accent2", [[s * 0.09, 0.10], [s * 0.15, 0.10], [s * 0.15, 0.60], [s * 0.09, 0.64]], 0.007); });
    box(bag, "carbon", 0.32, 0.022, 1.84, K.X(0.13), 0.135, 0);
  },

  /* Porsche 911 GT3 RS (992) for the distance; near by the detailed model is used */
  rs(K, S, hi, bag) {
    const L = S.L, ax = S.b.ax, out = K.outline(1);
    const low = [[-0.74, 0.33], [-0.70, 0.43], [0.70, 0.43], [0.74, 0.33]], bar = [[-0.80, 0.705], [-0.78, 0.735], [0.78, 0.735], [0.80, 0.705]];
    K.rear("dark", out, -0.12); K.frame(1, [low], 0.04);
    K.rear("dark", [[-0.82, 0.692], [-0.80, 0.745], [0.80, 0.745], [0.82, 0.692]], 0.004); K.lens(bar, 0.012, rect(-0.77, 0.715, 0.77, 0.727)); K.halo(0, 0.72, 0.9, 0.1);
    K.rear("trim", low, -0.02, 0.04); K.both(s => { K.rear("well", [[s * 0.70, 0.46], [s * 0.72, 0.61], [s * 0.77, 0.61], [s * 0.79, 0.46]], 0.004); K.pipe(s * 0.075, 0.37, 0.055, 0.14, 0.03, "chrome"); });
    K.diffuser({ w: 0.62, y: 0.305, n: 6, out: 0.0 });
    K.top("shut", ribbon([[-0.62, 4.36], [-0.60, 3.95], [-0.50, 3.75], [0.50, 3.75], [0.60, 3.95], [0.62, 4.36]], 0.008), 0.004);
    K.top("trim", [[-0.40, 3.62], [0.40, 3.62], [0.46, 4.02], [-0.46, 4.02]], 0.010); for (let i = 0; i < 4; i++) K.top("well", rect(-0.38, 3.67 + i * 0.09, 0.38, 3.71 + i * 0.09), 0.016);
    const wx = L - 0.40, wy = 1.16;
    K.blade("trim", wx, wy, 0.34, 0.90, 0.1, { droop: -0.02 }); K.blade("trim", wx + 0.31, wy + 0.055, 0.13, 0.90, 0.4, { droop: -0.02, th: 0.018 });
    K.both(s => { K.fin("trim", ribbon([[3.86, 0.92], [3.98, 1.12], [4.14, 1.235], [4.28, 1.225], [4.34, 1.17]], 0.07, 0.05), s * 0.36, 0.022); K.fin("trim", [[wx - 0.05, 1.04], [wx - 0.02, 1.21], [L + 0.07, 1.29], [L + 0.09, 1.12], [L - 0.08, 1.02]], s * 0.905, 0.014);
      const f = ax[0] + S.Ra + 0.02, a = ax[1] - S.Ra - 0.02;
      K.side(s, "well", [[f + 0.02, 0.36], [f + 0.02, 0.76], [f + 0.13, 0.74], [f + 0.17, 0.36]], 0.009); K.side(s, "well", [[a - 0.20, 0.66], [a - 0.06, 0.60], [a, 0.82], [a - 0.12, 0.84]], 0.009);
      K.side(s, "trim", rect(f, S.floor - 0.02, a, S.floor + 0.07), 0.02, 0.05); });
    const nose = K.outline(0), mouth = [[-0.44, 0.24], [-0.40, 0.40], [0.40, 0.40], [0.44, 0.24]], side = [[0.50, 0.24], [0.50, 0.38], [0.65, 0.42], [0.67, 0.26]];
    K.front("dark", nose, -0.12); K.frame(0, [mouth, side, mir(side, -1)], 0.05); K.slats("front", "slat", mouth, 4, 0.012, -0.04);
    K.both(s => { K.top("dark", ell(s * 0.655, 0.36, 0.11, 0.165, hi ? 24 : 10), 0.008); K.top("lens", ell(s * 0.655, 0.36, 0.09, 0.14, hi ? 24 : 10), 0.013); for (const [u, v] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) K.top("lamp", ell(s * 0.655 + u * 0.032, 0.36 + v * 0.05, 0.02, 0.03, 6), 0.018);
      K.top("well", [[s * 0.13, 0.72], [s * 0.38, 0.62], [s * 0.44, 0.88], [s * 0.20, 1.04]], 0.010); for (let i = 0; i < 4; i++) K.top("well", rect(s * 0.62, 0.86 + i * 0.07, s * 0.82, 0.895 + i * 0.07), 0.010); });
    box(bag, "trim", 0.24, 0.022, 1.66, K.X(0.09), 0.13, 0);
  },
};

/* ───────────────────────── 6. special bodies: F1, 1960s single seater, three-wheeler ───────────────────────── */
/* loft a tube of superellipse rings [x, yCentre, halfHeight, halfWidth, squareness] along x (body coords, nose at 0) */
function ringLoft(bag, slot, L, rows, zOff, seg) {
  let n = seg || 20; const tris = [];
  const rows2 = [];
  const cs = [1, 2, 3, 4].map(i => curve(rows.map(r => [r[0], r[i]])));
  const sq = rows[0][4] || 2.4;
  const x0 = rows[0][0], x1 = rows[rows.length - 1][0];
  const steps = bag.far ? 7 : bag.coarse ? 14 : 26; if (bag.coarse) n = bag.far ? 8 : 12;
  for (let i = 0; i <= steps; i++) { const x = lerp(x0, x1, i / steps); rows2.push([x, cs[0](x), cs[1](x), cs[2](x)]); }
  const pt = (r, k) => {
    const a = (k / n) * PI * 2, c = Math.cos(a), s = Math.sin(a), e = 2 / sq;
    return [L / 2 - r[0], r[1] + Math.sign(s) * Math.pow(Math.abs(s), e) * r[2], (zOff || 0) + Math.sign(c) * Math.pow(Math.abs(c), e) * r[3]];
  };
  for (let i = 0; i < rows2.length - 1; i++) for (let k = 0; k < n; k++) {
    const a = pt(rows2[i], k), b = pt(rows2[i], k + 1), c = pt(rows2[i + 1], k), d = pt(rows2[i + 1], k + 1);
    tris.push([a, c, b, slot], [c, d, b, slot]);
  }
  for (const [r, nose] of [[rows2[0], 1], [rows2[rows2.length - 1], 0]]) {
    const mid = [L / 2 - r[0] + (nose ? 0.02 : -0.02), r[1], zOff || 0];
    for (let k = 0; k < n; k++) { const a = pt(r, k), b = pt(r, k + 1); tris.push(nose ? [mid, a, b, slot] : [mid, b, a, slot]); }
  }
  bag.piece(tris, 50);
}
function driver(bag, L, x, y, z) {
  ball(bag, "helmet", 0.14, 0.14, 0.13, L / 2 - x, y, z, 16);
  ball(bag, "dark", 0.04, 0.05, 0.11, L / 2 - x + 0.115, y + 0.01, z, 10);
}
function arm(bag, a, c, r) { tube(bag, "trim", [a, c], r || 0.022, 2); }

function special(bag, look, hi) {
  const wheels = [];
  const stripeSlot = look.stripe ? "stripe" : "accent2";
  if (look.body === "f1") {
    const L = 5.3, X = x => L / 2 - x, halo = !look.year || look.year >= 2018;
    ringLoft(bag, "paint", L, [[0.25, 0.3, 0.06, 0.09, 3], [1.0, 0.42, 0.11, 0.16], [1.9, 0.5, 0.2, 0.27], [2.5, 0.52, 0.22, 0.34], [3.4, 0.55, 0.25, 0.3], [4.3, 0.46, 0.16, 0.16], [4.9, 0.42, 0.09, 0.08]]);
    for (const s of [1, -1]) {
      ringLoft(bag, "paint", L, [[2.35, 0.4, 0.17, 0.2, 3.5], [2.6, 0.4, 0.2, 0.27], [3.3, 0.37, 0.19, 0.27], [4.1, 0.3, 0.1, 0.16], [4.5, 0.28, 0.06, 0.08]], s * 0.45);
      box(bag, "dark", 0.02, 0.22, 0.34, X(2.34), 0.42, s * 0.45);
    }
    ringLoft(bag, look.two ? "two" : "paint", L, [[2.85, 0.82, 0.1, 0.09, 2.2], [3.1, 0.88, 0.18, 0.13], [3.6, 0.74, 0.14, 0.11], [4.5, 0.6, 0.07, 0.03]]);
    box(bag, "dark", 0.012, 0.13, 0.13, X(2.84), 0.83, 0);
    box(bag, "trim", 3.0, 0.05, 1.5, X(3.0), 0.16, 0);                       // floor
    box(bag, "interior", 0.62, 0.02, 0.4, X(2.35), 0.76, 0);
    driver(bag, L, 2.45, 0.82, 0);
    // front wing
    for (let k = 0; k < 3; k++) box(bag, k === 2 ? stripeSlot : "trim", 0.16, 0.02, 1.85 - k * 0.05, X(0.2 + k * 0.17), 0.15 + k * 0.045, 0, -0.12 - k * 0.1);
    for (const s of [1, -1]) box(bag, "paint", 0.55, 0.2, 0.025, X(0.38), 0.22, s * 0.94);
    arm(bag, [X(0.5), 0.34, 0], [X(0.4), 0.18, 0], 0.035);
    // rear wing
    box(bag, "paint", 0.34, 0.035, 1.05, X(4.95), 0.95, 0, -0.12); box(bag, stripeSlot, 0.18, 0.03, 1.05, X(5.14), 1.05, 0, -0.45);
    for (const s of [1, -1]) box(bag, "paint", 0.5, 0.55, 0.025, X(5.0), 0.82, s * 0.54);
    box(bag, "trim", 0.14, 0.45, 0.05, X(4.75), 0.66, 0);
    if (halo) { tube(bag, "trim", [[X(2.85), 0.8, 0.27], [X(2.35), 0.99, 0.23], [X(2.02), 0.99, 0], [X(2.35), 0.99, -0.23], [X(2.85), 0.8, -0.27]], 0.032, 32); arm(bag, [X(2.02), 0.99, 0], [X(1.95), 0.66, 0], 0.028); }
    for (const s of [1, -1]) {
      wheels.push([X(1.05), 0.41, s * 0.84, 0.41, s], [X(4.35), 0.43, s * 0.8, 0.43, s]);
      arm(bag, [X(0.95), 0.45, s * 0.1], [X(1.05), 0.4, s * 0.68]); arm(bag, [X(1.6), 0.5, s * 0.2], [X(1.05), 0.33, s * 0.68]); arm(bag, [X(4.35), 0.42, s * 0.1], [X(4.35), 0.37, s * 0.65], 0.035);
      if (look.number) ball(bag, "plate", 0.001, 0.001, 0.001, 0, 0.3, 0);
    }
    return { L, W: 2.0, wheels };
  }
  if (look.body === "f1old") {
    const L = 4.1, X = x => L / 2 - x;
    ringLoft(bag, "paint", L, [[0.2, 0.46, 0.14, 0.16, 2.1], [0.6, 0.47, 0.22, 0.27], [1.8, 0.49, 0.25, 0.33], [2.7, 0.5, 0.24, 0.31], [3.5, 0.46, 0.15, 0.2]], 0, 24);
    D0(bag, "dark", X(0.19), 0.46, 0.11, 0.11);
    if (look.stripe) { ringLoft(bag, "stripe", L, [[0.22, 0.6, 0.012, 0.05, 2], [0.6, 0.69, 0.012, 0.07], [1.5, 0.73, 0.014, 0.08], [1.8, 0.735, 0.014, 0.08]]); }
    box(bag, "interior", 0.6, 0.02, 0.4, X(2.3), 0.74, 0);
    driver(bag, L, 2.4, 0.84, 0);
    tube(bag, "trim", [[X(2.0), 0.73, 0.24], [X(1.92), 0.87, 0.16], [X(1.9), 0.89, 0], [X(1.92), 0.87, -0.16], [X(2.0), 0.73, -0.24]], 0.012, 20);
    ball(bag, "paint", 0.35, 0.11, 0.12, X(2.85), 0.73, 0, 14);
    box(bag, "chrome", 0.8, 0.22, 0.34, X(3.25), 0.55, 0);
    for (const s of [1, -1]) for (let k = 0; k < 3; k++) tube(bag, "chrome", [[X(3.0 + k * 0.17), 0.6, s * 0.16], [X(3.2 + k * 0.12), 0.56 - k * 0.04, s * 0.27], [X(4.05), 0.42 + k * 0.05, s * (0.17 + k * 0.03)]], 0.028, 14);
    if (look.number) for (const s of [1, -1]) patch(bag, "num", (p, q) => [X(1.3) + s * p * 0.19, 0.49 + q * 0.19, s * 0.335], { nu: 4, nv: 4 });
    for (const s of [1, -1]) {
      wheels.push([X(0.75), 0.33, s * 0.76, 0.33, s], [X(3.3), 0.38, s * 0.78, 0.38, s]);
      arm(bag, [X(0.75), 0.42, s * 0.15], [X(0.75), 0.33, s * 0.65]); arm(bag, [X(1.3), 0.45, s * 0.25], [X(0.75), 0.3, s * 0.65]);
      arm(bag, [X(3.3), 0.45, s * 0.1], [X(3.3), 0.38, s * 0.65], 0.04); arm(bag, [X(2.6), 0.4, s * 0.25], [X(3.3), 0.35, s * 0.65]);
    }
    return { L, W: 1.9, wheels };
  }
  /* Morgan Super 3: two wheels out on arms at the front, one behind, a short cigar body */
  const L = 3.5, X = x => L / 2 - x;
  ringLoft(bag, "paint", L, [[0.45, 0.5, 0.16, 0.24, 2.3], [0.75, 0.52, 0.25, 0.37], [1.6, 0.54, 0.27, 0.46], [2.4, 0.56, 0.27, 0.47], [3.0, 0.55, 0.2, 0.34], [3.4, 0.52, 0.09, 0.14]], 0, 28);
  D0(bag, "chrome", X(0.43), 0.5, 0.15, 0.22); D0(bag, "dark", X(0.41), 0.5, 0.11, 0.17);
  if (look.stripe || look.accent) for (const s of [1, -1]) {
    patch(bag, "stripe", (p, q) => { const x = lerp(0.8, 2.9, (s > 0 ? p + 1 : 1 - p) / 2); const w = lin([[0.8, 0.38], [1.6, 0.465], [2.4, 0.475], [2.9, 0.37]], x); return [X(x), 0.54 + q * 0.045, s * (w + 0.004)]; }, { nu: 24, nv: 1 });
    patch(bag, "accent2", (p, q) => { const x = lerp(0.8, 2.9, (s > 0 ? p + 1 : 1 - p) / 2); const w = lin([[0.8, 0.375], [1.6, 0.455], [2.4, 0.465], [2.9, 0.36]], x); return [X(x), 0.45 + q * 0.03, s * (w + 0.004)]; }, { nu: 24, nv: 1 });
  }
  for (const s of [1, -1]) {
    box(bag, "interior", 0.4, 0.02, 0.3, X(2.05), 0.815, s * 0.2);
    tube(bag, "chrome", [[X(2.4), 0.78, s * 0.34], [X(2.45), 1.03, s * 0.29], [X(2.5), 1.06, s * 0.2], [X(2.55), 1.03, s * 0.1], [X(2.6), 0.78, s * 0.06]], 0.028, 20);
    ball(bag, "seat", 0.09, 0.1, 0.13, X(2.32), 0.83, s * 0.2, 10);
    ball(bag, "paint", 0.3, 0.075, 0.1, X(2.75), 0.78, s * 0.2, 14);
    ball(bag, "lamp", 0.09, 0.09, 0.09, X(0.8), 0.72, s * 0.43, 12); ball(bag, "chrome", 0.11, 0.1, 0.1, X(0.86), 0.72, s * 0.43, 12);
    tube(bag, "chrome", [[X(0.9), 0.44, s * 0.36], [X(1.3), 0.34, s * 0.48], [X(2.9), 0.34, s * 0.45], [X(3.45), 0.4, s * 0.3]], 0.042, 20);
    arm(bag, [X(0.75), 0.58, s * 0.2], [X(0.65), 0.37, s * 0.8], 0.03); arm(bag, [X(1.15), 0.45, s * 0.3], [X(0.65), 0.3, s * 0.8], 0.03); arm(bag, [X(0.6), 0.45, s * 0.2], [X(0.65), 0.35, s * 0.8], 0.02);
    box(bag, "trim", 0.55, 0.035, 0.2, X(0.65), 0.77, s * 0.82, 0.03);    // cycle wings
    arm(bag, [X(0.65), 0.45, s * 0.74], [X(0.65), 0.76, s * 0.76], 0.014);
    wheels.push([X(0.65), 0.37, s * 0.82, 0.37, s, 0.62]);
  }
  tube(bag, "trim", [[X(1.55), 0.79, 0.4], [X(1.68), 0.95, 0.25], [X(1.7), 0.97, -0.25], [X(1.55), 0.79, -0.4]], 0.016, 20);
  wheels.push([X(2.95), 0.37, 0, 0.37, 1, 0.8]);
  return { L, W: 1.85, wheels };
}
function D0(bag, slot, x, y, rz, ry) {   // flat disc facing +x
  const g = new THREE.CircleGeometry(1, 24); g.scale(rz, ry, 1); g.rotateY(PI / 2); g.translate(x, y, 0); bag.geom(slot, g);
}

/* ───────────────────────── 7. build ───────────────────────── */
const geoCache = new Map();
function geometryKey(look, hi) {
  return [look.body, look.spec, look.era, look.wing, +!!look.open, +!!look.lift, look.stripe && look.stripe.type, +!!look.side, look.twoMode, +!!look.two,
    look.livery && look.livery.type, look.number ? 1 : 0, +!!look.accent, +!!look.carbon, +!!look.lightbar, look.rim, +!!look.premium, hi,
    +!!look.fin, +!!look.twoDoor, +!!look.rally, +!!look.fast, +!!look.horseshoe, +!!look.lower, +!!look.blackWing, +!!look.soft, +!!look.low, +!!look.fastback, +!!look.gtr, +!!look.panamera, +!!look.gull, +!!look.boxyNose, look.year && look.year < 2018, look.year && look.year < 1970].join("|");
}
/* game copy: opt.noWheels leaves the wheels out of the body and returns where they go */
function geometry(look, lod, noWheels) {
  const hi = lod === "hi", far = lod === "far";
  const k = geometryKey(look, lod) + (noWheels ? "|nw" : "");
  let v = geoCache.get(k);
  if (v) { geoCache.delete(k); geoCache.set(k, v); return v; }
  const bag = new Bag();
  bag.coarse = !hi; bag.far = far;
  let dims, wheels = null, wheelSet = null;
  if (look.body === "f1" || look.body === "f1old" || look.body === "trike") {
    const sp = special(bag, look, hi);
    for (const [x, y, z, r, s, w] of sp.wheels) {
      const style = look.body === "f1" ? "turbofan" : look.rim === "wire" ? "wire" : look.body === "f1old" ? "disc5" : "wire";
      let g = wheelGeo(style, r, look.premium, lod);
      if (w) { const n = {}; for (const kk in g) { n[kk] = g[kk].clone(); n[kk].scale(1, 1, w * 0.8); } g = n; }
      addWheel(bag, g, x, y, z, s < 0);
    }
    dims = { L: sp.L, W: sp.W };
  } else {
    const b = bodyFor(look), S = shape(b, look);
    loft(bag, S, look, hi);
    if (far) { box(bag, "dark", b.ax[1] - b.ax[0] + S.Ra * 1.4, S.r + 0.12 - S.floor, b.W - 0.62, S.L / 2 - (b.ax[0] + b.ax[1]) / 2, (S.r + 0.12 + S.floor) / 2, 0);
      if (look.wing !== "none") wings(bag, S, look, Painter(bag, S)); }
    else { details(bag, S, look, hi); if (look.number || look.livery) decals(bag, S, look); }
    const r = S.r, geo0 = wheelGeo(look.rim, r, look.premium, lod), geo = b.game && lod === "lo" ? gameWheelLo(geo0, r) : geo0;
    for (let i = 0; i < 2; i++) {
      const ax = b.ax[i], z = S.sideZ(ax, Math.min(r * 1.7, S.belt(ax) - 0.03)) - r * 0.37 + (look.lift ? 0.045 : 0.03);
      for (const s of [1, -1]) {
        if (!noWheels) { addWheel(bag, geo, S.L / 2 - ax, r, s * z, s < 0); continue; }
        (wheels || (wheels = [])).push({ x: S.L / 2 - ax, y: r, z: s * z, r, front: i === 0, flip: s < 0, wide: i && b.rearTyre || 1 });
      }
    }
    wheelSet = geo;
    dims = { L: S.L, W: b.W, foot: b.foot * b.W / 2 * 0.95, wsX: b.ws ? S.L / 2 - b.ws[0] : S.L / 2 - (b.screen || S.L * 0.4) };
  }
  v = { slots: bag.geometries(), ...dims, wheels, wheelSet, glow: bag.glow || null };
  geoCache.set(k, v);
  if (geoCache.size > 80) { const [old, o] = geoCache.entries().next().value; geoCache.delete(old); for (const s in o.slots) o.slots[s].dispose(); }
  return v;
}

const lin3 = hex => new THREE.Color(hex).convertSRGBToLinear();
const matCache = new Map();
function std(key, opt) {
  let m = matCache.get(key);
  if (!m) { const C = opt.phys ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial; delete opt.phys; if (opt.color !== undefined) opt.color = lin3(opt.color); matCache.set(key, m = new C(opt)); }
  return m;
}
function paintOpts(hex, finish) {
  const o = { phys: true, color: hex, metalness: 0.08, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.13, envMapIntensity: 1 };
  if (finish === "metal") Object.assign(o, { metalness: 0.62, roughness: 0.34, envMapIntensity: 1.25 });
  if (finish === "matte") Object.assign(o, { metalness: 0.1, roughness: 0.7, clearcoat: 0, envMapIntensity: 0.9 });
  if (finish === "spectra") Object.assign(o, { metalness: 0.92, roughness: 0.18, envMapIntensity: 1.6 });
  if (finish === "chrome") Object.assign(o, { metalness: 1, roughness: 0.06, envMapIntensity: 1.5 });
  if (finish === "pearl") Object.assign(o, { metalness: 0.3, roughness: 0.3, sheen: 1, sheenColor: lin3("#cfe0ff"), sheenRoughness: 0.35 });
  return o;
}
const paintMat = (hex, finish) => std("p" + hex + finish, paintOpts(hex, finish));
function material(slot, look) {
  const flat = (k, color, roughness, metalness, extra) => std(k, Object.assign({ color, roughness, metalness }, extra));
  switch (slot) {
    case "paint": return paintMat(look.color, look.finish);
    case "two": return paintMat(look.two || look.color, look.finish === "matte" || look.carbon ? "matte" : look.finish);
    case "paint2v": return paintMat(lum(look.color) > 0.6 ? "#E2620F" : "#F2F1EC", "gloss");
    case "stripe": return paintMat(look.stripe ? look.stripe.color : look.accent || "#F4F3EE", "gloss");
    case "accent2": return paintMat(look.accent || "#C8161D", "gloss");
    case "side": return paintMat(look.side, "gloss");
    case "lower": return paintMat(look.lower, "gloss");
    case "accent": return paintMat(look.accent || look.color, "gloss");
    case "helmet": return paintMat("#F6C500", "gloss");
    case "glass": return std("glass", { phys: true, color: "#0A1420", roughness: 0.08, metalness: 0.0, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 0.6, reflectivity: 0.6 });
    case "pane": return flat("pane", "#9CC3D8", 0.05, 0, { transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 2 });
    case "dark": return flat("dark", "#0B0C0E", 0.6, 0, { envMapIntensity: 0.35, side: THREE.DoubleSide });
    case "shut": return flat("shut", "#08090A", 0.5, 0, { envMapIntensity: 0.25, transparent: true, opacity: 0.75, depthWrite: false });
    case "trim": return flat("trim", "#17181B", 0.42, 0.15);
    case "interior": return flat("interior", "#15161A", 0.75, 0, { side: THREE.DoubleSide, envMapIntensity: 0.5 });
    case "seat": return flat("seat", "#3A2A22", 0.6, 0);
    case "chrome": return flat("chrome", "#DDE1E5", 0.14, 1, { envMapIntensity: 1.3 });
    case "lamp": return flat("lamp", "#E9F0F5", 0.08, 0.6, { emissive: lin3("#3a4148"), envMapIntensity: 1.6 });
    case "lens": return flat("lens", "#8C9AA6", 0.06, 0.7, { envMapIntensity: 1.3 });
    case "tail": return flat("tail", "#B10D12", 0.16, 0.2, { emissive: lin3("#3c0203"), side: THREE.DoubleSide });
    case "blue": return flat("blue", "#1B52D0", 0.16, 0.2, { emissive: lin3("#06164a") });
    case "tail2": return flat("tail2", "#D8141A", 0.2, 0, { side: THREE.DoubleSide });
    case "mesh": return flat("mesh", "#16171A", 0.5, 0.3, { side: THREE.DoubleSide, envMapIntensity: 0.6 });
    case "mirror": return look.twoMode === "canopy" ? material("carbon", look) : flat("mirror", "#17181B", 0.35, 0.1);
    case "slat": return flat("slat", "#3A3D42", 0.42, 0.5, { side: THREE.DoubleSide });
    case "pipe": return flat("pipe", "#8E8A86", 0.3, 0.95, { side: THREE.DoubleSide });
    case "carbon": return flat("carbon", "#0D0E10", 0.52, 0.05, { envMapIntensity: 0.5 });
    case "orange": return paintMat("#F2690D", "gloss");
    case "plate": return flat("plate", "#D9D8D0", 0.4, 0);
    case "tyre": return look.premium ? flat("tyreR", "#1B1C1F", 0.82, 0, { side: THREE.DoubleSide, envMapIntensity: 0.6 }) : flat("tyreP", "#101113", 0.34, 0.05, { side: THREE.DoubleSide });
    case "rim": return look.rimColor ? std("rim" + look.rimColor, { color: look.rimColor, roughness: 0.22, metalness: 0.9, envMapIntensity: 1.3, side: THREE.DoubleSide }) : flat("rimC", "#D2D7DC", 0.2, 0.95, { envMapIntensity: 1.3, side: THREE.DoubleSide });
    case "well": return flat("well", "#08080A", 0.7, 0, { side: THREE.DoubleSide, envMapIntensity: 0.3 });
    case "disc": return flat("disc", "#5B5F66", 0.4, 0.8);
    case "caliper": return look.caliper ? std("cal" + look.caliper, { color: look.caliper, roughness: 0.4, metalness: 0.2, side: THREE.DoubleSide }) : flat("caliper", "#B3121A", 0.4, 0.3, { side: THREE.DoubleSide });
  }
  return flat("x", "#888888", 0.5, 0);
}

function build(look, opt) {
  const g = geometry(look, (opt && opt.lod) || "hi"), group = new THREE.Group();
  group.userData = { look, length: g.L, width: g.W, textures: [] };
  for (const slot in g.slots) {
    let mat;
    if (slot === "num" || slot === "livery") {
      const tex = decalTex(slot === "num" ? "num" : "livery", look);
      mat = new THREE.MeshPhysicalMaterial({ map: tex, transparent: true, roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.08, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.8 });
      group.userData.textures.push(tex, mat);
    } else mat = material(slot, look);
    const mesh = new THREE.Mesh(g.slots[slot], mat);
    mesh.name = slot;
    if (slot === "num" || slot === "livery") mesh.renderOrder = slot === "num" ? 3 : 2;
    group.add(mesh);
  }
  return group;
}
/* a hand-built model from js/detail3d.js, painted with the car's own colour */
function detailMat(slot, look) {
  const flat = (k, color, roughness, metalness, extra) => std("d-" + k, Object.assign({ color, roughness, metalness }, extra));
  switch (slot) {
    case "black": return std("d-black", { phys: true, color: "#141518", roughness: 0.52, metalness: 0.05, clearcoat: 0.18, clearcoatRoughness: 0.4, side: THREE.DoubleSide });
    case "dark": return flat("dark", "#0A0B0C", 0.75, 0, { envMapIntensity: 0.35, side: THREE.DoubleSide });
    case "bowl": return flat("bowl", "#23262B", 0.3, 0.6, { envMapIntensity: 0.8 });
    case "cover": return std("d-cover", { phys: true, color: "#DCE8F0", roughness: 0.04, metalness: 0, transparent: true, opacity: 0.16, clearcoat: 1, clearcoatRoughness: 0.03, depthWrite: false, envMapIntensity: 1.3 });
    case "steel": return flat("steel", "#B9BEC4", 0.24, 1, { envMapIntensity: 1.2, side: THREE.DoubleSide });
    case "tyre": return flat("tyre", "#17181A", 0.85, 0, { side: THREE.DoubleSide, envMapIntensity: 0.55 });
    case "rim": return look.rimColor ? material("rim", look) : flat("rim", "#1D1F23", 0.34, 0.6, { side: THREE.DoubleSide, envMapIntensity: 1.1 });
    case "disc": return flat("disc", "#777C82", 0.35, 0.9, { side: THREE.DoubleSide });
    case "caliper": return flat("caliper", "#F0B800", 0.35, 0.1, { side: THREE.DoubleSide });
    case "lamp": return flat("lamp", "#FFFFFF", 0.1, 0, { emissive: lin3("#C9D8E6") });
    case "tail": return flat("tail", "#C40F16", 0.2, 0.1, { emissive: lin3("#7A0407"), side: THREE.DoubleSide });
  }
  return material(slot, look);
}
function buildDetail(look, model) {
  const group = new THREE.Group(); group.userData = { look, length: model.L, width: model.W, textures: [] };
  for (const slot in model.slots) { const m = new THREE.Mesh(model.slots[slot], detailMat(slot, look)); m.name = slot; if (slot === "cover") m.renderOrder = 2; group.add(m); }
  return group;
}
const release = group => group.userData.textures.forEach(t => t.dispose());

/* ───────────────────────── 8. studio and camera ───────────────────────── */
/* a dark room with long white softboxes; their reflections along the shoulder make the paint read as metal */
function environment(renderer) {
  const s = new THREE.Scene();
  const room = new THREE.Mesh(new THREE.BoxGeometry(30, 16, 30), new THREE.MeshBasicMaterial({ color: lin3("#4A4D52"), side: THREE.BackSide }));
  room.position.y = 6; s.add(room);
  const panel = (w, h, x, y, z, k, tint) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: lin3(tint || "#ffffff").multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0.6, 0); s.add(m);
  };
  panel(14, 3.2, 0, 9, 1, 1.55);                 // overhead
  panel(18, 1.1, 0, 5.2, -9, 4.0);              // long strip, near side
  panel(18, 1.1, 0, 4.6, 9, 2.6);
  panel(20, 0.7, 0, 1.5, -12, 1.3);             // low horizon line
  panel(20, 0.7, 0, 1.5, 12, 0.9);
  panel(3, 6, 11, 4, -4, 1.8);
  panel(3, 6, -11, 4, 3, 1.4);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: lin3("#77767A") }));
  floor.rotation.x = -PI / 2; floor.position.y = -0.4; s.add(floor);
  const pm = new THREE.PMREMGenerator(renderer);
  const tex = pm.fromScene(s, 0.015).texture;
  pm.dispose(); s.traverse(o => { if (o.geometry) { o.geometry.dispose(); o.material.dispose(); } });
  return tex;
}
function lights(scene) {
  const key = new THREE.DirectionalLight(0xffffff, 0.55); key.position.set(3, 7, -4);
  const rim = new THREE.DirectionalLight(0xdfe8ff, 0.4); rim.position.set(-4, 3, 5);
  scene.add(key, rim);
  return [key, rim];
}
function newRenderer(canvas) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "low-power" });
  r.outputEncoding = THREE.sRGBEncoding; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.95;
  r.setClearColor(0x000000, 0);
  return r;
}
let shadowTex = null;
function shadow(look, length, width) {
  if (!shadowTex) shadowTex = canvasTex(256, 128, g => {
    const blob = (x, y, w, h, blur, a) => { g.save(); g.shadowColor = `rgba(0,0,0,${a})`; g.shadowBlur = blur; g.shadowOffsetX = 1000;
      g.fillStyle = "#000"; g.beginPath(); if (g.roundRect) g.roundRect(x - 1000, y, w, h, Math.min(w, h) * 0.45); else g.rect(x - 1000, y, w, h); g.fill(); g.restore(); };
    blob(30, 30, 196, 68, 26, 0.5); blob(42, 38, 172, 52, 12, 0.55);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(length * 1.18, width * 1.38), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: 0.85 }));
  m.rotation.x = -PI / 2; m.position.y = 0.004; m.renderOrder = -1; m.name = "shadow";
  return m;
}
const VIEWS = { "34": { az: 38, el: 17 }, side: { az: 0, el: 3 }, front: { az: 90, el: 7 }, rear: { az: -90, el: 7 }, top: { az: 0, el: 89 } };
/* camera on the -z side so the nose (+x) lies to the left */
function aim(cam, az, el, dist) {
  const a = az * PI / 180, e = el * PI / 180;
  cam.position.set(Math.sin(a) * Math.cos(e) * dist, Math.sin(e) * dist + 0.55, -Math.cos(a) * Math.cos(e) * dist);
  cam.lookAt(0, 0.55, 0);
  cam.updateMatrixWorld();
}
/* squeeze the projection so the car fills the width and stands on a fixed baseline */
function frame(cam, group, fill, baseline) {
  cam.updateProjectionMatrix();
  const v = new THREE.Vector3(), m = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  group.updateMatrixWorld(true);
  group.traverse(o => {
    if (!o.isMesh || o.name === "shadow") return;
    const p = o.geometry.attributes.position.array, step = p.length > 3000 ? 9 : 3;
    for (let i = 0; i < p.length; i += step) {
      v.set(p[i], p[i + 1], p[i + 2]).applyMatrix4(o.matrixWorld).applyMatrix4(m);
      if (v.x < x0) x0 = v.x; if (v.x > x1) x1 = v.x; if (v.y < y0) y0 = v.y; if (v.y > y1) y1 = v.y;
    }
  });
  const s = Math.min(2 * fill / (x1 - x0), (0.95 - baseline) / (y1 - y0));
  const T = new THREE.Matrix4().set(s, 0, 0, -s * (x0 + x1) / 2, 0, s, 0, baseline - s * y0, 0, 0, 1, 0, 0, 0, 0, 1);
  cam.projectionMatrix.premultiply(T);
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
}

/* ───────────────────────── library loading ───────────────────────── */
const SRC = "https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js";
const ready = Promise.resolve(!!window.THREE); /* game copy: three.js is already loaded */
const unused = () => new Promise(resolve => {
  const test = () => {
    try { const c = document.createElement("canvas"); resolve(!!(window.THREE && (c.getContext("webgl2") || c.getContext("webgl")))); }
    catch (e) { resolve(false); }
  };
  const load = () => {
    if (window.THREE) return test();
    const s = document.createElement("script"); s.src = SRC; s.onload = test; s.onerror = () => resolve(false);
    document.head.appendChild(s);
  };
  let done = false; const once = () => { if (!done) { done = true; load(); } };
  if (window.requestAnimationFrame) requestAnimationFrame(() => setTimeout(once, 0));
  setTimeout(once, 200);
});

/* ───────────────────────── 9. thumbnails and observe ───────────────────────── */
let T = null;                                   // the one shared thumbnail renderer
const urls = new Map(), pending = new Map(), queue = [];
let pumping = false, useData = false;
function thumbRig() {
  if (T) return T;
  const canvas = document.createElement("canvas"), r = newRenderer(canvas), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(13, 1.6, 1, 80);
  scene.environment = environment(r); lights(scene);
  canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); T = null; geoCache.clear(); wheelCache.clear(); matCache.clear(); shadowTex = null; });
  return (T = { canvas, r, scene, cam });
}
function renderThumb(look, w, h, view) {
  const R = thumbRig(), v = VIEWS[view] || VIEWS["34"];
  const car = build(look, { lod: "hi" }), sh = shadow(look, car.userData.length, car.userData.width);
  if (R.canvas.width !== w || R.canvas.height !== h) R.r.setSize(w, h, false);
  R.cam.aspect = w / h; R.cam.fov = 13;
  aim(R.cam, v.az, v.el, 24);
  frame(R.cam, car, view === "front" || view === "rear" ? 0.5 : 0.89, -0.74);
  R.scene.add(car, sh);
  R.r.render(R.scene, R.cam);
  R.scene.remove(car, sh); release(car); sh.geometry.dispose(); sh.material.dispose();
}
function snapshot() {
  const c = T.canvas;
  if (useData) return Promise.resolve(c.toDataURL("image/webp", 0.92));
  return new Promise(res => c.toBlob(b => res(b ? URL.createObjectURL(b) : c.toDataURL()), "image/webp", 0.92));
}
function pump() {
  if (pumping) return;
  pumping = true;
  const step = () => {
    const t0 = performance.now();
    while (queue.length && performance.now() - t0 < 14) {
      const job = queue.shift();
      const done = url => { urls.set(job.key, url); pending.delete(job.key); job.resolve(url); };
      try { renderThumb(job.look, job.w, job.h, job.view); snapshot().then(done); }   // the picture is taken now, encoding runs on the side
      catch (e) { console.warn("car3d thumb", job.look.body, e); pending.delete(job.key); job.resolve(""); }
    }
    if (queue.length) setTimeout(step, 0); else pumping = false;
  };
  setTimeout(step, 0);
}
/* c may be a car record or a look descriptor */
const asLook = c => c && c.body ? c : look(c);
function thumb(c, opt) {
  const o = Object.assign({ w: 480, h: 300, view: "34" }, opt), L = asLook(c), k = [key(L), o.w, o.h, o.view].join("@");
  if (urls.has(k)) return Promise.resolve(urls.get(k));
  if (pending.has(k)) return pending.get(k);
  const p = ready.then(ok => ok ? new Promise(resolve => { queue[o.urgent ? "unshift" : "push"]({ key: k, look: L, w: o.w, h: o.h, view: o.view, resolve }); pump(); }) : "");
  pending.set(k, p);
  return p;
}

let io = null;
const seen = new WeakMap();
function fill(el) {
  const c = el._look || (typeof carById === "function" ? carById(el.getAttribute("data-car3d")) : null);
  if (!c) return;
  const L = asLook(c), k = key(L);
  if (seen.get(el) === k && el.querySelector("img.r3d")) return;
  seen.set(el, k);
  thumb(L, { view: el.getAttribute("data-view") || "34" }).then(url => {
    if (!url || !el.isConnected || seen.get(el) !== k) return;
    let img = el.querySelector("img.r3d");
    if (!img) { img = document.createElement("img"); img.className = "r3d"; img.alt = ""; el.appendChild(img); }
    img.onerror = () => { if (!useData) { useData = true; urls.clear(); seen.delete(el); img.remove(); fill(el); } };
    img.src = url; el.classList.add("has3d");
  });
}
function observe(root) {
  root = root || document;
  const els = [...root.querySelectorAll("[data-car3d]")];
  if (root.matches && root.matches("[data-car3d]")) els.push(root);
  if (!window.IntersectionObserver) return els.forEach(fill);
  if (!io) io = new IntersectionObserver(entries => {
    for (const e of entries) if (e.isIntersecting) { io.unobserve(e.target); fill(e.target); }
  }, { rootMargin: "500px 200px" });
  els.forEach(el => { io.unobserve(el); if (el.querySelector("img.r3d") && seen.has(el)) return; io.observe(el); });
}

/* ───────────────────────── 10. turntable ───────────────────────── */
function mount(el, c, opt) {
  const o = Object.assign({ yaw: 0, spin: true }, opt);
  let dead = false, raf = 0, car = null, sh = null, R = null, current = c, ro = null, vis = null, visible = true;
  const still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  let yaw = o.yaw, pitch = 17, vel = 0, zoom = 1, idleAt = 0, last = 0;
  const canvas = document.createElement("canvas");
  canvas.style.cssText = "display:block;width:100%;height:100%;touch-action:pan-y;cursor:grab";
  canvas.setAttribute("aria-label", "3D model. Drag to turn."); canvas.setAttribute("role", "img"); canvas.tabIndex = 0;
  const pointers = new Map(); let pinch = 0;
  const bar = document.createElement("div"); bar.className = "car3d-zoom";
  bar.style.cssText = "position:absolute;right:8px;bottom:8px;display:flex;gap:6px";
  for (const [label, k, name] of [["+", 1.18, "Zoom in"], ["−", 1 / 1.18, "Zoom out"]]) {
    const b = document.createElement("button"); b.type = "button"; b.textContent = label; b.setAttribute("aria-label", name);
    b.style.cssText = "width:44px;height:44px;border:0;border-radius:6px;background:rgba(0,0,0,.45);color:#fff;font:600 22px/1 sans-serif;cursor:pointer";
    b.onclick = () => { zoom = clamp(zoom * k, 1, 2.2); apply(); }; bar.appendChild(b);
  }
  const apply = () => {
    if (!R || !car) return;
    aim(R.cam, 0, pitch, 24);
    const w = el.clientWidth || 600, h = el.clientHeight || 375;
    R.cam.aspect = w / h;
    R.cam.fov = 13; R.cam.updateProjectionMatrix();
    // fixed scale from the car's size, so it does not pump while turning
    const len = car.userData.length, dist = 24, halfW = Math.tan(13 * PI / 360) * dist * R.cam.aspect;
    const fit = Math.min(halfW * 2 * 0.86 / len, Math.tan(13 * PI / 360) * dist * 2 * 0.62 / 1.7);
    R.cam.zoom = fit * zoom; R.cam.updateProjectionMatrix();
    car.rotation.y = sh.rotation.z = 0;
    car.rotation.y = (38 * PI / 180) * 1 + yaw; sh.rotation.z = car.rotation.y;
    R.r.render(R.scene, R.cam);
  };
  const size = () => {
    if (!R) return;
    R.r.setPixelRatio(Math.min(window.devicePixelRatio || 1, (el.clientWidth || 600) < 700 ? 1.5 : 2));
    R.r.setSize(el.clientWidth || 600, el.clientHeight || 375, false); apply();
  };
  const put = () => {
    if (car) { R.scene.remove(car, sh); release(car); sh.geometry.dispose(); sh.material.dispose(); }
    car = build(asLook(current), { lod: "hi" }); sh = shadow(null, car.userData.length, car.userData.width);
    R.scene.add(car, sh);
    /* the light model shows at once; the detailed one takes its place when it has loaded */
    const who = current;
    if (window.Detail3D && who && Detail3D.has(who.id)) Detail3D.load(who.id).then(m => {
      if (!m || dead || current !== who || !R) return;
      R.scene.remove(car, sh); release(car); sh.geometry.dispose(); sh.material.dispose();
      car = buildDetail(asLook(who), m); sh = shadow(null, m.L, m.W); R.scene.add(car, sh); size();
    });
  };
  const tick = t => {
    if (dead) return;
    raf = requestAnimationFrame(tick);
    const dt = Math.min(0.05, (t - last) / 1000 || 0); last = t;
    if (!visible || document.hidden || pointers.size) return;
    let moving = false;
    if (Math.abs(vel) > 0.02) { yaw += vel * dt; vel *= Math.pow(0.08, dt); moving = true; idleAt = t + 2500; }
    else if (o.spin && !still && t > idleAt) { yaw += 0.22 * dt; moving = true; }
    if (moving) apply();
  };
  let px = 0, py = 0, pt = 0;
  const down = e => { pointers.set(e.pointerId, e); canvas.setPointerCapture?.(e.pointerId); px = e.clientX; py = e.clientY; pt = e.timeStamp; vel = 0; canvas.style.cursor = "grabbing"; };
  const move = e => {
    if (!pointers.has(e.pointerId)) return;
    pointers.set(e.pointerId, e);
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
      if (pinch) { zoom = clamp(zoom * d / pinch, 1, 2.2); apply(); }
      pinch = d; return;
    }
    const dx = e.clientX - px, dy = e.clientY - py, dt = Math.max(8, e.timeStamp - pt) / 1000;
    px = e.clientX; py = e.clientY; pt = e.timeStamp;
    yaw += dx * 0.01; vel = clamp(dx * 0.01 / dt, -8, 8);
    pitch = clamp(pitch + dy * 0.2, 3, 42);
    apply();
  };
  const up = e => { pointers.delete(e.pointerId); pinch = 0; idleAt = performance.now() + 2500; canvas.style.cursor = "grab"; if (e.timeStamp - pt > 80) vel = 0; };
  const keys = e => {
    if (e.key === "ArrowLeft") yaw -= 0.2; else if (e.key === "ArrowRight") yaw += 0.2; else if (e.key === "+" || e.key === "=") zoom = clamp(zoom * 1.15, 1, 2.2);
    else if (e.key === "-") zoom = clamp(zoom / 1.15, 1, 2.2); else return;
    e.preventDefault(); idleAt = performance.now() + 2500; apply();
  };
  const wheel = e => { if (e.ctrlKey || e.metaKey) { e.preventDefault(); zoom = clamp(zoom * Math.exp(-e.deltaY * 0.01), 1, 2.2); apply(); } };
  const start = () => {
    const r = newRenderer(canvas), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(13, 1.6, 1, 80);
    scene.environment = environment(r); lights(scene);
    R = { r, scene, cam };
  };
  ready.then(ok => {
    if (!ok || dead) return;
    if (getComputedStyle(el).position === "static") el.style.position = "relative";
    el.appendChild(canvas); el.appendChild(bar); el.classList.add("has3d");
    start(); put(); size();
    canvas.addEventListener("pointerdown", down); canvas.addEventListener("pointermove", move);
    canvas.addEventListener("pointerup", up); canvas.addEventListener("pointercancel", up);
    canvas.addEventListener("keydown", keys); canvas.addEventListener("wheel", wheel, { passive: false });
    canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); cancelAnimationFrame(raf); });
    canvas.addEventListener("webglcontextrestored", () => { R.scene.environment = environment(R.r); size(); raf = requestAnimationFrame(tick); });
    if (window.ResizeObserver) { ro = new ResizeObserver(size); ro.observe(el); }
    if (window.IntersectionObserver) { vis = new IntersectionObserver(es => { visible = es[es.length - 1].isIntersecting; if (visible) apply(); }); vis.observe(el); }
    idleAt = performance.now() + 1200;
    raf = requestAnimationFrame(tick);
  });
  return {
    setCar(next) { current = next; if (R) { put(); apply(); } },
    dispose() {
      dead = true; cancelAnimationFrame(raf); ro?.disconnect(); vis?.disconnect();
      if (R) { if (car) { release(car); sh.geometry.dispose(); sh.material.dispose(); } R.scene.environment?.dispose(); R.r.dispose(); R.r.forceContextLoss(); }
      canvas.remove(); bar.remove(); el.classList.remove("has3d");
    },
  };
}

/* ───────────────────────── 11. one merged mesh per car, for the car park ─────────────────────────
   Every part of a car in one set of arrays with per-vertex colour (stored as square root of linear),
   roughness and metalness, so thousands of triangles of many cars can be drawn in one call. */
const plain = l => Object.assign({}, l, { number: null, livery: null, premium: false, rim: "split", carbon: false,
  lightbar: false, horseshoe: 0, year: l.body === "f1" ? l.year : 0 });
const mergedCache = new Map();
function merged(carLook, lod) {
  const l = plain(carLook), k = key(l) + "@" + lod;
  let v = mergedCache.get(k); if (v) return v;
  const g = geometry(l, lod);
  let n = 0;
  for (const slot in g.slots) if (slot !== "shut") n += g.slots[slot].attributes.position.count;
  v = { count: n, position: new Float32Array(n * 3), normal: new Int8Array(n * 3), color: new Uint8Array(n * 3), surf: new Uint8Array(n * 2), length: g.L, width: g.W };
  let at = 0;
  for (const slot in g.slots) {
    if (slot === "shut") continue;
    const m = material(slot, l), a = g.slots[slot].attributes, c = a.position.count;
    const rgb = [m.color.r, m.color.g, m.color.b].map(x => Math.round(Math.sqrt(x) * 255));
    const rough = slot === "glass" || slot === "pane" ? 0.12 : m.clearcoat ? m.roughness * 0.75 : m.roughness;
    const metal = slot === "glass" || slot === "pane" ? 0.3 : m.metalness;
    v.position.set(a.position.array, at * 3);
    for (let i = 0; i < c * 3; i++) v.normal[at * 3 + i] = Math.round(a.normal.array[i] * 127);
    for (let i = at; i < at + c; i++) { v.color.set(rgb, i * 3); v.surf[i * 2] = rough * 255; v.surf[i * 2 + 1] = metal * 255; }
    at += c;
  }
  mergedCache.set(k, v);
  return v;
}

window.Car3D = { geometry, material, detailMat, decalTex, ready, look, key, build, buildDetail, thumb, observe, mount, merged, environment, lights, release, shadow, renderer: newRenderer };
})();
