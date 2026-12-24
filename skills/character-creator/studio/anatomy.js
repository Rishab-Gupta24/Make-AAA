// What lies between skeleton and skin. Four layers, as in life: bone gives fixed marks, muscle gives volume, fat softens and sinks, skin folds.
// Every form is a line on the standard body, given by the skeleton and not by point numbers. It is found once and then moves with any person.
(function (G) {
'use strict';
const C = Core, A = G.Anatomy = {}, { clamp, mix, smooth, noise } = C, sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], nor = a => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); }, off = (v, ax) => nor(add(v, ax, -dot(v, ax))), lerp = (a, b, t) => a.map((x, i) => mix(x, b[i], t));

/* Where a point lies ("on"):
   front, back   [x, y] in decimetres on the standard body, 166 cm tall, hips at 0.5, shoulders at 5
   face          [a, b] as everywhere in the creator: a = 1 middle of the eye, b = 0 line of the eyes, -1 the lips
   neck          [t, angle] t 0 at the collar, 1 under the skull
   upperarm, forearm, thigh, shin   [t, angle] t 0 at the upper joint, 1 at the lower one
                 angle 0 front (forearm: palm side), 90 outside (forearm: thumb side), 180 back, 270 inside
   trunk         [y, angle]
   hand, palm    [finger, t] finger 1 thumb to 5, t 0 wrist, 1 knuckle, 2 and 3 joints, 4 tip */
