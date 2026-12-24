// The part without a screen: body shapes, smoothing, sculpting, wrinkles, scars, export.
// Lengths inside are decimetres (as in MakeHuman), +Y up, the face looks along +Z. Files are written in metres.
(function (G) {
'use strict';
const C = G.Core = {}, clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
C.clamp = clamp; C.mix = mix; C.smooth = smooth;
C.random = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hash = (x, y) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const noise = C.noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return mix(mix(hash(i, j), hash(i + 1, j), u), mix(hash(i, j + 1), hash(i + 1, j + 1), u), v); };

// ---------------------------------------------------------------- data
C.load = async pack => {
	const raw = Uint8Array.from(atob(pack), c => c.charCodeAt(0)), buf = await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new DataView(buf).getUint32(0, true);
	const M = C.meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), T = { float32: Float32Array, uint16: Uint16Array, int16: Int16Array, uint8: Uint8Array };
	const get = k => { const h = M.head[k]; return new T[h.type](buf, 4 + n + h.at, h.n); };
	C.v0 = get('v'); C.f = Uint32Array.from(get('f')); C.uv0 = get('uv'); C.fuv = Uint32Array.from(get('fuv')); C.wi = get('wi'); C.ww = get('ww'); C.target = {};
	for (const k in M.targets) C.target[k] = { gap: get('t:' + k), d: get('d:' + k), s: M.targets[k] };
	// One slider for each pair of opposites, and for left and right together
	const pair = [['decr', 'incr'], ['in', 'out'], ['down', 'up'], ['backward', 'forward'], ['concave', 'convex'], ['uncompress', 'compress'], ['less', 'more'], ['small', 'big'], ['narrow', 'wide']]; C.control = {};
	for (const k in C.target) {
		const [d, q] = k.split('/'); if (/^(race|build|height|face)$/.test(d)) continue;
		const side = /^[lr]-/.test(q) ? q[0] : '', b = side ? q.slice(2) : q, e = b.split('-').pop(), p = pair.find(p => p.includes(e)), name = d + '/' + (p ? b.slice(0, -e.length - 1) : b), c = C.control[name] = C.control[name] || { neg: [], pos: [] };
		(p && p[0] === e ? c.neg : c.pos).push([k, side]);
	}
	const N0 = 13380, a = C.L1 = topology(C.f, N0), b = C.L2 = topology(a.quads, a.total), ua = topology(C.fuv, C.uv0.length / 2), ub = topology(ua.quads, ua.total);
	C.uv1 = linear(ua, C.uv0, 2); C.uv2 = linear(ub, C.uv1, 2); C.level = [{ f: C.f, u: C.fuv, uv: C.uv0, n: N0 }, { f: a.quads, u: ua.quads, uv: C.uv1, n: a.total }, { f: b.quads, u: ub.quads, uv: C.uv2, n: b.total }];
	for (const l of C.level) split(l);
	atlas();
};
function topology(f, n) {
	const m = f.length / 4, at = new Map(), ea = [], eb = [], e1 = [], e2 = [], fe = new Uint32Array(m * 4);
	for (let i = 0; i < m; i++) for (let k = 0; k < 4; k++) {
		const a = f[4 * i + k], b = f[4 * i + (k + 1) % 4], key = a < b ? a * 1e6 + b : b * 1e6 + a; let e = at.get(key);
		if (e === undefined) { at.set(key, e = ea.length); ea.push(a); eb.push(b); e1.push(i); e2.push(-1); } else e2[e] = i;
		fe[4 * i + k] = e;
	}
	const ne = ea.length, q = new Uint32Array(m * 16);
	for (let i = 0; i < m; i++) for (let k = 0; k < 4; k++) q.set([f[4 * i + k], n + fe[4 * i + k], n + ne + i, n + fe[4 * i + (k + 3) % 4]], 16 * i + 4 * k);
	return { f, n, m, ne, ea: Uint32Array.from(ea), eb: Uint32Array.from(eb), e1: Int32Array.from(e1), e2: Int32Array.from(e2), quads: q, total: n + ne + m };
}
function linear(T, P, d) {
	const o = new Float32Array(T.total * d); o.set(P.subarray(0, T.n * d));
	for (let e = 0; e < T.ne; e++) for (let k = 0; k < d; k++) o[(T.n + e) * d + k] = (P[T.ea[e] * d + k] + P[T.eb[e] * d + k]) / 2;
	for (let i = 0; i < T.m; i++) for (let k = 0; k < d; k++) o[(T.n + T.ne + i) * d + k] = (P[T.f[4 * i] * d + k] + P[T.f[4 * i + 1] * d + k] + P[T.f[4 * i + 2] * d + k] + P[T.f[4 * i + 3] * d + k]) / 4;
	return o;
}
// Catmull-Clark: the rule by which film studios round their models
function round(T, P) {
	const { n, ne, m, f, ea, eb, e1, e2 } = T, o = new Float32Array(T.total * 3), F = (n + ne) * 3, S = new Float32Array(n * 3), R = new Float32Array(n * 3), B = new Float32Array(n * 3), c = new Uint8Array(n), b = new Uint8Array(n);
	for (let i = 0; i < m; i++) for (let k = 0; k < 3; k++) { const x = o[F + 3 * i + k] = (P[3 * f[4 * i] + k] + P[3 * f[4 * i + 1] + k] + P[3 * f[4 * i + 2] + k] + P[3 * f[4 * i + 3] + k]) / 4; for (let q = 0; q < 4; q++) S[3 * f[4 * i + q] + k] += x; }
	for (let e = 0; e < ne; e++) {
		const p = ea[e], q = eb[e], edge = e2[e] < 0; c[p]++; c[q]++; if (edge) { b[p]++; b[q]++; }
		for (let k = 0; k < 3; k++) { const h = (P[3 * p + k] + P[3 * q + k]) / 2; R[3 * p + k] += h; R[3 * q + k] += h; if (edge) { B[3 * p + k] += h; B[3 * q + k] += h; } o[3 * (n + e) + k] = edge ? h : (2 * h + o[F + 3 * e1[e] + k] + o[F + 3 * e2[e] + k]) / 4; }
	}
	for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const j = 3 * i + k, v = c[i]; o[j] = b[i] ? (b[i] === 2 ? B[j] / 4 + P[j] / 2 : P[j]) : v < 3 ? P[j] : (S[j] / v + 2 * R[j] / v + (v - 3) * P[j]) / v; }
	return o;
}
// Screens need one point for each pair of place and texture place
function split(l) {
	const at = new Map(), p = [], u = [], q = new Uint32Array(l.f.length);
	for (let i = 0; i < q.length; i++) { const k = l.f[i] * 1e6 + l.u[i]; let j = at.get(k); if (j === undefined) { at.set(k, j = p.length); p.push(l.f[i]); u.push(l.u[i]); } q[i] = j; }
	l.p = Uint32Array.from(p); l.pu = Uint32Array.from(u); l.tri = new Uint32Array(q.length / 4 * 6); for (let i = 0, t = 0; i < q.length; i += 4) { l.tri.set([q[i], q[i + 1], q[i + 2], q[i], q[i + 2], q[i + 3]], t); t += 6; }
	l.st = new Float32Array(p.length * 2); for (let i = 0; i < p.length; i++) { l.st[2 * i] = l.uv[2 * u[i]]; l.st[2 * i + 1] = 1 - l.uv[2 * u[i] + 1]; }
}
C.normals = (l, P) => {
	const f = l.f, N = new Float32Array(P.length);
	for (let i = 0; i < f.length; i += 4) {
		const a = 3 * f[i], b = 3 * f[i + 1], c = 3 * f[i + 2], d = 3 * f[i + 3], x1 = P[c] - P[a], y1 = P[c + 1] - P[a + 1], z1 = P[c + 2] - P[a + 2], x2 = P[d] - P[b], y2 = P[d + 1] - P[b + 1], z2 = P[d + 2] - P[b + 2], x = y1 * z2 - z1 * y2, y = z1 * x2 - x1 * z2, z = x1 * y2 - y1 * x2;
		for (const j of [a, b, c, d]) { N[j] += x; N[j + 1] += y; N[j + 2] += z; }
	}
	for (let i = 0; i < N.length; i += 3) { const s = 1 / (Math.hypot(N[i], N[i + 1], N[i + 2]) || 1); N[i] *= s; N[i + 1] *= s; N[i + 2] *= s; }
	return N;
};

