// The rules of the feel room, without a screen. Metres and seconds. Runs in the browser and in node (test.js).
// Every switch turns one lesson on. Off is not a parody: it is what a first version usually does.
(function (root) {
	const STEP = 1 / 60, TAU = Math.PI * 2, SWITCHES = ['weight', 'spacing', 'camera', 'fire', 'move', 'sound', 'prompts', 'retry'];
	const LIGHT = { wind: .20, act: .10, rest: .32, stop: .05, hurt: 1, push: .5 }, HEAVY = { wind: .46, act: .12, rest: .50, stop: .11, hurt: 2, push: 1.1 };
	const GOOD = { wind: .65, act: .12, rest: .75, ring: 3.3, most: 2, gap: .55 }, POOR = { wind: .26, act: .12, rest: .35, ring: 1.0, most: 99, gap: 0 };
	const FIRE = { x: 2.6, y: -3 }, REACH = 1.7, DOOR = 13, FAR = 80, len = (x, y) => Math.hypot(x, y), turn = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
	class Fight {
		constructor(on = {}, seed = 1) { this.on = Object.fromEntries(SWITCHES.map(s => [s, on[s] !== false])); this.s = seed >>> 0 || 1; this.t = 0; this.debt = 0; this.part = 1; this.steps = 0; this.log = []; this.fx = []; this.slow = 0; this.sinceStart = 9; this.wins = 0; this.deaths = 0; this.held = null; this.cam = { x: 0, y: DOOR, w: 6 }; this.born(DOOR); this.wave(); this.say('start'); }
		rnd() { this.s ^= this.s << 13; this.s >>>= 0; this.s ^= this.s >>> 17; this.s ^= this.s << 5; this.s >>>= 0; return this.s / 4294967296; }
		say(e, more = {}) { const x = { e, t: +this.t.toFixed(3), ...more }; this.log.push(x); this.fx.push(x); }
		born(y) { this.p = { id: 'player', x: 0, y, px: 0, py: y, vx: 0, vy: 0, face: -Math.PI / 2, hp: 6, do: 'free', time: 0, move: null, struck: new Set() }; this.away = true; }
		wave() { this.foes = [0, 1, 2, 3].map(i => { const a = -Math.PI / 2 + (i - 1.5) * .7, x = Math.cos(a) * 5, y = Math.sin(a) * 5; return { id: 'e' + (i + 1 + this.wins * 4), x, y, px: x, py: y, vx: 0, vy: 0, face: Math.PI / 2, hp: 3, do: 'wait', time: 0, rest: .6 + i * .35, side: i % 2 ? 1 : -1, cue: 0 }; }); this.empty = 0; }
		sees(e) { const c = this.cam; return Math.abs(e.x - c.x) < c.w * .96 && Math.abs(e.y - c.y) < c.w * .9; }
		// The fight runs in fixed steps, the picture lies between the last two. "decide" is asked once per step, so a bot plays the same at any frame rate.
		advance(dt, decide) { this.debt = Math.min(this.debt + dt, .1); while (this.debt > 1e-6) { this.debt -= STEP; this.step(decide(this) || {}); } this.part = Math.min(1, Math.max(0, 1 + this.debt / STEP)); }
		step(i) {
			this.steps++; this.t = this.steps * STEP; for (const o of [this.p, ...this.foes]) { o.px = o.x; o.py = o.y; }
			let dt = STEP; if (this.slow > 0) { this.slow -= STEP; dt *= .1; }		// a hit is a short, deep slow-down, not a dead stop
			for (const b of ['light', 'heavy', 'dodge']) if (i[b]) this.held = { b, age: 0 }; if (this.held && (this.held.age += STEP) > .2) this.held = null;
			this.sinceStart += dt; this.player(i, dt); for (const e of this.foes) this.foe(e, dt); this.apart(); for (const o of [this.p, ...this.foes]) { const x = o.x - FIRE.x, y = o.y - FIRE.y, d = len(x, y) || .01; if (d < 1.1) { o.x = FIRE.x + x / d * 1.1; o.y = FIRE.y + y / d * 1.1; } } this.look(dt); if (this.steps % 6 === 0) this.watch();
			if (this.foes.every(e => e.do === 'dead')) { if ((this.empty += STEP) > 2.5) { this.wins++; this.say('win'); this.wave(); } }
		}
		glide(o, wx, wy, dt, quick) { const k = 1 - Math.exp(-quick * dt); o.vx += (wx - o.vx) * k; o.vy += (wy - o.vy) * k; o.x += o.vx * dt; o.y += o.vy * dt; }
		player(i, dt) {
			const p = this.p, l = len(i.x || 0, i.y || 0), wx = l > .1 ? (i.x || 0) / Math.max(l, 1) : 0, wy = l > .1 ? (i.y || 0) / Math.max(l, 1) : 0; p.time += dt; const quick = this.on.move ? 14 : 400;
			if (p.do === 'dead') { if (p.time > (this.on.retry ? 1.4 : 3.6)) { this.born(this.on.retry ? DOOR : FAR); this.wave(); this.cam = { x: 0, y: this.p.y, w: this.cam.w }; this.say('control'); } return; }
			if (this.away && this.foes.some(e => e.do !== 'dead' && len(e.x - p.x, e.y - p.y) < 4)) { this.away = false; this.say('fight'); }
			if (p.do === 'hurt') { this.glide(p, 0, 0, dt, 8); if (p.time > .32) this.set(p, 'free'); return; }
			if (p.do === 'dodge') { p.x += p.dx * 8.2 * dt; p.y += p.dy * 8.2 * dt; if (p.time > .40) { this.set(p, 'free'); p.vx = p.dx * 2; p.vy = p.dy * 2; } return; }
			if (p.do === 'attack') {
				const m = p.move, rest = p.time - m.wind - m.act; if (p.time < m.wind * .7 && p.aim) { p.face += turn(p.face, Math.atan2(p.aim.y - p.y, p.aim.x - p.x)) * (1 - Math.exp(-22 * dt)); }
				if (p.time < m.wind + m.act) { const gap = p.aim ? len(p.aim.x - p.x, p.aim.y - p.y) : 9, go = p.aim ? Math.max(0, Math.min(5.5, (gap - 1.15) * 11)) : 1.2; p.x += Math.cos(p.face) * go * dt; p.y += Math.sin(p.face) * go * dt; }
				if (p.time >= m.wind && p.time < m.wind + m.act) for (const e of this.foes) if (e.do !== 'dead' && !p.struck.has(e.id) && len(e.x - p.x, e.y - p.y) < REACH + (m === HEAVY ? .2 : 0) && Math.abs(turn(p.face, Math.atan2(e.y - p.y, e.x - p.x))) < 1.05) { p.struck.add(e.id); this.hit(e, m); }
				if (rest > 0) { const b = this.held && this.held.b; if (b === 'dodge' && rest > m.rest * .25) this.dodge(wx, wy); else if (b && b !== 'dodge' && rest > m.rest * .42) this.swing(b, wx, wy); else if (rest > m.rest || (rest > m.rest * .7 && l > .1)) this.set(p, 'free'); }
				p.vx = p.vy = 0; return;
			}
			if (this.held) { const b = this.held.b; if (b === 'dodge') this.dodge(wx, wy); else this.swing(b, wx, wy); return; }
			this.glide(p, wx * 4.4, wy * 4.4, dt, quick); if (l > .1) { const d = turn(p.face, Math.atan2(wy, wx)); p.face += this.on.move ? d * (1 - Math.exp(-14 * dt)) : d; }
		}
		set(o, what) { o.do = what; o.time = 0; }
		dodge(x, y) { const p = this.p; this.held = null; if (!x && !y) { x = -Math.cos(p.face); y = -Math.sin(p.face); } const l = len(x, y) || 1; p.dx = x / l; p.dy = y / l; this.set(p, 'dodge'); this.say('dodge'); }
		swing(kind, x, y) {
			const p = this.p, way = x || y ? Math.atan2(y, x) : p.face; let best = null, least = 1e9; this.held = null;		// the stick chooses, then the nearest
			for (const e of this.foes) { if (e.do === 'dead') continue; const d = len(e.x - p.x, e.y - p.y), a = Math.abs(turn(way, Math.atan2(e.y - p.y, e.x - p.x))); if (d > 3 || (a > 1.5 && d > 1.9)) continue; const v = d + a * .9; if (v < least) { least = v; best = e; } }
			p.aim = best; p.move = kind === 'heavy' ? HEAVY : LIGHT; p.struck = new Set(); this.set(p, 'attack'); this.say('swing', { kind });
		}
		hit(e, m) {
			const heavy = this.on.weight, a = Math.atan2(e.y - this.p.y, e.x - this.p.x); e.hp -= m.hurt; const dead = e.hp <= 0, stop = heavy ? m.stop * (dead ? 1.5 : 1) : 0;
			if (heavy) { this.slow = Math.max(this.slow, stop); e.vx = Math.cos(a) * m.push * 8; e.vy = Math.sin(a) * m.push * 8; }
			this.say('hit', { by: 'player', on: e.id, stop, react: heavy || dead, kill: dead, x: e.x, y: e.y, a, big: m === HEAVY });
			if (dead) this.set(e, 'dead'); else if (heavy && (m === HEAVY || !(e.do === 'swing' || (e.do === 'wind' && e.time > GOOD.wind * .5)))) { this.set(e, 'hurt'); e.rest = Math.max(e.rest, .4); }		// late in its attack only a heavy hit stops it
		}
		foe(e, dt) {
			const p = this.p, r = this.on.spacing ? GOOD : POOR, dx = p.x - e.x, dy = p.y - e.y, d = len(dx, dy) || .01, a = Math.atan2(dy, dx); e.time += dt; e.cue = Math.max(0, e.cue - dt);
			if (e.do === 'dead') { this.glide(e, 0, 0, dt, 7); return; }
			if (e.do === 'hurt') { this.glide(e, 0, 0, dt, 9); if (e.time > .45) this.set(e, 'wait'); return; }
			if (e.do === 'wind') { if (e.time < r.wind * .7) e.face += turn(e.face, a) * (1 - Math.exp(-9 * dt)); this.glide(e, d > 1.4 ? Math.cos(e.face) * 1.6 : 0, d > 1.4 ? Math.sin(e.face) * 1.6 : 0, dt, 10); if (e.time >= r.wind) { this.set(e, 'swing'); e.done = false; this.say('cut', { x: e.x, y: e.y }); } return; }
			if (e.do === 'swing') {
				if (!e.done && p.do !== 'dead' && d < REACH && Math.abs(turn(e.face, a)) < .95) { const safe = p.do === 'dodge' && p.time > .05 && p.time < .28; e.done = true; if (safe) this.say('dodged'); else this.wound(e, a); }
				this.glide(e, 0, 0, dt, 12); if (e.time > r.act) { this.set(e, 'rest'); } return;
			}
			if (e.do === 'rest') { this.glide(e, 0, 0, dt, 12); if (e.time > r.rest) { this.set(e, 'wait'); e.rest = this.on.spacing ? .9 + this.rnd() * 1.3 : .15; } return; }
			e.face += turn(e.face, a) * (1 - Math.exp(-8 * dt)); if (p.do === 'dead' || d > 14) { this.glide(e, 0, 0, dt, 6); e.do = 'wait'; return; }
			if (e.do === 'go') { if (d < 1.55) { this.set(e, 'wind'); const seen = this.sees(e); this.say('windup', { who: e.id, lands: r.wind, seen, cue: !seen && this.on.spacing, x: e.x, y: e.y }); } else if (e.time > 2.5) { this.set(e, 'wait'); e.rest = .4; } else this.glide(e, Math.cos(a) * 3.7, Math.sin(a) * 3.7, dt, 9); return; }
			e.rest -= dt; const busy = this.foes.filter(o => o.do === 'go' || o.do === 'wind' || o.do === 'swing').length;
			if (e.rest <= 0 && busy < r.most && this.sinceStart > r.gap && d < 7) { this.sinceStart = 0; this.set(e, 'go'); if (!this.sees(e) && this.on.spacing) this.say('shout', { x: e.x, y: e.y }); return; }
			// waiting: keep the distance and walk round, now and then the other way
			if (this.rnd() < dt * .4) e.side = -e.side; const off = Math.max(-1, Math.min(1, (d - r.ring) / .7)), round = this.on.spacing ? .55 * e.side : 0; this.glide(e, (Math.cos(a) * off - Math.sin(a) * round) * (d < 2.4 ? 3.8 : 2.2), (Math.sin(a) * off + Math.cos(a) * round) * (d < 2.4 ? 3.8 : 2.2), dt, 6);
		}
		wound(e, a) { const p = this.p; p.hp--; this.say('hit', { by: e.id, on: 'player', stop: this.on.weight ? .07 : 0, react: true, x: p.x, y: p.y, a: a + Math.PI }); if (this.on.weight) this.slow = Math.max(this.slow, .07); p.vx = Math.cos(a) * 3; p.vy = Math.sin(a) * 3; if (p.hp <= 0) { this.set(p, 'dead'); this.deaths++; this.say('death'); } else this.set(p, 'hurt'); }
		apart() { const all = this.foes.filter(e => e.do !== 'dead'), want = this.on.spacing ? 1.5 : .7; for (const e of all) { for (const o of all) if (o !== e) { const x = e.x - o.x, y = e.y - o.y, d = len(x, y) || .01; if (d < want) { const k = (want - d) * .06; e.x += x / d * k; e.y += y / d * k; } } const x = e.x - this.p.x, y = e.y - this.p.y, d = len(x, y) || .01; if (d < .8 && this.p.do !== 'dead') { e.x += x / d * (.8 - d); e.y += y / d * (.8 - d); } } }
		look(dt) {		// pulls back until everybody nearby fits, and leans towards them. A slow spring, or it makes people seasick
			const c = this.cam, p = this.p; let x = p.x, y = p.y, w = 3.6; if (this.on.camera) { const near = this.foes.filter(e => e.do !== 'dead' && len(e.x - p.x, e.y - p.y) < 9); if (near.length) { x += (near.reduce((s, e) => s + e.x, 0) / near.length - p.x) * .4; y += (near.reduce((s, e) => s + e.y, 0) / near.length - p.y) * .4; } w = Math.max(5.2, ...near.map(e => Math.max(Math.abs(e.x - x) + 1.2, (Math.abs(e.y - y) + 1.2) * 1.1)), Math.abs(p.x - x) + 1.5); w = Math.min(w, 10); }
			const k = 1 - Math.exp(-(this.on.camera ? 5 : 30) * dt); c.x += (x - c.x) * k; c.y += (y - c.y) * k; c.w += (w - c.w) * (1 - Math.exp(-(w > c.w ? 6 : 1.5) * dt));
		}
		watch() { if (this.p.do === 'dead') return; const E = this.foes.filter(e => e.do !== 'dead').map(e => ({ id: e.id, m: +len(e.x - this.p.x, e.y - this.p.y).toFixed(2), seen: this.sees(e), busy: e.do === 'go' || e.do === 'wind' || e.do === 'swing', waits: e.do === 'wait' })); if (E.length) this.log.push({ e: 'look', t: +this.t.toFixed(3), enemies: E }); }
	}
	// Plays with the same buttons as a person. skill 0 to 1 is how often it dodges in time.
	function bot(skill = .7, seed = 5) {
		let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; const seen = new Map();
		return f => {
			const p = f.p, E = f.foes.filter(e => e.do !== 'dead'); if (!E.length || p.do === 'dead') return {}; const near = E.reduce((a, b) => len(a.x - p.x, a.y - p.y) < len(b.x - p.x, b.y - p.y) ? a : b), d = len(near.x - p.x, near.y - p.y), x = (near.x - p.x) / d, y = (near.y - p.y) / d;
			for (const e of E) if (e.do === 'swing' || (e.do === 'wind' && e.time > (f.on.spacing ? GOOD : POOR).wind - .08)) { const id = e.id + '_' + Math.round((f.t - e.time) * 10); if (!seen.has(id) && len(e.x - p.x, e.y - p.y) < 2.2) { seen.set(id, rnd() < skill); if (seen.get(id)) return { x: -x, y: -y, dodge: true }; } }
			if (d > 2.3) return { x, y }; if (p.do === 'free' || p.do === 'attack') return { x, y, light: f.steps % 9 === 0, heavy: near.do === 'rest' && f.steps % 40 === 0 }; return { x, y };
		};
	}
	root.Room = { Fight, bot, STEP, SWITCHES, FIRE, GOOD, POOR, LIGHT, HEAVY, turn }; if (typeof module !== 'undefined') module.exports = root.Room;
})(typeof globalThis !== 'undefined' ? globalThis : this);