// name, layer, on, line, half width in dm, height in mm, kind, only (m: more on men, w: more on women)
A.FORMS = [
	// ---- bone: never moves, always readable
	['collarbone', 'bone', 'front', [[.24, 5.17], [.6, 5.25], [1.0, 5.36], [1.42, 5.36]], .11, 4.5, 'ridge'], ['pit of the neck', 'bone', 'front', [[0, 5.24]], .20, -5, 'point'], ['above collarbone', 'bone', 'front', [[.6, 5.52], [1.0, 5.58]], .17, -4, 'ridge'],
	['shoulder tip', 'bone', 'upperarm', [[-.06, 105]], .22, 3, 'point'], ['breastbone', 'bone', 'front', [[0, 4.95], [0, 4.3], [0, 3.65]], .13, -2.2, 'ridge'], ['rib arch', 'bone', 'front', [[.12, 3.35], [.45, 3.05], [.85, 2.55], [1.12, 2.15]], .15, 3.2, 'ridge'],
	['rib 6', 'rib', 'trunk', [[3.25, 35], [3.35, 65], [3.75, 100], [4.0, 130]], .09, 1.8, 'ridge'], ['rib 7', 'rib', 'trunk', [[2.95, 42], [3.0, 70], [3.4, 105], [3.65, 135]], .09, 1.9, 'ridge'], ['rib 8', 'rib', 'trunk', [[2.62, 50], [2.68, 75], [3.05, 108], [3.3, 138]], .09, 1.8, 'ridge'], ['rib 9', 'rib', 'trunk', [[2.32, 58], [2.38, 80], [2.7, 110], [2.95, 140]], .09, 1.5, 'ridge'],
	['hip point', 'bone', 'front', [[.98, 1.12]], .22, 4, 'point'], ['hip crest', 'bone', 'trunk', [[1.15, 45], [1.5, 75], [1.55, 100]], .14, 2.4, 'ridge'], ['neck vertebra', 'bone', 'back', [[0, 5.62]], .20, 4.5, 'point'],
	['shoulder blade ridge', 'bone', 'back', [[.45, 4.82], [.9, 5.0], [1.4, 5.22]], .13, 3.4, 'ridge'], ['shoulder blade edge', 'bone', 'back', [[.46, 4.7], [.48, 4.1], [.68, 3.6]], .14, 3.4, 'ridge'], ['shoulder blade tip', 'bone', 'back', [[.70, 3.55]], .2, 2.4, 'point'],
	['elbow', 'bone', 'upperarm', [[1.0, 180]], .20, 4.5, 'point'], ['elbow outside', 'bone', 'upperarm', [[.97, 100]], .16, 2, 'point'], ['elbow inside', 'bone', 'upperarm', [[.96, 262]], .17, 3.2, 'point'], ['forearm bone', 'bone', 'forearm', [[.12, 215], [.5, 222], [.9, 215]], .07, 1.6, 'ridge'], ['wrist bone', 'bone', 'forearm', [[.93, 205]], .13, 3.4, 'point'], ['thumb side of wrist', 'bone', 'forearm', [[.97, 92]], .12, 1.6, 'point'],
	['kneecap', 'bone', 'thigh', [[.985, 0]], .30, 5, 'point'], ['beside kneecap, inside', 'bone', 'thigh', [[.97, 312]], .16, -3, 'point'], ['beside kneecap, outside', 'bone', 'thigh', [[.97, 48]], .16, -3, 'point'], ['under kneecap', 'bone', 'shin', [[.085, 0]], .17, 3.2, 'point'], ['shinbone', 'bone', 'shin', [[.12, 352], [.4, 348], [.7, 342], [.92, 330]], .08, 2, 'ridge'],
	['ankle inside', 'bone', 'shin', [[.955, 268]], .20, 4.5, 'point'], ['ankle outside', 'bone', 'shin', [[.995, 100]], .19, 4.5, 'point'], ['hip bone hollow', 'muscle', 'thigh', [[.0, 105]], .5, -4, 'point'],
	...[2, 3, 4, 5].flatMap(f => [['knuckle ' + f, 'bone', 'hand', [[f, 1]], .11, 2.4, 'point'], ['finger joint ' + f, 'bone', 'hand', [[f, 2]], .08, .9, 'point']]), ['thumb joint', 'bone', 'hand', [[1, 2]], .10, 1.4, 'point'],
	// ---- tendons: thin, seen on lean and old people
	...[2, 3, 4, 5].map(f => ['tendon ' + f, 'tendon', 'hand', [[f * .35 + 2.2, .12], [f, .5], [f, .92]], .045, 1.3, 'ridge']), ...[2.5, 3.5, 4.5].map(f => ['between hand bones ' + (f | 0), 'tendon', 'hand', [[f, .45], [f, .85]], .07, -1.6, 'ridge']),
	['wrist tendon', 'tendon', 'forearm', [[.72, 4], [.97, 4]], .045, 1.5, 'ridge'], ['wrist tendon, thumb side', 'tendon', 'forearm', [[.72, 28], [.97, 30]], .045, 1.2, 'ridge'], ['heel tendon', 'tendon', 'shin', [[.62, 180], [.82, 180], [.99, 180]], .12, 3, 'ridge'], ['beside heel tendon, inside', 'tendon', 'shin', [[.78, 228], [.95, 222]], .15, -3.4, 'ridge'], ['beside heel tendon, outside', 'tendon', 'shin', [[.80, 132], [.96, 138]], .15, -3.4, 'ridge'],
	['behind knee, inside', 'tendon', 'thigh', [[.84, 226], [1.0, 236]], .10, 2.6, 'ridge'], ['behind knee, outside', 'tendon', 'thigh', [[.84, 132], [1.0, 124]], .10, 2.8, 'ridge'],
	// ---- muscle: from where it starts to where it holds on
	['neck strap', 'muscle', 'neck', [[.98, 112], [.62, 82], [.30, 48], [.02, 14]], .17, 3, 'belly'], ['trapezius', 'muscle', 'back', [[.22, 6.0], [.42, 5.65], [.85, 5.42], [1.35, 5.38]], .34, 5, 'belly'], ['trapezius, lower', 'cut', 'back', [[.10, 3.0], [.36, 3.9], [.62, 4.7]], .11, -1.6, 'ridge'], ['spine furrow', 'muscle', 'back', [[0, 5.0], [0, 3.6], [0, 2.2], [0, 1.25]], .15, -5, 'ridge'], ['back strap', 'muscle', 'back', [[.30, 1.15], [.30, 1.9], [.32, 2.9]], .24, 4, 'belly'],
	['broad back muscle', 'muscle', 'back', [[.62, 2.0], [1.0, 2.9], [1.32, 3.7], [1.52, 4.3]], .50, 6, 'belly'], ['under shoulder blade', 'muscle', 'back', [[.8, 4.35], [1.25, 4.6]], .32, 3, 'belly'], ['chest', 'muscle', 'front', [[.42, 4.0], [.85, 4.15], [1.3, 4.5], [1.62, 4.75]], .62, 7, 'belly', 'm'], ['chest edge', 'cut', 'front', [[.18, 3.62], [.65, 3.48], [1.1, 3.62], [1.42, 4.05]], .13, -3.2, 'ridge', 'm'], ['chest to shoulder', 'cut', 'front', [[1.12, 5.05], [1.42, 4.72], [1.62, 4.4]], .10, -2.8, 'ridge'],
	['side saw muscle 1', 'cut', 'trunk', [[3.55, 58], [3.75, 82]], .13, 2.4, 'belly'], ['side saw muscle 2', 'cut', 'trunk', [[3.2, 56], [3.42, 82]], .13, 2.6, 'belly'], ['side saw muscle 3', 'cut', 'trunk', [[2.85, 57], [3.08, 84]], .13, 2.4, 'belly'], ['side saw muscle 4', 'cut', 'trunk', [[2.52, 60], [2.75, 86]], .13, 2, 'belly'],
	['belly 1', 'cut', 'front', [[.30, 3.12]], .27, 2.4, 'point'], ['belly 2', 'cut', 'front', [[.31, 2.62]], .27, 2.4, 'point'], ['belly 3', 'cut', 'front', [[.31, 2.12]], .27, 2.2, 'point'], ['belly, lower', 'cut', 'front', [[.30, 1.65], [.24, .8]], .26, 1.6, 'belly'], ['middle line', 'cut', 'front', [[0, 3.35], [0, 2.6], [0, 1.75]], .09, -2.4, 'ridge'], ['side line', 'cut', 'front', [[.66, 3.0], [.72, 2.2], [.68, 1.4], [.42, .6]], .13, -2.6, 'ridge'], ['groin line', 'cut', 'front', [[.95, .95], [.62, .5], [.32, .1]], .12, -3, 'ridge'], ['flank', 'muscle', 'trunk', [[1.85, 58], [1.9, 88]], .34, 3.2, 'belly'],
	['shoulder, front', 'muscle', 'upperarm', [[-.02, 38], [.22, 48], [.50, 82]], .32, 4.5, 'belly'], ['shoulder, side', 'muscle', 'upperarm', [[-.04, 95], [.22, 92], [.52, 88]], .34, 5, 'belly'], ['shoulder, back', 'muscle', 'upperarm', [[-.02, 150], [.22, 140], [.50, 98]], .32, 4.5, 'belly'], ['below shoulder', 'cut', 'upperarm', [[.42, 40], [.56, 86], [.42, 135]], .11, -2.6, 'ridge'],
	['biceps', 'muscle', 'upperarm', [[.26, 350], [.60, 356], [.92, 365]], .34, 6, 'belly'], ['beside biceps, outside', 'cut', 'upperarm', [[.5, 55], [.72, 58], [.92, 55]], .09, -2.4, 'ridge'], ['beside biceps, inside', 'cut', 'upperarm', [[.3, 295], [.6, 295], [.9, 300]], .10, -2.6, 'ridge'], ['triceps, long head', 'muscle', 'upperarm', [[.18, 215], [.42, 212], [.68, 200]], .28, 5, 'belly'], ['triceps, outer head', 'muscle', 'upperarm', [[.20, 148], [.42, 140], [.64, 148]], .26, 5, 'belly'], ['triceps tendon', 'cut', 'upperarm', [[.66, 178], [.92, 180]], .15, -2.2, 'ridge'],
	['forearm ridge', 'muscle', 'forearm', [[-.14, 78], [.08, 72], [.30, 72], [.58, 80]], .24, 5, 'belly'], ['forearm, back', 'muscle', 'forearm', [[.03, 135], [.22, 140], [.55, 160]], .26, 3.6, 'belly'], ['forearm, front', 'muscle', 'forearm', [[.03, 315], [.22, 322], [.58, 345]], .30, 4.4, 'belly'], ['crook of the arm', 'muscle', 'forearm', [[.03, 20]], .20, -3, 'point'],
	['ball of the thumb', 'muscle', 'palm', [[1.2, .35], [1, 1.0]], .20, 2.6, 'belly'], ['edge of the hand', 'muscle', 'palm', [[4.9, .25], [5, .8]], .17, 2.2, 'belly'], ['hollow of the hand', 'muscle', 'palm', [[3.2, .55]], .18, -2, 'point'], ['between thumb and hand', 'muscle', 'hand', [[1.6, .8]], .16, 2, 'point'],
	['buttock', 'muscle', 'back', [[.45, 1.0], [.85, .55], [1.15, .1]], .55, 6, 'belly'], ['low back dimple', 'cut', 'back', [[.36, 1.22]], .15, -3, 'point'], ['buttock fold', 'fold', 'back', [[.22, -.42], [.62, -.52], [1.1, -.40]], .10, -3.4, 'ridge'],
	['thigh, front', 'muscle', 'thigh', [[.10, 8], [.42, 4], [.80, 0]], .40, 6, 'belly'], ['thigh, outside', 'muscle', 'thigh', [[.16, 58], [.45, 54], [.84, 40]], .40, 6, 'belly'], ['thigh, teardrop', 'muscle', 'thigh', [[.62, 322], [.80, 318], [.95, 326]], .28, 6.5, 'belly'], ['thigh, slanting muscle', 'cut', 'thigh', [[.02, 20], [.3, 338], [.62, 300], [.95, 275]], .13, -2.6, 'ridge'], ['thigh, side band', 'cut', 'thigh', [[.2, 92], [.55, 90], [.92, 86]], .15, -3, 'ridge'], ['above kneecap', 'cut', 'thigh', [[.86, 350], [.88, 0], [.86, 12]], .12, -2, 'ridge'],
	['back of thigh, outside', 'muscle', 'thigh', [[.18, 160], [.5, 152], [.86, 134]], .32, 5, 'belly'], ['back of thigh, inside', 'muscle', 'thigh', [[.18, 200], [.5, 205], [.86, 224]], .32, 5, 'belly'], ['hollow of the knee', 'muscle', 'thigh', [[1.0, 180]], .22, -2.4, 'point'],
	['calf, inside', 'muscle', 'shin', [[.05, 205], [.24, 216], [.46, 214]], .36, 8, 'belly'], ['calf, outside', 'muscle', 'shin', [[.04, 155], [.19, 145], [.38, 148]], .33, 6.5, 'belly'], ['calf edge', 'cut', 'shin', [[.40, 140], [.47, 180], [.52, 220]], .11, -2.4, 'ridge'], ['shin, outside', 'muscle', 'shin', [[.10, 28], [.32, 30], [.66, 22]], .24, 3.6, 'belly'], ['lower calf', 'muscle', 'shin', [[.36, 108], [.60, 118]], .24, 2.6, 'belly'],
	// ---- fat: gathers in certain places, round and soft
	['belly pad', 'fat', 'front', [[0, 1.55], [0, .75]], 1.05, 26, 'belly'], ['love handle', 'fat', 'trunk', [[1.75, 75], [1.75, 110]], .55, 14, 'belly'], ['chest fat', 'fat', 'front', [[.75, 3.75]], .62, 10, 'point', 'm'], ['back fold', 'fat', 'back', [[.8, 3.3], [1.25, 3.4]], .34, 7, 'belly'], ['arm fat', 'fat', 'upperarm', [[.25, 185], [.75, 190]], .45, 8, 'belly'], ['outer thigh', 'fat', 'thigh', [[.05, 95], [.4, 90]], .6, 12, 'belly', 'w'], ['inner thigh', 'fat', 'thigh', [[.05, 275], [.45, 270]], .5, 9, 'belly'], ['knee pad', 'fat', 'thigh', [[.93, 300]], .3, 5, 'point'], ['double chin', 'fat', 'neck', [[.72, 0], [.80, 50]], .42, 9, 'belly'], ['cheek fat', 'fat', 'face', [[1.35, -.95]], .42, 5, 'point'], ['soft hand', 'fat', 'hand', [[2.5, .7], [4.5, .7]], .3, 2, 'belly'],
	// ---- age: fat pads slide down, skin follows
	['cheek pad, high', 'young', 'face', [[1.15, -.42]], .30, 1.8, 'point'], ['fold beside nose', 'old', 'face', [[.72, -.52], [.96, -.80], [1.10, -1.05]], .15, 2.2, 'ridge'], ['jowl', 'old', 'face', [[1.05, -1.48], [1.45, -1.42]], .24, 3.6, 'belly'], ['before the jowl', 'old', 'face', [[.80, -1.60]], .12, -1.4, 'point'], ['under the eye', 'old', 'face', [[.50, -.26], [.80, -.44], [1.15, -.50]], .08, -1.3, 'ridge'], ['heavy lid', 'old', 'face', [[1.0, .17], [1.35, .10], [1.55, -.02]], .08, 1.3, 'ridge'], ['neck cord', 'old', 'neck', [[.72, 14], [.35, 12], [.08, 8]], .07, 2.6, 'ridge'], ['belly sinks', 'old', 'front', [[0, .72]], .8, 7, 'point'], ['chest sinks', 'old', 'front', [[.72, 3.5]], .42, 5, 'point'], ['arm hangs', 'old', 'upperarm', [[.4, 200], [.8, 195]], .3, 4, 'belly'], ['above knee', 'old', 'thigh', [[.88, 0]], .32, 2.6, 'point'],
	// ---- planes of the face: where light breaks
	['brow ridge', 'plane', 'face', [[.38, .20], [.80, .34], [1.30, .32], [1.68, .12]], .10, 1.5, 'ridge', 'm'], ['between the brows', 'plane', 'face', [[0, .22]], .13, .7, 'point', 'm'], ['temple edge', 'plane', 'face', [[1.74, .25], [1.74, .7], [1.55, 1.3]], .11, 1, 'ridge'], ['temple', 'lean', 'face', [[2.15, .45]], .30, -2.4, 'point'], ['nose edge', 'plane', 'face', [[.12, -.10], [.15, -.30], [.17, -.48]], .035, .5, 'ridge'], ['nose bone', 'plane', 'face', [[0, -.20]], .07, .5, 'point', 'm'],
	['cheekbone', 'plane', 'face', [[1.10, -.44], [1.55, -.36], [2.05, -.18], [2.45, -.04]], .14, 1.7, 'ridge'], ['under cheekbone', 'lean', 'face', [[1.30, -.85], [1.75, -.66], [2.15, -.46]], .20, -2.6, 'belly'], ['jaw line', 'plane', 'face', [[2.02, -.86], [1.88, -1.14], [1.42, -1.44], [.72, -1.64]], .12, 1.5, 'ridge', 'm'], ['chin', 'plane', 'face', [[.26, -1.58]], .13, .9, 'point', 'm'], ['under the lip', 'plane', 'face', [[-.32, -1.27], [0, -1.30], [.32, -1.27]], .07, -.9, 'ridge'], ['groove under nose', 'plane', 'face', [[.10, -.66], [.13, -.84]], .025, .35, 'ridge'],
	['chewing muscle', 'muscle', 'face', [[1.86, -.66], [1.72, -1.14]], .24, 2.4, 'belly'], ['corner of the mouth', 'plane', 'face', [[1.02, -1.02]], .07, .7, 'point'], ["Adam's apple", 'plane', 'neck', [[.42, 0]], .15, 5, 'point', 'm'],
];
A.LAYER = { bone: 'Bone', muscle: 'Muscle', tendon: 'Tendons', fat: 'Fat', plane: 'Planes of the face', age: 'Sinking with age' };