// ---------------------------------------------------------------- the person
C.blank = () => ({ name: 'Nobody', why: '', body: { gender: 1, years: 35, muscle: .5, weight: .5, height: 0, race: { asian: 1, african: 0, caucasian: 0 } }, life: {}, shape: {}, skin: { photo: 'auto', tone: .35, warmth: .5, red: .3, spots: .2, pores: .5, oil: .4, stubble: 0, brow: .8, browColour: '#17110d', hairColour: '#17110d' }, eyes: { colour: '#3b2415', red: .15 }, anatomy: { bone: 1, muscle: 1, tendon: 1, fat: 1, plane: 1, age: 1, vein: 1, uneven: .5, forms: {} }, marks: [], sculpt: null, seed: 7 });
C.fill = r => { const b = C.blank(); for (const k of ['body', 'skin', 'eyes', 'anatomy']) if (r[k] !== null) r[k] = Object.assign(b[k], r[k] || {}); r.body.race = Object.assign({ asian: 0, african: 0, caucasian: 0 }, r.body.race); return Object.assign(b, r); };
/** What a life does to a face. Each value 0 to 1. The lists say which lines and shapes it becomes. */
C.LIFE = { worry: 'Worry', anger: 'Anger', laughter: 'Laughter', grief: 'Grief', contempt: 'Contempt', tired: 'Sleeplessness', hunger: 'Hunger', weather: 'Sun, wind, cold' };
C.lived = r => {
	const l = k => +(r.life && r.life[k]) || 0, old = smooth(28, 78, r.body.years), c = clamp;
	return {
		lines: { forehead: c(old * .55 + l('worry') * .75), frown: c(old * .35 + l('anger') * .85 + l('worry') * .25), crow: c(old * .5 + l('laughter') * .8 + l('weather') * .35), fold: c(old * .6 + l('grief') * .35 + l('laughter') * .25), under: c(old * .5 + l('tired') * .8), mouth: c(old * .3 + l('grief') * .8), lips: c((old - .35) * .9 + l('weather') * .15), cheek: c(old * .45 + l('weather') * .5 - .1), neck: c(old * .85 + l('weather') * .15), sneer: c(l('contempt')) },
		shape: { 'eyes/eye-bag': l('tired') * .7 + old * .35, 'cheek/cheek-volume': -l('hunger') * .8 - old * .2, 'cheek/cheek-bones': l('hunger') * .3, 'head/head-fat': -l('hunger') * .5, 'mouth/mouth-angles': -l('grief') * .5 + l('laughter') * .2, 'eyebrows/eyebrows-angle': 0, 'eyes/eye-eyefold-angle': -l('grief') * .3, 'neck/neck-scale-horiz': -l('hunger') * .3 },
		face: { mouthDimpleLeft: l('contempt') * .35, mouthSmileLeft: l('contempt') * .12, browInnerUp: l('grief') * .18 + l('worry') * .12, browDownLeft: l('anger') * .25, browDownRight: l('anger') * .25, eyeSquintLeft: l('weather') * .2, eyeSquintRight: l('weather') * .2, eyeBlinkLeft: l('tired') * .14, eyeBlinkRight: l('tired') * .14 },
		skin: { dark: c(l('tired') * .8 + l('hunger') * .3), red: l('weather') * .35, tan: l('weather') * .3, spots: old * .6 + l('weather') * .4 }
	};
};
C.EXPRESSION = { calm: {}, smile: { mouthSmileLeft: .85, mouthSmileRight: .85, cheekSquintLeft: .7, cheekSquintRight: .7, eyeSquintLeft: .3, eyeSquintRight: .3 }, angry: { browDownLeft: 1, browDownRight: 1, eyeSquintLeft: .5, eyeSquintRight: .5, noseSneerLeft: .45, noseSneerRight: .45, mouthPressLeft: .5, mouthPressRight: .5 }, afraid: { browInnerUp: .9, browOuterUpLeft: .5, browOuterUpRight: .5, eyeWideLeft: .8, eyeWideRight: .8, mouthStretchLeft: .4, mouthStretchRight: .4, jawOpen: .12 }, grieving: { browInnerUp: 1, mouthFrownLeft: .75, mouthFrownRight: .75, eyeSquintLeft: .4, eyeSquintRight: .4, mouthShrugLower: .35 }, shouting: { jawOpen: .7, browDownLeft: .8, browDownRight: .8, noseSneerLeft: .7, noseSneerRight: .7, mouthUpperUpLeft: .4, mouthUpperUpRight: .4, mouthLowerDownLeft: .5, mouthLowerDownRight: .5 }, eyes_closed: { eyeBlinkLeft: 1, eyeBlinkRight: 1 } };
/** How deep the moving wrinkles get: brow raised, frown, smile */
C.moving = e => [Math.max(e.browInnerUp || 0, ((e.browOuterUpLeft || 0) + (e.browOuterUpRight || 0)) / 2), Math.max(((e.browDownLeft || 0) + (e.browDownRight || 0)) / 2, ((e.noseSneerLeft || 0) + (e.noseSneerRight || 0)) / 2), Math.max(((e.mouthSmileLeft || 0) + (e.mouthSmileRight || 0)) / 2, ((e.cheekSquintLeft || 0) + (e.cheekSquintRight || 0)) / 2)];
C.shape = (r, expression = {}) => {
	const V = Float32Array.from(C.v0), b = r.body, add = (k, x) => { const t = C.target[k]; if (!t || !x) return; let i = 0; const s = t.s * x; for (let q = 0; q < t.gap.length; q++) { i += t.gap[q]; V[3 * i] += t.d[3 * q] * s; V[3 * i + 1] += t.d[3 * q + 1] * s; V[3 * i + 2] += t.d[3 * q + 2] * s; } };
	const two = (x, at, names) => { for (let i = 1; i < at.length; i++) if (x <= at[i] || i === at.length - 1) { const t = clamp((x - at[i - 1]) / (at[i] - at[i - 1])); return [[names[i - 1], 1 - t], [names[i], t]].filter(q => q[1] > .001); } };
	const sum = b.race.asian + b.race.african + b.race.caucasian || 1, step = ['min', 'average', 'max'];
	for (const [g, x] of two(b.gender, [0, 1], ['female', 'male'])) for (const [a, y] of two(b.years, [12, 25, 90], ['child', 'young', 'old'])) {
		for (const q in b.race) add(`race/${q}-${g}-${a}`, x * y * b.race[q] / sum);
		for (const [m, z] of two(b.muscle, [0, .5, 1], step)) for (const [w, u] of two(b.weight, [0, .5, 1], step)) add(`build/${g}-${a}-${m}-${w}`, x * y * z * u);
		if (b.height) add(`height/${g}-${a}-${b.height < 0 ? 'min' : 'max'}`, x * y * Math.abs(b.height));
	}
	const lived = C.lived(r), all = {}; for (const s of [lived.shape, r.shape]) for (const k in s) all[k] = (all[k] || 0) + s[k];
	for (const k in all) { const [n, side] = k.split('@'), c = C.control[n], x = all[k]; if (!c) continue; if (c.neg.length) { for (const [t, s] of x < 0 ? c.neg : c.pos) if (!side || !s || s === side) add(t, Math.abs(x)); } else for (const [t, s] of c.pos) if (!side || !s || s === side) add(t, x); }
	// nobody is even: each seed makes its own small differences between left and right
	if (r.anatomy && r.anatomy.uneven) { const R = C.random((r.seed || 1) * 77); for (const k in C.control) if (k.startsWith('asym/asym-')) for (const [t] of C.control[k].pos) add(t, (R() ** 2) * r.anatomy.uneven * .34); add('face/browOuterUpLeft', (R() - .3) * .12 * r.anatomy.uneven); add('face/browDownRight', R() * .12 * r.anatomy.uneven); }
	for (const s of [lived.face, expression]) for (const k in s) add('face/' + k, s[k]);
	return V;
};
C.surface = (r, V, level = 2) => { let P = V.subarray(0, 13380 * 3); if (level > 0) P = round(C.L1, P); if (level > 1) P = round(C.L2, P); else P = Float32Array.from(P); if (G.Anatomy) Anatomy.apply(r, P, level); const d = r.sculpt; if (d) for (let i = 0; i < d.i.length && d.i[i] < P.length / 3; i++) for (let k = 0; k < 3; k++) P[3 * d.i[i] + k] += d.d[3 * i + k]; return P; };
C.middle = (V, list) => { const o = [0, 0, 0]; for (const i of list) for (let k = 0; k < 3; k++) o[k] += V[3 * i + k] / list.length; return o; };
C.eye = (V, s) => { const c = C.middle(V, C.meta.eyes[s]); let r = 0; for (const i of C.meta.eyes[s]) r += Math.hypot(V[3 * i] - c[0], V[3 * i + 1] - c[1], V[3 * i + 2] - c[2]) / C.meta.eyes[s].length; return { c, r }; };

// ---------------------------------------------------------------- the skin as a map: each dot of the texture knows its place on a standard face
const N = C.size = 2048;
function atlas() {
	const r = C.fill({ body: { gender: .5, years: 30, race: { asian: 1, african: 1, caucasian: 1 } }, anatomy: null }); r.life = {}; const V = C.shape(r), P = C.surface(r, V, 1), l = C.level[1], el = C.eye(V, 'l').c, mo = C.middle(V, C.meta.mouth);
	C.ex = el[0]; C.ey = el[1]; C.up = el[1] - mo[1];
	// MakeHuman's own mouth point lies at the nose. The lips meet where an opening jaw parts them.
	{ const t = C.target['face/jawOpen'], move = new Float32Array(V.length); let i = 0, most = 0, y = -9; for (let q = 0; q < t.gap.length; q++) { i += t.gap[q]; move[i] = t.d[3 * q + 1] * t.s; if (Math.abs(V[3 * i]) < .06) most = Math.min(most, move[i]); } for (let k = 0; k < 13380; k++) if (Math.abs(V[3 * k]) < .06 && V[3 * k + 2] > el[2] + .1 && move[k] < most * .45) y = Math.max(y, V[3 * k + 1]); C.em = el[1] - y; } C.std = { P, l, r }; C.stdV = V; // The face's own piece of the texture: teeth, gums and body lie elsewhere
	const up = Int32Array.from({ length: l.uv.length / 2 }, (_, i) => i), top = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }; for (let i = 0; i < l.u.length; i += 4) for (let k = 1; k < 4; k++) up[top(l.u[i + k])] = top(l.u[i]);
	let nose = 0; for (let i = 0; i < l.f.length; i++) if (P[3 * l.f[i] + 1] > mo[1] - .3 && P[3 * l.f[i] + 2] > P[3 * l.f[nose] + 2]) nose = i; const own = top(l.u[nose]); let b = [9, 9, -9, -9];
	for (let i = 0; i < l.f.length; i++) { const p = l.f[i]; if (top(l.u[i]) === own && P[3 * p + 2] > .25 && P[3 * p + 1] > C.ey - C.em * 2.3) { const u = l.uv[2 * l.u[i]], v = 1 - l.uv[2 * l.u[i] + 1]; b = [Math.min(b[0], u), Math.min(b[1], v), Math.max(b[2], u), Math.max(b[3], v)]; } }
	C.faceRect = b; C.map = { face: positions(b, N), body: null }; lids(V); zones(); if (G.Anatomy) Anatomy.build();
}
C.positions = positions; function positions(rect, n) {
	const { P, l } = C.std, o = new Float32Array(n * n * 3).fill(NaN), sx = n / (rect[2] - rect[0]), sy = n / (rect[3] - rect[1]), T = l.tri, X = i => (l.st[2 * i] - rect[0]) * sx, Y = i => (l.st[2 * i + 1] - rect[1]) * sy;
	for (let t = 0; t < T.length; t += 3) {
		const a = T[t], b = T[t + 1], c = T[t + 2], ax = X(a), ay = Y(a), bx = X(b), by = Y(b), cx = X(c), cy = Y(c), D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (Math.abs(D) < 1e-9) continue;
		const x0 = Math.max(0, Math.floor(Math.min(ax, bx, cx)) - 1), x1 = Math.min(n - 1, Math.ceil(Math.max(ax, bx, cx)) + 1), y0 = Math.max(0, Math.floor(Math.min(ay, by, cy)) - 1), y1 = Math.min(n - 1, Math.ceil(Math.max(ay, by, cy)) + 1);
		for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const v = ((x + .5 - ax) * (cy - ay) - (cx - ax) * (y + .5 - ay)) / D, w = ((bx - ax) * (y + .5 - ay) - (x + .5 - ax) * (by - ay)) / D, u = 1 - v - w; if (u < -.03 || v < -.03 || w < -.03) continue; const j = 3 * (y * n + x); for (let k = 0; k < 3; k++) o[j + k] = P[3 * l.p[a] + k] * u + P[3 * l.p[b] + k] * v + P[3 * l.p[c] + k] * w; }
	}
	// dots just outside the skin borrow from the nearest one inside, or light finds a step at every seam
	const to = [], from = [], src = new Int32Array(n * n).fill(-1); for (let k = 0; k < n * n; k++) if (o[3 * k] === o[3 * k]) src[k] = k;
	for (let r = 0; r < 6; r++) { const add = []; for (let y = 1, k; y < n - 1; y++) for (let x = 1; x < n - 1; x++) { k = y * n + x; if (src[k] >= 0) continue; const q = [k - 1, k + 1, k - n, k + n].find(q => src[q] >= 0); if (q !== undefined) add.push(k, src[q]); } for (let i = 0; i < add.length; i += 2) { src[add[i]] = add[i + 1]; to.push(add[i]); from.push(add[i + 1]); } }
	return { rect, n, o, to, from };
}
/** Face place: a = 1 is the middle of the left eye, -1 the right. b = 0 is the line of the eyes, -1 the mouth, +1 as far above. Seen from the front. */
C.onFace = (a, b) => {
	const x = a * C.ex, y = C.ey + b * (b > 0 ? C.up : C.em), { P, l } = C.std, S = C.std, cell = v => clamp(Math.floor((v + 1.6) * 20), 0, 63); let z = -9, uv = null;
	if (!S.grid) { S.grid = Array.from({ length: 4096 }, () => []); for (let t = 0; t < l.tri.length; t += 3) { const q = [0, 1, 2].map(k => 3 * l.p[l.tri[t + k]]); if (q.some(i => P[i + 2] < 0)) continue; const X = q.map(i => cell(P[i])), Y = q.map(i => cell(P[i + 1] - C.ey)); for (let v = Math.min(...Y); v <= Math.max(...Y); v++) for (let u = Math.min(...X); u <= Math.max(...X); u++) S.grid[v * 64 + u].push(t); } }
	for (const t of S.grid[cell(y - C.ey) * 64 + cell(x)]) {
		const i = l.tri[t], j = l.tri[t + 1], k = l.tri[t + 2], A = 3 * l.p[i], B = 3 * l.p[j], D = 3 * l.p[k];
		const d = (P[B] - P[A]) * (P[D + 1] - P[A + 1]) - (P[D] - P[A]) * (P[B + 1] - P[A + 1]); if (d <= 1e-9) continue;
		const v = ((x - P[A]) * (P[D + 1] - P[A + 1]) - (P[D] - P[A]) * (y - P[A + 1])) / d, w = ((P[B] - P[A]) * (y - P[A + 1]) - (x - P[A]) * (P[B + 1] - P[A + 1])) / d, u = 1 - v - w; if (u < 0 || v < 0 || w < 0) continue;
		const q = P[A + 2] * u + P[B + 2] * v + P[D + 2] * w; if (q > z) { z = q; uv = [l.st[2 * i] * u + l.st[2 * j] * v + l.st[2 * k] * w, l.st[2 * i + 1] * u + l.st[2 * j + 1] * v + l.st[2 * k + 1] * w]; }
	}
	return uv;
};
/** Names Claude and people can both use for places. */
C.PLACE = { forehead: [0, .8], brow: [1, .32], temple: [1.9, .35], nose: [0, -.45], cheekbone: [1.45, -.45], cheek: [1.35, -.8], jaw: [1.35, -1.35], chin: [0, -1.55], lip: [.35, -.85], eye: [1, 0], neck: [.4, -2.3] };
C.place = p => { if (Array.isArray(p)) return C.onFace(p[0], p[1]); if (p && p.uv) return p.uv; const m = /^(left|right)?[ _]?(\w+)$/.exec(p) || [], q = C.PLACE[m[2]]; return q ? C.onFace(m[1] === 'right' ? -q[0] : q[0], q[1]) : null; };