let J, F, tris, N0; const ONE = {};
function frames() {
	const j = C.meta.joints, V = C.stdV, g = k => C.middle(V, j['joint-' + k]); J = {}; for (const k in j) J[k.slice(6)] = g(k.slice(6)); J.palm = null;
	const L = (a, b, f, o) => { const ax = nor(sub(b, a)), fr = off(f, ax); let ou = off(add(o, fr, -dot(o, fr)), ax); return { a, b, f: fr, o: ou }; }, S = J['l-shoulder'], E = J['l-elbow'], H = J['l-hand'];
	// the palm is the side to which the fingers bend
	const ax = nor(sub(J['l-finger-3-1'], H)), palm = off(sub(J['l-finger-3-4'], J['l-finger-3-1']), ax), thumb = off(sub(J['l-finger-2-1'], J['l-finger-5-1']), ax);
	F = { upperarm: L(S, E, sub(H, E), [1, 1, 0]), forearm: null, wrist: L(E, H, palm, thumb), thigh: L(J['l-upper-leg'], J['l-knee'], [0, 0, 1], [1, 0, 0]), shin: L(J['l-knee'], J['l-ankle'], [0, 0, 1], [1, 0, 0]), neck: { a: [0, 5.3, 0], b: [0, 6.45, .25], f: [0, 0, 1], o: [1, 0, 0] } };
	// two bones turn round each other: at the elbow the forearm follows the upper arm, at the wrist the palm
	F.forearm = L(E, H, F.upperarm.f, F.upperarm.o); J.side = thumb; J.palm = palm;
}
/** First skin seen from o along d. inside: looking outward from within. */
function cast(o, d, inside) {
	const P = tris.P, T = tris.t; let best = 1e9, r = null;
	for (let i = 0; i < T.length; i += 3) { const a = T[i], b = T[i + 1], c = T[i + 2], x1 = P[b] - P[a], y1 = P[b + 1] - P[a + 1], z1 = P[b + 2] - P[a + 2], x2 = P[c] - P[a], y2 = P[c + 1] - P[a + 1], z2 = P[c + 2] - P[a + 2], px = d[1] * z2 - d[2] * y2, py = d[2] * x2 - d[0] * z2, pz = d[0] * y2 - d[1] * x2, D = x1 * px + y1 * py + z1 * pz; if (inside ? D > -1e-12 : D < 1e-12) continue; const sx = o[0] - P[a], sy = o[1] - P[a + 1], sz = o[2] - P[a + 2], u = (sx * px + sy * py + sz * pz) / D; if (u < 0 || u > 1) continue; const qx = sy * z1 - sz * y1, qy = sz * x1 - sx * z1, qz = sx * y1 - sy * x1, v = (d[0] * qx + d[1] * qy + d[2] * qz) / D; if (v < 0 || u + v > 1) continue; const t = (x2 * qx + y2 * qy + z2 * qz) / D; if (t > 0 && t < best) { best = t; r = [x1, y1, z1, x2, y2, z2]; } }
	return r ? { p: add(o, d, best), n: nor(cross(r.slice(0, 3), r.slice(3))) } : null;
}
const spline = (p, t) => { if (p.length < 2) return p[0]; const x = t * (p.length - 1), i = Math.min(p.length - 2, x | 0), f = x - i, q = k => p[clamp(k, 0, p.length - 1)], [a, b, c, d] = [q(i - 1), q(i), q(i + 1), q(i + 2)]; return b.map((_, k) => .5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f * f * f)); };
/** A place on the left half of the standard body: { p: where, n: which way the skin looks } */
A.at = (on, [u, v]) => {
	if (on === 'front') return cast([u, v, 9], [0, 0, -1]); if (on === 'back') return cast([u, v, -9], [0, 0, 1]);
	if (on === 'face') return cast([u * C.ex, C.ey + v * (v > 0 ? C.up : C.em), 9], [0, 0, -1]);
	const h = v * Math.PI / 180; if (on === 'trunk') return cast([0, u, .3], [Math.sin(h), 0, Math.cos(h)], true);
	if (on === 'hand' || on === 'palm') { const s = on === 'palm' ? 1 : -1, H = J['l-hand'], f = clamp(Math.round(u), 1, 5), K = (k, i) => J[`l-finger-${k}-${i}`]; let o, d = J.palm; if (v <= 1) { const lo = clamp(Math.floor(u), 1, 4), k = lerp(K(lo, 1), K(lo + 1, 1), clamp(u - lo)), w = add(H, J.side, (3.2 - u) * .11); o = lerp(w, k, v); if (u < 2) d = off(J.palm, nor(sub(k, w))); } else { const i = Math.min(3, v | 0), a = K(f, i), b = K(f, i + 1), ax = nor(sub(b, a)); o = add(lerp(a, b, v - i), J.side, (u - f) * .3); d = off(f === 1 ? add(J.palm, J.side, -1.2) : J.palm, ax); } return cast(o, d.map(x => x * s), true); }
	const L = F[on], ax = sub(L.b, L.a); let f = L.f, o = L.o; if (on === 'forearm') { const k = smooth(.05, .95, u), W = F.wrist, n = nor(ax); f = off(lerp(L.f, W.f, k), n); o = off(add(lerp(L.o, W.o, k), f, -dot(lerp(L.o, W.o, k), f)), n); } const d = nor(add(f.map(x => x * Math.cos(h)), o, Math.sin(h)));
	return cast(add(L.a, ax, u), d, true);
};
/** Finds for every form the points it moves and how much. Once, on the standard body. */
A.build = () => {
	const V = C.stdV, S = C.level[0], q = S.f, t = new Uint32Array(q.length / 4 * 6); for (let i = 0, k = 0; i < q.length; i += 4, k += 6) t.set([q[i], q[i + 1], q[i + 2], q[i], q[i + 2], q[i + 3]].map(x => 3 * x), k); tris = { P: V, t }; frames();
	const P = C.surface(C.std.r, V, 2), l = C.level[2], N = C.normals(l, P), n = P.length / 3, lay = Array.from({ length: 180 }, () => []), row = y => clamp(((y + 8.6) * 10) | 0, 0, 179); for (let i = 0; i < n; i++) lay[row(P[3 * i + 1])].push(i); A.lost = []; A.weight = {};
	for (const [name, layer, on, path, w, h, kind] of A.FORMS) {
		const m = path.length < 2 ? 1 : 11, pts = []; for (let i = 0; i < m; i++) { const x = A.at(on, m < 2 ? path[0] : spline(path, i / (m - 1))); if (x) pts.push(x); } if (pts.length < m * .7) { A.lost.push(name); continue; }
		const I = [], W = [], reach = kind === 'ridge' ? w * 1.7 : w, best = new Map();
		for (const s of pts.every(x => Math.abs(x.p[0]) < .02) ? [1] : [1, -1]) {
			const Q = pts.map(x => ({ p: [x.p[0] * s, x.p[1], x.p[2]], n: [x.n[0] * s, x.n[1], x.n[2]] })), lo = [0, 1, 2].map(k => Math.min(...Q.map(x => x.p[k])) - reach), hi = [0, 1, 2].map(k => Math.max(...Q.map(x => x.p[k])) + reach);
			for (let r = row(lo[1]); r <= row(hi[1]); r++) for (const i of lay[r]) {
				const x = P[3 * i], y = P[3 * i + 1], z = P[3 * i + 2]; if (x < lo[0] || x > hi[0] || y < lo[1] || y > hi[1] || z < lo[2] || z > hi[2]) continue; let d = 1e9, at = 0, nn = Q[0].n;
				if (m < 2) d = Math.hypot(x - Q[0].p[0], y - Q[0].p[1], z - Q[0].p[2]); else for (let k = 0; k < Q.length - 1; k++) { const a = Q[k].p, b = Q[k + 1].p, e = sub(b, a), g = clamp(((x - a[0]) * e[0] + (y - a[1]) * e[1] + (z - a[2]) * e[2]) / (dot(e, e) || 1e-9)), c = Math.hypot(x - a[0] - g * e[0], y - a[1] - g * e[1], z - a[2] - g * e[2]); if (c < d) { d = c; at = (k + g) / (Q.length - 1); nn = g < .5 ? Q[k].n : Q[k + 1].n; } }
				if (d >= reach) continue; const u = d / w, face = smooth(-.15, .45, N[3 * i] * nn[0] + N[3 * i + 1] * nn[1] + N[3 * i + 2] * nn[2]); if (!face) continue;
				const g = face * (kind === 'ridge' ? Math.exp(-2.6 * u * u) * smooth(1.7, 1.3, u) * smooth(0, .14, at + .03) * smooth(1, .86, at - .03) : (1 - u * u) ** 2 * (kind === 'belly' ? .25 + .75 * Math.sin(Math.PI * clamp(at)) ** .7 : 1)); if (g > .004) best.set(i, Math.max(best.get(i) || 0, g));
			}
		}
		for (const [i, g] of best) { I.push(i); W.push(g * h); } A.weight[name] = { i: Uint32Array.from(I), w: Float32Array.from(W) };
	}
	A.ready = true;
};
/** How strongly each layer shows on this person. */
A.power = r => {
	const b = r.body, a = r.anatomy, m = b.muscle, w = b.weight, old = smooth(34, 80, b.years), lean = clamp(1.32 - 1.32 * w - .12 * (1 - b.gender)), hunger = +(r.life.hunger || 0), l = clamp(lean + hunger * .5), age = a.age * old;
	return { bone: a.bone * (.42 + .72 * l + .15 * old), rib: a.bone * smooth(.62, 1, l) * 1.3 * (1 - .4 * m), tendon: a.tendon * l * (.45 + .45 * m + .55 * old), muscle: a.muscle * (.12 + 1.15 * m) * (.45 + .55 * l) * mix(.62, 1, b.gender) * (1 - .3 * age), cut: a.muscle * (.05 + 1.2 * m * m) * smooth(.3, 1, l) * mix(.55, 1, b.gender) * (1 - .4 * age), fat: a.fat * clamp(w * 1.9 - .95, -.12, 1), fold: a.fat * (.5 + .6 * w), young: a.age * (1 - smooth(24, 58, b.years)) * (.5 + w), old: age * (.55 + .7 * w), plane: a.plane, lean: a.plane * (l * .8 - .15 + hunger * .6 + .2 * old) };
};
A.only = (o, g) => o === 'm' ? mix(.22, 1, g) : o === 'w' ? mix(1.1, .4, g) : 1;
/** Bone, muscle, fat and age under this skin. P: smoothed points of any level, changed in place. */
A.apply = (r, P, level) => {
	if (!r.anatomy || !A.ready) return P; const n = P.length / 3, p = A.power(r), N = C.normals(C.level[level], P), d = new Float32Array(n), down = new Float32Array(n), own = r.anatomy.forms || {};
	for (const f of A.FORMS) { const w = A.weight[f[0]]; if (!w) continue; const s = p[f[1]] * A.only(f[7], r.body.gender) * (own[f[0]] === undefined ? 1 : own[f[0]]); if (Math.abs(s) < .004) continue; const sink = f[1] === 'old' || f[1] === 'fat' ? .35 : 0; for (let k = 0; k < w.i.length; k++) { const i = w.i[k]; if (i >= n) continue; const x = w.w[k] * s; d[i] += x; if (sink && x > 0) down[i] += x * sink; } }
	const T = r.body.height ? 1 : 1; for (let i = 0; i < n; i++) if (d[i]) { const x = d[i] * .01 * T; P[3 * i] += N[3 * i] * x; P[3 * i + 1] += N[3 * i + 1] * x - down[i] * .01; P[3 * i + 2] += N[3 * i + 2] * x; } return P;
};
// ---------------------------------------------------------------- the skin of the body: veins, creases, worn and reddened places
const bend = (path, wild, seed) => (t, k) => k === 0 ? 0 : (noise(t * 7 + seed, seed * 3) - .5) * wild;
A.LINES = [
	// kind, on, line, width mm, depth mm
	['vein', 'forearm', [[.10, 28], [.35, 40], [.65, 20], [.93, 48]], 1.5, .9], ['vein', 'forearm', [[.12, 330], [.45, 345], [.62, 370]], 1.3, .7], ['vein', 'forearm', [[.35, 120], [.65, 112], [.98, 128]], 1.4, .8], ['vein', 'upperarm', [[.18, 12], [.55, 18], [.98, 8]], 1.5, .7], ['vein', 'hand', [[2.5, .15], [2.45, .5], [2.6, .85]], 1.4, .9], ['vein', 'hand', [[3.9, .1], [3.5, .45], [3.55, .85]], 1.5, 1], ['vein', 'hand', [[3.6, .4], [4.5, .6], [4.5, .88]], 1.3, .8], ['vein', 'shin', [[.35, 300], [.6, 285], [.9, 292]], 1.5, .6],
	['crease', 'upperarm', [[1.0, 310], [1.01, 360], [1.0, 410]], 1.1, .8], ['crease', 'forearm', [[.965, -50], [.975, 0], [.965, 50]], .8, .6], ['crease', 'forearm', [[1.0, -45], [1.012, 0], [1.0, 45]], .9, .7], ['crease', 'thigh', [[1.01, 130], [1.0, 180], [1.01, 230]], 1.2, .8], ['fold', 'trunk', [[2.0, 8], [1.92, 40], [2.0, 74]], 1.8, .8], ['fold', 'trunk', [[.78, 0.1], [.86, 30], [1.05, 55]], 2, 1], ['crease', 'neck', [[.30, 95], [.24, 140], [.24, 179]], 1.2, .6],
	...[2, 3, 4, 5].flatMap(f => [1.93, 2, 2.07, 2.96, 3.02].map((t, i) => ['joint', 'hand', [[f - .17, t], [f, t + .015], [f + .17, t]], .55, i > 2 ? .22 : .4])), ...[2, 3, 4, 5].flatMap(f => [1.45, 2, 3].map(t => ['crease', 'palm', [[f - .2, t], [f, t + .02], [f + .2, t]], .6, .45])), ...[1.94, 2.02].map(t => ['joint', 'hand', [[.85, t], [1.15, t]], .6, .35]),
	['crease', 'palm', [[1.9, .85], [2.0, .45], [2.7, .08]], .8, .6], ['crease', 'palm', [[1.95, .8], [3.2, .55], [4.7, .35]], .7, .5], ['crease', 'palm', [[2.5, .98], [3.5, .75], [5, .68]], .7, .5],
	...[-.03, 0, .03].map(t => ['crease', 'upperarm', [[1 + t, 160], [1.005 + t, 180], [1 + t, 200]], .7, .45]), ...[.88, .91].map(t => ['joint', 'thigh', [[t, 335], [t + .012, 0.1], [t, 25]], .9, .4])
].map((l, i) => { if (l[1] === 'thigh' && l[0] === 'joint') l[2] = [[l[2][0][0], -25], l[2][1], l[2][2]]; return [...l, i]; });
A.WARM = [['upperarm', [1.0, 180], 26], ['thigh', [.985, 0], 36], ['shin', [.09, 0], 22], ...[2, 3, 4, 5].flatMap(f => [['hand', [f, 1], 9], ['hand', [f, 2], 7], ['hand', [f, 3.9], 7]]), ['shin', [1.02, 180], 20], ['back', [.6, -.1], 40]];
A.skin = (r, s) => {
	const p = A.power(r), old = smooth(30, 80, r.body.years), b = r.body, v = r.anatomy.vein * clamp(p.tendon * 1.15 - .25 + .2 * b.muscle), dark = r.skin.tone;
	for (const [kind, on, path, w, h, k] of A.LINES) {
		const go = kind === 'vein' ? v : kind === 'fold' ? clamp(b.weight * 1.4 - .45 + .3 * old) : kind === 'joint' ? .55 + .7 * old : .6 + .5 * old; if (go < .05) continue; const wild = bend(path, kind === 'vein' ? 16 : 3, k + r.seed), m = kind === 'vein' ? 14 : 7, L = [];
		for (let i = 0; i < m; i++) { const t = i / (m - 1), q = spline(path, t), x = A.at(on, on === 'hand' || on === 'palm' ? [q[0] + (kind === 'vein' ? wild(t, 1) * .012 : 0), q[1]] : [q[0], q[1] + wild(t, 1)]); if (x) L.push(x.p); }
		for (const side of [1, -1]) { const Q = L.map(x => [x[0] * side, x[1], x[2]]); C.along(s, Q, w * 3.2, (i, d, t) => { const g = Math.exp(-((d / w) ** 2)) * smooth(0, .12, t) * smooth(1, .88, t); if (kind === 'vein') { s.h[i] += go * h * g; C.ink(s, i, [.24, .27, .36], .20 * go * g * (1 - .75 * dark)); } else { s.h[i] += go * h * (-g + .35 * Math.exp(-((d / w - 1.9) ** 2)) * smooth(0, .12, t) * smooth(1, .88, t)); C.ink(s, i, [.42, .20, .16], .12 * go * g); } }, 2); }
	}
	for (const [on, at, mm] of A.WARM) { const x = A.at(on, at); if (x) for (const side of [1, -1]) C.along(s, [[x.p[0] * side, x.p[1], x.p[2]]], mm, (i, d) => { const q = 1 - (d / mm) ** 2; C.ink(s, i, [.70, .26, .19], .16 * (.5 + r.skin.red) * q * q * (1 - .6 * dark)); s.shine[i] += .06 * q * q; }, 1); }
};
})(globalThis);