// ---------------------------------------------------------------- drawing on the skin
/** height: 4 layers in mm (always, brow raised, frown, smile). ink: colour that lies on the skin, last value how much. shine: change of roughness. */
C.sheet = m => ({ m, c: m.grid ? 1 : 4, h: new Float32Array(m.n * m.n * (m.grid ? 1 : 4)), ink: new Float32Array(m.n * m.n * 4), shine: new Float32Array(m.n * m.n) });
function curve(p, steps) { const o = [], q = i => p[clamp(i, 0, p.length - 1)]; if (p.length < 2) return p.slice(); for (let i = 0; i < p.length - 1; i++) for (let s = 0; s < steps; s++) { const t = s / steps, a = q(i - 1), b = q(i), c = q(i + 1), d = q(i + 2); o.push(b.map((_, k) => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t))); } o.push(p[p.length - 1]); return o; }
/** Calls dot(index, distance in mm, 0 to 1 along the line, side in mm) for all dots within reach mm of a line on the skin. */
C.along = along; function along(sheet, uvs, reach, dot, steps = 8) {
	if (sheet.m.grid) return around(sheet, uvs, reach, dot, steps);
	const { rect, n, o } = sheet.m, X = p => (p[0] - rect[0]) / (rect[2] - rect[0]) * n, Y = p => (p[1] - rect[1]) / (rect[3] - rect[1]) * n, at = (x, y) => { x = clamp(Math.floor(x), 0, n - 1); y = clamp(Math.floor(y), 0, n - 1); const j = 3 * (y * n + x); return [o[j], o[j + 1], o[j + 2]]; };
	const pts = curve(uvs.filter(Boolean), steps).map(p => [X(p), Y(p)]).filter(p => p[0] >= 0 && p[1] >= 0 && p[0] < n && p[1] < n), q = pts.map(p => at(...p)); if (!pts.length) return;
	const near = 2; let dens = 0, c = 0; for (const p of pts) { const a = at(p[0] - near, p[1]), b = at(p[0] + near, p[1]), d = at(p[0], p[1] - near), e = at(p[0], p[1] + near), s = Math.min(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), Math.hypot(d[0] - e[0], d[1] - e[1], d[2] - e[2])); if (s > 1e-6) { dens = Math.max(dens, 2 * near / s / 100); c++; } } if (!c) return;
	const R = Math.min(reach * dens * 1.25 + 2, n / 3), best = new Map(), L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + (Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1], q[i][2] - q[i - 1][2]) || 0)); const total = L[L.length - 1] || 1e-6;
	for (let i = 0; i < Math.max(1, q.length - 1); i++) {
		const A = q[i], B = q[Math.min(i + 1, q.length - 1)], a = pts[i], b = pts[Math.min(i + 1, pts.length - 1)], dx = B[0] - A[0], dy = B[1] - A[1], dz = B[2] - A[2], ll = dx * dx + dy * dy + dz * dz || 1e-12; if (A[0] !== A[0] || B[0] !== B[0]) continue;
		const x0 = Math.max(0, Math.floor(Math.min(a[0], b[0]) - R)), x1 = Math.min(n - 1, Math.ceil(Math.max(a[0], b[0]) + R)), y0 = Math.max(0, Math.floor(Math.min(a[1], b[1]) - R)), y1 = Math.min(n - 1, Math.ceil(Math.max(a[1], b[1]) + R)), ux = b[0] - a[0], uy = b[1] - a[1];
		for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const k = y * n + x, j = 3 * k, px = o[j] - A[0], py = o[j + 1] - A[1], pz = o[j + 2] - A[2]; if (px !== px) continue; const t = clamp((px * dx + py * dy + pz * dz) / ll), d = Math.hypot(px - t * dx, py - t * dy, pz - t * dz) * 100; if (d > reach) continue; const w = best.get(k); if (!w || d < w[0]) best.set(k, [d, (L[i] + t * (L[Math.min(i + 1, L.length - 1)] - L[i])) / total, ux * (y - a[1]) - uy * (x - a[0]) < 0 ? -d : d]); }
	}
	for (const [k, w] of best) dot(k, w[0], w[1], w[2], total * 100);
}
const ink = C.ink = (s, k, c, a) => { a = clamp(a); const j = 4 * k, i = s.ink, z = i[j + 3]; for (let q = 0; q < 3; q++) i[j + q] = i[j + q] * (1 - a) + c[q] * a; i[j + 3] = z + a * (1 - z); }, rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
C.rgb = rgb;
/** The same on the whole body, searched in space instead of on the picture, so that a line may cross the seams of the texture. */
function around(sheet, path, reach, dot, steps) {
	const { n, o, grid: g } = sheet.m, ok = path.filter(Boolean).map(p => p.length > 2 ? p : bodyPoint(sheet.m, p)).filter(Boolean); if (!ok.length) return; const q = curve(ok, steps), R = reach / 100, best = new Map(), L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1], q[i][2] - q[i - 1][2])); const total = L[L.length - 1] || 1e-6;
	for (let i = 0; i < Math.max(1, q.length - 1); i++) { const A = q[i], B = q[Math.min(i + 1, q.length - 1)], D = B.map((x, k) => x - A[k]), ll = D[0] ** 2 + D[1] ** 2 + D[2] ** 2 || 1e-12, lo = A.map((x, k) => g.at(Math.min(x, B[k]) - R, k)), hi = A.map((x, k) => g.at(Math.max(x, B[k]) + R, k)), a = g.near(A), b = g.near(B), ux = b % n - a % n, uy = (b / n | 0) - (a / n | 0);
		for (let z = lo[2]; z <= hi[2]; z++) for (let y = lo[1]; y <= hi[1]; y++) for (let x = lo[0]; x <= hi[0]; x++) for (let k = g.head[g.id(x, y, z)]; k >= 0; k = g.next[k]) { const j = 3 * k, px = o[j] - A[0], py = o[j + 1] - A[1], pz = o[j + 2] - A[2], t = clamp((px * D[0] + py * D[1] + pz * D[2]) / ll), d = Math.hypot(px - t * D[0], py - t * D[1], pz - t * D[2]) * 100; if (d > reach) continue; const w = best.get(k); if (!w || d < w[0]) best.set(k, [d, (L[i] + t * ((L[i + 1] || L[i]) - L[i])) / total, ux * ((k / n | 0) - (a / n | 0)) - uy * (k % n - a % n) < 0 ? -d : d]); } }
	for (const [k, w] of best) dot(k, w[0], w[1], w[2], total * 100);
}
const bodyPoint = (m, [u, v]) => { const j = 3 * (clamp(v * m.n | 0, 0, m.n - 1) * m.n + clamp(u * m.n | 0, 0, m.n - 1)); return m.o[j] === m.o[j] ? [m.o[j], m.o[j + 1], m.o[j + 2]] : null; };
/** Map of the whole body, made when first needed. */
C.bodyMap = () => {
	if (C.map.body) return C.map.body; const m = positions([0, 0, 1, 1], 2048), o = m.o, S = .14, lo = [-6, -8.6, -1.6], z = [86, 124, 40], g = m.grid = { head: new Int32Array(z[0] * z[1] * z[2]).fill(-1), next: new Int32Array(m.n * m.n).fill(-1), at: (x, k) => clamp(Math.floor((x - lo[k]) / S), 0, z[k] - 1), id: (x, y, w) => (w * z[1] + y) * z[0] + x };
	for (let k = 0; k < m.n * m.n; k++) { const j = 3 * k; if (o[j] !== o[j]) continue; const c = g.id(g.at(o[j], 0), g.at(o[j + 1], 1), g.at(o[j + 2], 2)); g.next[k] = g.head[c]; g.head[c] = k; }
	g.near = p => { let b = 1e9, r = 0; const c = p.map((x, k) => g.at(x, k)); for (let e = 0; e < 3 && b > 1e8; e++) for (let w = Math.max(0, c[2] - e); w <= Math.min(z[2] - 1, c[2] + e); w++) for (let y = Math.max(0, c[1] - e); y <= Math.min(z[1] - 1, c[1] + e); y++) for (let x = Math.max(0, c[0] - e); x <= Math.min(z[0] - 1, c[0] + e); x++) for (let k = g.head[g.id(x, y, w)]; k >= 0; k = g.next[k]) { const j = 3 * k, d = (o[j] - p[0]) ** 2 + (o[j + 1] - p[1]) ** 2 + (o[j + 2] - p[2]) ** 2; if (d < b) { b = d; r = k; } } return r; };
	return C.map.body = m;
};
/** Where the lids really end, measured on the body: for lashes, the wet rim, the thickness of the lid. */
function lids(V) { const e = C.eye(V, "l"), m = C.map.face, z = (a, b) => { const q = C.onFace(a, b); if (!q) return -9; const x = clamp((q[0] - m.rect[0]) / (m.rect[2] - m.rect[0]) * m.n | 0, 0, m.n - 1), y = clamp((q[1] - m.rect[1]) / (m.rect[3] - m.rect[1]) * m.n | 0, 0, m.n - 1); return m.o[3 * (y * m.n + x) + 2]; }; C.lid = { up: [], low: [] }; for (let a = .5; a <= 1.56; a += .066) for (const [k, s] of [["up", 1], ["low", -1]]) for (let i = 0; i < 60; i++) { const b = s * i * .006, dx = (a - 1) * C.ex, dy = b * (b > 0 ? C.up : C.em), q = e.r * e.r - dx * dx - dy * dy, zz = z(a, b); if (zz > e.c[2] + (q > 0 ? Math.sqrt(q) : 0) - .012) { if (i > 1) C.lid[k].push([a, b]); break; } } }
/** Skin differs by place: open pores on nose and inner cheeks, fine ones on the forehead, crossed lines under the eyes, oil in the middle. */
function zones() { const { n, o } = C.map.face, z = C.zone = new Uint8Array(n * n * 4), E = (x, w) => Math.exp(-((x / w) ** 2)); for (let k = 0; k < n * n; k++) { const X = o[3 * k]; if (X !== X) { z[4 * k + 1] = 190; continue; } const a = Math.abs(X / C.ex), y = o[3 * k + 1] - C.ey, b = y / (y > 0 ? C.up : C.em), f = smooth(.3, .8, o[3 * k + 2]), nose = E(a, .5) * E(b + .5, .28), cheek = E(a - .95, .42) * E(b + .58, .26), eye = E(a - 1, .75) * E(b + .05, .24), lip = E(a, .85) * E(b + 1.0, .15), brow = E(a, 1.1) * E(b - .85, .5); z[4 * k] = 255 * clamp((nose * 1.1 + cheek * .9 + .22 * brow + .25 * E(a, .5) * E(b + 1.5, .2) + .08) * (1 - eye) * (1 - lip)) * f; z[4 * k + 1] = 255 * clamp(.8 * (1 - .9 * eye) * (1 - lip)); z[4 * k + 2] = 255 * clamp(Math.max(E(a, .42) * smooth(-.75, -.45, b), brow * .85, lip, cheek * .55)) * f; z[4 * k + 3] = 255 * clamp(eye * 1.2) * f; } }
/** A wrinkle isn't a scratch: a narrow crease in a wide soft valley, skin pushed up beside it, more on one side than on the other. It wanders, it swells and thins, and in places it is gone.
 * gaps: how much of it is broken off. push: mm that the skin hangs over from the side of the place `from` (the fold beside the nose is a cheek that sank, not a line). */
C.wrinkle = (s, path, { depth = .3, width = .8, layer = 0, seed = 1, ends = .22, gaps = .35, wander = .55, push = 0, from = null, colour = 1 } = {}) => {
	path = path.filter(Boolean); if (path.length < 2) return; let turn = 1; if (from) { const i = path.length >> 1, a = path[i - 1], b = path[i]; turn = (b[0] - a[0]) * (from[1] - a[1]) - (b[1] - a[1]) * (from[0] - a[0]) < 0 ? -1 : 1; }
	along(s, path, Math.max(width * 4.5, push ? 9 : 0), (k, d, t, side, len) => {
		const x = t * len, w = width * (.72 + .56 * noise(x / 7 + seed, seed)), lean = noise(x / 11 + seed * 3, 11) - .5, q = (side + wander * width * (1.5 * (noise(x / 6 + seed * 5, 7) - .5) + .28 * (noise(x / 1.6 + seed, 17) - .5))) / w, Q = Math.abs(q);
		const there = 1 - gaps * (1 - smooth(.22, .46, noise(x / 8 + seed * 11, 23))), a = depth * smooth(0, ends, t) * smooth(1, 1 - ends, t) * (.62 + .7 * noise(x / 6 + seed * 7, 3)) * there;
		const crease = .52 * Math.exp(-1.2 * Q ** 1.5) + .50 * Math.exp(-Q * Q / 4), rim = (.40 + .5 * lean * Math.sign(q)) * Math.exp(-((Q - 2.1) ** 2) / 1.5);
		s.h[s.c * k + layer] += a * (rim - crease); if (push) { const e = side * turn, g = Math.exp(-(((e - 4.2) / 2.8) ** 2)) - .30 * Math.exp(-(((e + 1) / 1.7) ** 2)); s.h[s.c * k + layer] += push * g * smooth(0, .3, t) * smooth(1, .7, t); }
		if (layer === 0) ink(s, k, [.30, .13, .10], colour * .035 * a / Math.max(depth, .01) * clamp(depth * 2.2) * Math.exp(-Q * Q * 1.4));
	});
};
/** How folded skin really looks: one leading line, finer ones that split off at a flat angle, and short companions that run beside it for a while. W draws a path of face places. */
function furrow(W, R, path, o) {
	W(path, o); const n = path.length - 1, at = t => { const i = Math.min(n - 1, Math.floor(t * n)), f = t * n - i; return [0, 1].map(k => path[i][k] + (path[i + 1][k] - path[i][k]) * f); }, dir = t => { const a = at(Math.max(0, t - .1)), b = at(Math.min(1, t + .1)), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; }, many = o.many === undefined ? 2 : o.many;
	const L = path.slice(1).reduce((z, p, i) => z + Math.hypot(p[0] - path[i][0], p[1] - path[i][1]), 0);
	for (let i = 0; i < many; i++) {
		const t = .12 + .7 * R(), a = at(t), d = dir(t), up = R() < .5 ? -1 : 1, len = L * (.12 + .22 * R()), fork = R() < .55, off = fork ? 0 : (.022 + .03 * R()) * up, b = fork ? up * (.18 + .25 * R()) : (R() - .5) * .12;
		const A = [a[0] - d[1] * off, a[1] + d[0] * off], q = z => [A[0] + d[0] * len * z - d[1] * b * len * z * z, A[1] + d[1] * len * z + d[0] * b * len * z * z];
		W([q(0), q(.5), q(1)], Object.assign({}, o, { depth: o.depth * (.28 + .3 * R()), width: Math.max(.32, o.width * (.45 + .25 * R())), push: 0, ends: fork ? .3 : .42 }));
	}
}
C.SCAR = { cut: 'Clean cut, healed well', deep: 'Deep cut, healed alone', torn: 'Torn, wide', stitched: 'Stitched', fresh: 'Fresh', burn: 'Burn' };
C.scar = (s, path, { kind = 'cut', width = 1.6, depth = .4, age = .7, seed = 3 } = {}) => {
	const K = { cut: [1, .5, -.4], deep: [1.4, 1, -1], torn: [2.6, .8, .5], stitched: [1.3, .8, .45], fresh: [1.1, 1.2, -1], burn: [1, 1, .6] }[kind] || [1, .5, -.4], W = width * K[0] / 2, pale = [.80, .62, .55], pink = [.70, .36, .32], c = kind === 'fresh' ? [.42, .05, .04] : pale.map((x, i) => mix(pink[i], x, age));
	along(s, path, W * 3.6 + 1.5, (k, d, t, side, len) => {
		const j = side + W * .8 * (noise(t * len / 3 + seed, 1) - .5), e = smooth(0, .1, t) * smooth(1, .88, t), w = W * (.55 + .8 * noise(t * len / 4 + seed * 3, 5)) * (.35 + .65 * e) + .08, q = Math.abs(j) / w, core = Math.exp(-(q ** 4)), rim = Math.exp(-((q - 1.5) ** 2) * 3), lump = noise(t * len / 1.1, side / .9 + seed);
		s.h[s.c * k] += e * depth * (K[2] * core * (.7 + .6 * lump) + .45 * rim); ink(s, k, c, e * (.72 * core + .22 * rim) * (.75 + .4 * lump)); s.shine[k] -= .22 * core * e * (kind === 'fresh' ? 1.4 : 1);
		if (kind !== 'fresh') ink(s, k, [.62, .30, .26], .16 * e * (1 - age) * Math.exp(-q * q / 14)); else ink(s, k, [.55, .14, .12], .35 * e * Math.exp(-q * q / 9));
	});
	if (kind === 'stitched') { const p = curve(path, 8); for (let i = 5; i < p.length - 3; i += 5) { const a = p[i - 1], b = p[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, z = .0026 * width, x = -(b[1] - a[1]) / L * z, y = (b[0] - a[0]) / L * z; for (const q of [-1, 1]) along(s, [[p[i][0], p[i][1]], [p[i][0] + x * q, p[i][1] + y * q]], 1.4, (k, d) => { const g = Math.exp(-((d / .45) ** 2)); s.h[s.c * k] -= .16 * g; ink(s, k, c, .5 * g); }, 3); } }
};
C.PATCH = { bruise: 'Bruise', burn: 'Burned skin', mole: 'Mole', dirt: 'Dirt', blood: 'Blood', red: 'Redness', pock: 'Pock marks' };
C.patch = (s, uv, { kind = 'dirt', radius = 12, strength = .7, age = .5, seed = 5 } = {}) => along(s, [uv], radius * 1.3, (k, d) => {
	const o = s.m.o, x = o[3 * k] * 100, y = o[3 * k + 1] * 100, n1 = noise(x / 6 + seed, y / 6), n2 = noise(x / 1.6, y / 1.6 + seed), q = d / radius + (n1 - .5) * .7, a = strength * smooth(1, .45, q);
	if (kind === 'mole') { const g = Math.exp(-((d / (radius * .7)) ** 4)); s.h[s.c * k] += .5 * g; ink(s, k, [.17, .08, .05], .85 * g * strength); }
	else if (kind === 'burn') { const f = noise(x / 2.4 + seed, y / 5) + .5 * noise(x / .8, y / 1.5); s.h[s.c * k] += a * (f - .75) * .9; ink(s, k, [mix(.60, .82, age), mix(.26, .62, age), mix(.23, .55, age)], a * (.45 + .5 * n2)); s.shine[k] -= .25 * a * n1; }
	else if (kind === 'bruise') ink(s, k, [mix(.25, .50, age), mix(.09, .42, age), mix(.24, .16, age)], a * .6 * (.5 + n1)); else if (kind === 'blood') { ink(s, k, [.24, .015, .01], a * smooth(.35, .6, n1 + .25 * n2)); s.shine[k] -= .3 * a * smooth(.35, .6, n1); }
	else if (kind === 'red') ink(s, k, [.68, .24, .19], a * .4 * (.5 + n1)); else if (kind === 'pock') { const g = smooth(.62, .8, n2) * a; s.h[s.c * k] -= .55 * g; } else { ink(s, k, [.13, .09, .06], a * .75 * smooth(.25, .7, n1 * .6 + n2 * .5)); s.shine[k] += .2 * a; }
}, 1);
const both = p => [p, p.map(([a, b]) => [-a, b])];
/** Everything the recipe says about skin, drawn on a sheet. */
/** On which map does a mark lie? Names of body parts: { on: 'forearm', side: 'left', path: [[t, angle], ...] } */
C.onBody = q => { if (q.on && q.on !== 'face') return true; const p = (q.path || [q.at])[0]; if (!p || !p.uv) return false; const [u, v] = p.uv, m = C.map.face, R = m.rect, x = (u - R[0]) / (R[2] - R[0]) * m.n | 0, y = (v - R[1]) / (R[3] - R[1]) * m.n | 0; return !(x >= 0 && y >= 0 && x < m.n && y < m.n && m.o[3 * (y * m.n + x)] === m.o[3 * (y * m.n + x)]); };
function marks(r, s) {
	const body = !!s.m.grid; for (const q of r.marks || []) { if (C.onBody(q) !== body) continue; const path = (q.path || [q.at]).map(p => { if (!q.on || q.on === 'face') return C.place(p); const x = Anatomy.at(q.on, p); if (!x) return null; const k = s.m.grid.near([x.p[0] * (q.side === 'right' ? -1 : 1), x.p[1], x.p[2]]); return [(k % s.m.n + .5) / s.m.n, ((k / s.m.n | 0) + .5) / s.m.n]; }).filter(Boolean); if (!path.length) continue; const opt = Object.assign({ seed: r.seed + path[0][0] * 100 }, q);
		if (q.type === 'scar') C.scar(s, path, opt); else if (q.type === 'wrinkle') C.wrinkle(s, path, opt); else C.patch(s, path[0], opt); }
}
/** Veins, creases and marks of the body, on its own map. */
C.drawBody = r => { const m = C.bodyMap(), s = C.bodySheet = C.bodySheet || C.sheet(m); s.h.fill(0); s.ink.fill(0); s.shine.fill(0); if (r.anatomy && G.Anatomy) Anatomy.skin(r, s); marks(r, s); for (let i = 0; i < m.to.length; i++) { const a = m.to[i], b = m.from[i]; s.h[a] = s.h[b]; s.shine[a] = s.shine[b]; for (let q = 0; q < 4; q++) s.ink[4 * a + q] = s.ink[4 * b + q]; } return s; };
C.draw = (r, m = C.map.face) => {
	const s = C.sheet(m), R = C.random(r.seed || 1), L = C.lived(r), l = Object.assign({}, L.lines, r.lines), j = x => (R() - .5) * x, W = (p, o) => C.wrinkle(s, p.map(([a, b]) => C.onFace(a + j(.05), b + j(.02))), Object.assign({ seed: R() * 99 }, o)), face = m === C.map.face, sk = r.skin, o = m.o, n = m.n;
	if (face) {
		// All over: colour that isn't even, spots, tired eyes, stubble
		const b_ = r.body.gender, red = sk.red + L.skin.red, spots = clamp(sk.spots * .6 + L.skin.spots * .6), dark = L.skin.dark, st = sk.stubble || 0, hair = rgb(sk.hairColour);
		for (let y = 0, k = 0; y < n; y++) for (let x = 0; x < n; x++, k++) {
			const X = o[3 * k]; if (X !== X) continue; const a = Math.abs(X / C.ex), b = (o[3 * k + 1] - C.ey) / (o[3 * k + 1] > C.ey ? C.up : C.em), z = o[3 * k + 2], u = (X - Math.sign(X) * z * .9) * 100, v = o[3 * k + 1] * 100, g = noise(u / 7, v / 7), front = smooth(.2, .8, z); if (!front) continue;
			const warm = Math.exp(-((a - 1.35) ** 2) * 2.2 - ((b + .55) ** 2) * 9) + Math.exp(-(a ** 2) * 9 - ((b + .5) ** 2) * 16) + .5 * Math.exp(-(a ** 2) * 6 - ((b + 1.6) ** 2) * 14); ink(s, k, [.74, .27, .20], red * .34 * warm * (.5 + g) * front);
			const T = (1 - .7 * sk.tone) * front; ink(s, k, [.80, .62, .40], .10 * T * Math.exp(-(a ** 2) * .5 - ((b - .8) ** 2) * 4)); ink(s, k, [.36, .40, .42], T * ((.05 + .11 * b_) * Math.exp(-((a / 1.7) ** 4) - (((b + 1.35) / .42) ** 4)) + .06 * Math.exp(-((a - .95) ** 2) * 4 - ((b + .2) ** 2) * 50))); s.shine[k] -= .13 * C.zone[4 * (n === N ? k : (2 * y * N + 2 * x)) + 2] / 255 * (.4 + sk.oil); s.shine[k] += .05 * smooth(-.9, -1.3, b);
			if (dark) ink(s, k, [.26, .13, .17], dark * .5 * Math.exp(-((a - .92) ** 2) * 3.4 - ((b + .22 - .06 * (a - 1) ** 2) ** 2) * 60));
			if (st) { const lip = Math.exp(-((a / 1.0) ** 6) - (((b + .70) / .13) ** 4)), mouth = Math.exp(-((a / .95) ** 6) - (((b + 1.0) / .16) ** 4)), jaw = smooth(-.55 - .55 * smooth(1.7, .9, a), -1.0 - .3 * smooth(1.7, .9, a), b) * smooth(-1.95, -1.6, b), h = Math.max(lip, jaw * (1 - mouth)) * front; if (h > .02) { const f = noise(u / .42, v / .42); ink(s, k, hair, st * h * (.26 + .8 * smooth(.52, .75, f))); s.h[s.c * k] += st * h * .05 * smooth(.6, .85, f); } }
		}
		const line = (name, f) => { if (l[name] > .03) f(l[name]); }, D = (x, a, b) => .52 * mix(a, b, x) * smooth(0, .12, x);
		// Sun spots: single flecks with soft, uneven rims, most of them tiny, thickest on cheekbones and temples
		for (let i = 0, c = Math.round(230 * spots); i < c; i++) { const a = (R() - .5) * 4.2, b = R() < .7 ? -1.1 + 1.5 * R() : .3 + 1.2 * R(), t = Math.exp(-((Math.abs(a) - 1.45) ** 2) * 1.4); if (R() > .22 + t) continue; const at = C.onFace(a, b), e = .28 + (R() ** 5) * (1 + 2.6 * spots), g = (.16 + .42 * R()) * (.4 + .6 * spots), z = R() * 99; if (at) along(s, [at], e * 2.2, (k, d) => { const p = 3 * k, w = noise(o[p] * 100 / (e * .9) + z, o[p + 1] * 100 / (e * .9) + o[p + 2] * 60); ink(s, k, [.40, .22, .13], g * smooth(1.25, .45, d / e + (w - .5) * .9)); }, 1); }
		// Lines lie across the pull of the muscle below them, and never the same on both sides
		const half = [-1, 1].map(() => .72 + .56 * R()), S = q => half[q < 0 ? 0 : 1], F = (p, o) => furrow(W, R, p, o);
		line('forehead', x => { const c = 2 + Math.round(x * 3); for (let i = 0; i < c; i++) { const b = .50 + i * (.15 - .012 * i) + j(.045), str = 1 - .5 * Math.abs(i - 1.2) / c + j(.3); for (const layer of [0, 1]) {
			// The brow muscle has two bellies: two arches that dip and often part in the middle
			for (const q of [-1, 1]) { const e = 1.45 - .1 * i + .5 * R(), m = -.10 + .2 * R(), y = b + j(.03); F([[q * m, y - .035], [q * .42, y + .012 + j(.02)], [q * .95, y + .05 + j(.02)], [q * e, y - .02 + j(.03)]], { depth: D(x, .10, .95) * str * S(q) * (layer ? 1.2 : 1), width: mix(.9, 1.7, x), layer, ends: .36, gaps: .38, many: layer || x < .5 ? 0 : 1 }); }
			if (x > .3 && !layer) for (let k = 0; k < 2 + 3 * x; k++) { const u = (R() - .5) * 2.4, w = .16 + .3 * R(), y = b + .035 + .09 * R(); W([[u, y], [u + w * .5, y + .012 + j(.02)], [u + w, y + j(.02)]], { depth: .07 * x, width: .8, ends: .45, gaps: .2 }); } } } });
		line('frown', x => { const lead = R() < .5 ? -1 : 1; for (const q of [-1, 1]) for (const layer of [0, 2]) { const h = q === lead ? 1 : .68; F([[q * .33, .05 + j(.03)], [q * .23, .19], [q * (.25 + j(.04)), .30], [q * .33, .30 + .17 * x * h + .06]], { depth: D(x, .14, .95) * h * (layer ? 1.1 : 1), width: mix(1, 1.8, x), layer, gaps: .15, many: 0 }); } if (x > .45) W([[.03 * lead, .12], [-.02 * lead, .24], [.02 * lead, .36]], { depth: .14 * x, width: .9, gaps: .5 }); W([[-.3, -.05], [0, -.09], [.3, -.05]], { depth: .3 * x, width: 1.2, layer: 2 }); });
		line('crow', x => { for (const q of [-1, 1]) { const c = 3 + Math.round(3 * x + R()); for (let i = 0; i < c; i++) {
			// A fan round the outer corner: the upper ones rise to the temple, the lower ones bend down over the cheekbone
			const t = i / (c - 1) - .42 + j(.10), e = .20 + .22 * R(), y = -.02 + t * .30, x0 = 1.64 + .06 * R(), g = t < 0 ? .30 : .22; for (const layer of [0, 3]) F([[q * x0, y], [q * (x0 + e * .35), y + t * .17 + j(.02)], [q * (x0 + e * .7), y + t * (.30 + g * .3) + j(.02)], [q * (x0 + e), y + t * (.42 + g) + j(.03)]], { depth: D(x, .07, .52) * S(q) * (.7 + .6 * R()) * (layer ? 1.4 : 1), width: mix(.6, 1.05, x), layer, gaps: .25, many: layer || i % 2 ? 0 : 1 }); } } });
		line('fold', x => { for (const q of [-1, 1]) { const p = [[.52, -.50 + j(.03)], [.70, -.62], [.86, -.79 + j(.02)], [.96 + j(.04), -.96], [.99, -1.10 - .05 * R()]].map(([a, b]) => [q * a, b]), k = .8 + .4 * (S(q) - .72) / .56; for (const layer of [0, 3]) F(p, { depth: D(x, .14, .95) * k * (layer ? .9 : 1), width: mix(1.5, 2.6, x), layer, gaps: .08, wander: .25, push: D(x, .25, 1.7) * k * (layer ? .7 : 1), from: C.onFace(q * 1.25, -.72), many: 0 }); } });
		line('under', x => { for (const q of [-1, 1]) {
			// Thin skin: many short arches along the lid, crossed by finer ones, and one deeper groove towards the nose
			for (let i = 0; i < 4 + Math.round(6 * x); i++) { const a = .5 + .85 * R(), w = .22 + .32 * R(), d = .05 + .035 * i * (.7 + .5 * R()), y = u => -.115 - d - .10 * (1 - (((u - 1) / .62) ** 2)); W([[q * a, y(a)], [q * (a + w * .5), y(a + w * .5) + j(.012)], [q * (a + w), y(a + w)]], { depth: D(x, .05, .34) * S(q) * (.6 + .8 * R()), width: mix(.5, .85, x), ends: .4, gaps: .2 }); }
			for (let i = 0; i < 16 * x + 5; i++) { const a = .6 + .95 * R(), y = -.17 - .20 * R(), l = .05 + .05 * R(); W([[q * a, y], [q * (a + l * (.5 + .7 * (a - .8))), y - l * .8]], { depth: .02 + .03 * x, width: .38, ends: .45, gaps: 0, colour: .4 }); }
			F([[q * .50, -.10], [q * .66, -.24], [q * .86, -.34 + j(.02)], [q * 1.06, -.38]], { depth: D(x, .07, .5) * S(q), width: mix(1.4, 2.6, x), gaps: .1, wander: .25, push: D(x, .05, .7), from: C.onFace(q * .95, -.18), many: 0 }); } });
		line('mouth', x => { for (const q of [-1, 1]) F([[q * .88, -1.10], [q * .93, -1.20], [q * (.93 + j(.03)), -1.32], [q * .86, -1.42 - .08 * R()]], { depth: D(x, .10, .8) * S(q), width: mix(1.3, 2.2, x), gaps: .1, push: D(x, .08, .9), from: C.onFace(q * 1.2, -1.25), many: 0 }); });
		line('sneer', x => { W([[.70, -.72], [.90, -.90], [.93, -1.05]], { depth: .75 * x, width: 1.3 }); });
		line('lips', x => { for (let i = 0; i < 13; i++) { const a = (i - 6) * .105 + j(.07), up = .06 + .09 * R(); if (R() < .85) W([[a * 1.08, -.845 + up], [a * 1.02 + j(.012), -.845 + up * .45], [a, -.85]], { depth: .16 * x * (.5 + R()), width: .6, ends: .35 }); if (x > .4 && R() < .8) W([[a, -1.165], [a * 1.05, -1.19 - .10 * R()]], { depth: .10 * x * (.5 + R()), width: .6, ends: .35 }); } });
		line('cheek', x => { for (const q of [-1, 1]) for (let i = 0; i < 12 * x + 3; i++) { const a = 1.18 + R() * .72, b = -.42 - R() * .85, l = .10 + .26 * R(), c = .03 + .05 * R(); W([[q * a, b], [q * (a + c), b - l * .5], [q * (a + c * .6), b - l]], { depth: .11 * x * S(q) * (.5 + R()), width: .9, ends: .42 }); } });
		line('neck', x => { for (let i = 0; i < 3; i++) W([[-1.2, -2.2 - i * .3], [0, -2.34 - i * .3], [1.2, -2.2 - i * .3]], { depth: .4 * x, width: 2 }); });
		for (const q of [-1, 1]) along(s, C.lid.up.map(([a, b]) => C.onFace(q * a, b + .012)), 1.1, (k, d, t) => ink(s, k, [.09, .05, .04], .8 * Math.exp(-((d / .55) ** 2)) * smooth(0, .15, t)));
		// The lower lid has an edge as thick as a coin: a wet, rosy rim that catches light, lashes behind it
		for (const q of [-1, 1]) { const p = d => C.lid.low.map(([a, b]) => C.onFace(q * a, b - d)); along(s, p(.012), 1.6, (k, d, t) => { const e = smooth(0, .1, t) * smooth(1, .9, t), g = Math.exp(-((d / .75) ** 2)) * e; s.h[4 * k] += .28 * g; s.shine[k] -= .24 * g; ink(s, k, [.72, .34, .29], .34 * g); }); along(s, p(.040), 1, (k, d, t) => ink(s, k, [.12, .07, .05], .30 * Math.exp(-((d / .4) ** 2)) * smooth(0, .3, t))); }
		// Brows hair by hair
		if (sk.brow > 0) { const c = rgb(sk.browColour), hairs = Math.round(300 * sk.brow); for (const q of [-1, 1]) for (let i = 0; i < hairs; i++) { const t = R(), a = .38 + 1.32 * t, h = .115 * (1 - .75 * t ** 2) * (.6 + .4 * smooth(0, .15, t)), b = .285 + .10 * Math.sin(Math.min(t * 1.35, 1) * 1.9) - .10 * t ** 3 + (R() - .5) * h, d = .10 + R() * .06, up = mix(.085, -.02, t) * (R() + .3), p = [C.onFace(q * a, b), C.onFace(q * (a + d * .5), b + up * .6), C.onFace(q * (a + d), b + up * .7)], w = .11 + .07 * R(); along(s, p, .5, (k, dd, tt) => { const g = Math.exp(-((dd / (w * (1.15 - .75 * tt))) ** 2)); ink(s, k, c, .5 * g * Math.min(1, sk.brow)); s.h[s.c * k] += .03 * g; }, 3); } }
	}
	marks(r, s);
	if (m.to) for (let i = 0; i < m.to.length; i++) { const a = m.to[i], b = m.from[i]; for (let q = 0; q < 4; q++) { s.h[4 * a + q] = s.h[4 * b + q]; s.ink[4 * a + q] = s.ink[4 * b + q]; } s.shine[a] = s.shine[b]; }
	// nothing may end hard at the rim of the map
	for (let y = 0, k = 0; y < n; y++) for (let x = 0; x < n; x++, k++) { const e = Math.min(x, y, n - 1 - x, n - 1 - y) / n; if (e > .03) continue; const f = smooth(.004, .03, e); for (let q = 0; q < 4; q++) { s.h[4 * k + q] *= f; s.ink[4 * k + q] *= f; } s.shine[k] *= f; }
	return s;
};
C.pores = n => { const o = new Float32Array(n * n), c = n / 8 | 0, R = C.random(5), P = Array.from({ length: c * c }, () => [R(), R(), .35 + .65 * R()]); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / 8, v = y / 8, i = u | 0, j = v | 0; let h = 0; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const I = (i + a + c) % c, J = (j + b + c) % c, p = P[J * c + I], d = Math.hypot(i + a + p[0] - u, j + b + p[1] - v); h -= p[2] * Math.exp(-d * d * 11); } o[y * n + x] = h; } return o; };

// ---------------------------------------------------------------- sculpting
C.brush = (P, Nn, l, at, dir, o) => {
	const { kind, radius: r, strength: s } = o, hit = [], w = []; for (let i = 0, j = 0; j < P.length; i++, j += 3) { const x = P[j] - at[0], y = P[j + 1] - at[1], z = P[j + 2] - at[2], d = x * x + y * y + z * z; if (d < r * r) { const q = 1 - d / (r * r); hit.push(i); w.push(q * q * (o.mask ? o.mask(i) : 1)); } }
	let n = [0, 0, 0], c = [0, 0, 0], tw = 0; hit.forEach((i, k) => { tw += w[k]; for (let q = 0; q < 3; q++) { n[q] += Nn[3 * i + q] * w[k]; c[q] += P[3 * i + q] * w[k]; } }); if (!tw) return hit; const L = Math.hypot(...n) || 1; n = n.map(x => x / L); c = c.map(x => x / tw);
	if (kind === 'smooth') { if (!l.near) neighbours(l); const old = hit.map(i => { const a = [0, 0, 0], e = l.near, b = l.first[i], z = l.first[i + 1]; for (let k = b; k < z; k++) for (let q = 0; q < 3; q++) a[q] += P[3 * e[k] + q] / (z - b); return a; }); hit.forEach((i, k) => { for (let q = 0; q < 3; q++) P[3 * i + q] += (old[k][q] - P[3 * i + q]) * Math.min(1, w[k] * s * 1.4); }); return hit; }
	hit.forEach((i, k) => { const j = 3 * i, a = w[k]; for (let q = 0; q < 3; q++) P[j + q] += kind === 'grab' ? dir[q] * a : kind === 'inflate' ? Nn[j + q] * a * s * r * .06 : kind === 'dig' ? -n[q] * a * s * r * .06 : kind === 'crease' ? (-n[q] * .055 * r * s + (c[q] - P[j + q]) * .10 * s) * a * a : 0; if (kind === 'flatten') { const d = (P[j] - c[0]) * n[0] + (P[j + 1] - c[1]) * n[1] + (P[j + 2] - c[2]) * n[2]; for (let q = 0; q < 3; q++) P[j + q] -= n[q] * d * a * s * .35; } }); return hit;
};
function neighbours(l) { const c = new Uint32Array(l.n + 1), f = l.f; for (let i = 0; i < f.length; i++) c[f[i] + 1] += 2; for (let i = 0; i < l.n; i++) c[i + 1] += c[i]; const e = new Uint32Array(f.length * 2), at = Uint32Array.from(c); for (let i = 0; i < f.length; i += 4) for (let k = 0; k < 4; k++) { const a = f[i + k]; e[at[a]++] = f[i + (k + 1) % 4]; e[at[a]++] = f[i + (k + 3) % 4]; } l.first = c; l.near = e; }
C.packSculpt = D => { const i = [], d = []; for (let k = 0; k < D.length; k += 3) if (Math.abs(D[k]) + Math.abs(D[k + 1]) + Math.abs(D[k + 2]) > 2e-5) { i.push(k / 3); d.push(+D[k].toFixed(5), +D[k + 1].toFixed(5), +D[k + 2].toFixed(5)); } return i.length ? { i, d } : null; };

// ---------------------------------------------------------------- export: a GLB with skeleton, expressions and textures
C.glb = (r, images, level = 1) => {
	const l = C.level[level], V = C.shape(r), P = C.surface(r, V, level), n = l.p.length, floor = P.reduce((m, y, i) => i % 3 === 1 ? Math.min(m, y) : m, 9), parts = [], views = [], acc = [], J = { asset: { version: '2.0', generator: 'Make-AAA character creator' }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], materials: [], textures: [], images: [], samplers: [{}], skins: [], accessors: acc, bufferViews: views, buffers: [] }; let size = 0;
	const push = (a, target) => { const b = new Uint8Array(a.buffer, a.byteOffset, a.byteLength), pad = -b.length & 3; views.push(Object.assign({ buffer: 0, byteOffset: size, byteLength: b.length }, target ? { target } : {})); parts.push(b, new Uint8Array(pad)); size += b.length + pad; return views.length - 1; };
	const A = (a, type, ct, o = {}, target = 34962) => { const k = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }[type]; acc.push(Object.assign({ bufferView: push(a, target), componentType: ct, count: a.length / k, type }, o)); return acc.length - 1; };
	const spread = (Q, move) => { const a = new Float32Array(n * 3), lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const x = a[3 * i + k] = (Q[3 * l.p[i] + k] - (move && k === 1 ? floor : 0)) * .1; lo[k] = Math.min(lo[k], x); hi[k] = Math.max(hi[k], x); } return [a, { min: lo, max: hi }]; };
	const unit = Q => { const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) a[3 * i + k] = Q[3 * l.p[i] + k]; return a; };
	// weights travel through the same smoothing as the points
	let w = new Float32Array(13380 * C.meta.bones.length), nb = C.meta.bones.length; for (let i = 0; i < 13380; i++) for (let k = 0; k < 4; k++) w[i * nb + C.wi[4 * i + k]] += C.ww[4 * i + k] / 255; if (level > 0) w = linear(C.L1, w, nb); if (level > 1) w = linear(C.L2, w, nb);
	const ji = new Uint8Array(n * 4), jw = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const b = l.p[i] * nb, t = []; for (let k = 0; k < nb; k++) if (w[b + k] > .002) t.push([w[b + k], k]); t.sort((x, y) => y[0] - x[0]); t.length = Math.min(4, t.length); const s = t.reduce((x, y) => x + y[0], 0) || 1; t.forEach((q, k) => { ji[4 * i + k] = q[1]; jw[4 * i + k] = q[0] / s; }); if (!t.length) jw[4 * i] = 1; }
	const [pos, mm] = spread(P, true), prim = { attributes: { POSITION: A(pos, 'VEC3', 5126, mm), NORMAL: A(unit(C.normals(l, P)), 'VEC3', 5126), TEXCOORD_0: A(l.st, 'VEC2', 5126), JOINTS_0: A(ji, 'VEC4', 5121), WEIGHTS_0: A(jw, 'VEC4', 5126) }, indices: A(l.tri, 'SCALAR', 5125, {}, 34963), material: 0, targets: [] }, names = [];
	for (const k in C.target) if (k.startsWith('face/')) { const q = C.surface(r, C.shape(r, { [k.slice(5)]: 1 }), level); for (let i = 0; i < q.length; i++) q[i] -= P[i]; const [d, b] = spread(q); prim.targets.push({ POSITION: A(d, 'VEC3', 5126, b) }); names.push(k.slice(5)); }
	const tex = (b, mime) => { J.images.push({ bufferView: push(b), mimeType: mime }); J.textures.push({ source: J.images.length - 1, sampler: 0 }); return { index: J.textures.length - 1 }; };
	J.materials.push({ name: 'Skin', pbrMetallicRoughness: Object.assign({ metallicFactor: 0, roughnessFactor: 1 }, images.colour ? { baseColorTexture: tex(images.colour, 'image/jpeg') } : {}, images.rough ? { metallicRoughnessTexture: tex(images.rough, 'image/jpeg') } : {}) }); if (images.normal) J.materials[0].normalTexture = tex(images.normal, 'image/png');
	J.materials.push({ name: 'Eye', pbrMetallicRoughness: Object.assign({ metallicFactor: 0, roughnessFactor: .08 }, images.eye ? { baseColorTexture: tex(images.eye, 'image/png') } : {}) });
	const jp = C.meta.bones.map(b => C.middle(V, C.meta.joints[b.joint]).map((x, k) => (x - (k === 1 ? floor : 0)) * .1)), root = 2, inv = new Float32Array(nb * 16); C.meta.bones.forEach((b, i) => { inv.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -jp[i][0], -jp[i][1], -jp[i][2], 1], 16 * i); });
	J.nodes.push({ name: r.name, mesh: 0, skin: 0 }, { name: 'Eyes', mesh: 1, skin: 0 }); C.meta.bones.forEach((b, i) => J.nodes.push({ name: b.name, translation: jp[i].map((x, k) => x - (b.parent < 0 ? 0 : jp[b.parent][k])) })); C.meta.bones.forEach((b, i) => { if (b.parent >= 0) (J.nodes[root + b.parent].children = J.nodes[root + b.parent].children || []).push(root + i); else J.scenes[0].nodes.push(root + i); }); J.scenes[0].nodes.push(0, 1);
	J.skins.push({ joints: C.meta.bones.map((b, i) => root + i), inverseBindMatrices: A(inv, 'MAT4', 5126, {}, undefined) }); J.meshes.push({ name: 'Body', primitives: [prim], weights: names.map(() => 0), extras: { targetNames: names } });
	const E = C.ball(32), hb = C.meta.bones.findIndex(b => /head/i.test(b.name)), ep = [], en = [], et = [], ei = []; for (const s of ['l', 'r']) { const { c, r: R } = C.eye(V, s), b = ep.length / 3; for (let i = 0; i < E.p.length; i += 3) { for (let k = 0; k < 3; k++) { ep.push((E.p[i + k] * R + c[k] - (k === 1 ? floor : 0)) * .1); en.push(E.p[i + k]); } } et.push(...E.t); ei.push(...Array.from(E.i, x => x + b)); }
	const en4 = ep.length / 3, lo = [0, 1, 2].map(k => Math.min(...ep.filter((_, i) => i % 3 === k))), hi = [0, 1, 2].map(k => Math.max(...ep.filter((_, i) => i % 3 === k))); J.meshes.push({ name: 'Eyes', primitives: [{ attributes: { POSITION: A(new Float32Array(ep), 'VEC3', 5126, { min: lo.map(Math.fround), max: hi.map(Math.fround) }), NORMAL: A(new Float32Array(en), 'VEC3', 5126), TEXCOORD_0: A(new Float32Array(et), 'VEC2', 5126), JOINTS_0: A(new Uint8Array(en4 * 4).fill(0).map((_, i) => i % 4 ? 0 : hb), 'VEC4', 5121), WEIGHTS_0: A(new Float32Array(en4 * 4).map((_, i) => i % 4 ? 0 : 1), 'VEC4', 5126) }, indices: A(new Uint32Array(ei), 'SCALAR', 5125, {}, 34963), material: 1 }] });
	for (const v of views) if (!v.target) delete v.target; J.buffers.push({ byteLength: size });
	let js = new TextEncoder().encode(JSON.stringify(J)); const p = -js.length & 3, out = new Uint8Array(12 + 8 + js.length + p + 8 + size), dv = new DataView(out.buffer); dv.setUint32(0, 0x46546C67, true); dv.setUint32(4, 2, true); dv.setUint32(8, out.length, true); dv.setUint32(12, js.length + p, true); dv.setUint32(16, 0x4E4F534A, true); out.set(js, 20); out.fill(32, 20 + js.length, 20 + js.length + p); let q = 20 + js.length + p; dv.setUint32(q, size, true); dv.setUint32(q + 4, 0x004E4942, true); q += 8; for (const b of parts) { out.set(b, q); q += b.length; } return out;
};
/** A ball whose texture middle is the pupil, looking along +Z. */
C.ball = n => { const p = [], t = [], i = [], m = n * 2; for (let a = 0; a <= n; a++) for (let b = 0; b <= m; b++) { const h = a / n * Math.PI, u = b / m * 2 * Math.PI, s = Math.sin(h), x = s * Math.cos(u), y = s * Math.sin(u), z = Math.cos(h); p.push(x, y, z); const q = h / Math.PI * .5; t.push(.5 + q * Math.cos(u), .5 - q * Math.sin(u)); if (a < n && b < m) { const k = a * (m + 1) + b; i.push(k, k + m + 1, k + 1, k + 1, k + m + 1, k + m + 2); } } return { p, t, i }; };
})(globalThis);
