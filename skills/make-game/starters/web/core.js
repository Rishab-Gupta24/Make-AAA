// The rules of the game, without a screen. Seconds and metres. Runs in the browser and in node (test.js).
// This is a starting point: replace the rules, keep the shape. Fixed steps, a seed, a log, a winner and a loser.
(function (root) {
	const STEP = 1 / 60, WIDE = 16, HIGH = 9, NEED = 5, FAST = 4.5;
	class Game {
		constructor(seed = 1) { this.s = seed >>> 0 || 1; this.t = 0; this.steps = 0; this.debt = 0; this.log = []; this.news = []; this.state = 'play'; this.got = 0; this.p = { x: 2, y: 4.5, px: 2, py: 4.5 }; this.foe = { x: 14, y: 4.5, px: 14, py: 4.5 }; this.light = this.place(); this.say('start'); }
		rnd() { this.s ^= this.s << 13; this.s >>>= 0; this.s ^= this.s >>> 17; this.s ^= this.s << 5; this.s >>>= 0; return this.s / 4294967296; }		// never Math.random here, or no run can be repeated
		say(e, more) { const x = { e, t: +this.t.toFixed(3), ...more }; this.log.push(x); this.news.push(x); }
		place() { return { x: 1 + this.rnd() * (WIDE - 2), y: 1 + this.rnd() * (HIGH - 2) }; }
		// decide(game) gives { x, y } from -1 to 1. Keyboard, controller, touch and the bot all come in here
		advance(dt, decide) { this.debt = Math.min(this.debt + dt, .1); while (this.debt > 1e-6) { this.debt -= STEP; this.step(decide(this) || {}); } this.part = Math.min(1, Math.max(0, 1 + this.debt / STEP)); }
		step(i) {
			for (const o of [this.p, this.foe]) { o.px = o.x; o.py = o.y; } if (this.state !== 'play') return; this.steps++; this.t = this.steps * STEP;
			const x = i.x || 0, y = i.y || 0, l = Math.max(1, Math.hypot(x, y)), p = this.p, f = this.foe; p.x = Math.min(WIDE - .3, Math.max(.3, p.x + x / l * FAST * STEP)); p.y = Math.min(HIGH - .3, Math.max(.3, p.y + y / l * FAST * STEP));
			const d = Math.hypot(p.x - f.x, p.y - f.y) || 1, v = 2 + this.got * .3; f.x += (p.x - f.x) / d * v * STEP; f.y += (p.y - f.y) / d * v * STEP;
			if (Math.hypot(p.x - this.light.x, p.y - this.light.y) < .6) { this.got++; this.say('got', { n: this.got }); this.light = this.place(); if (this.got >= NEED) { this.state = 'won'; this.say('won'); return; } }
			if (d < .6) { this.state = 'lost'; this.say('lost'); }
		}
	}
	const bot = g => { const p = g.p, f = g.foe, a = g.light, d = Math.hypot(a.x - p.x, a.y - p.y) || 1, e = Math.hypot(p.x - f.x, p.y - f.y) || 1, k = e < 2.5 ? 2.2 : 0; return { x: (a.x - p.x) / d + (p.x - f.x) / e * k + (p.y - f.y) / e * k * .8, y: (a.y - p.y) / d + (p.y - f.y) / e * k - (p.x - f.x) / e * k * .8 }; };
	root.Core = { Game, bot, STEP, WIDE, HIGH, NEED }; if (typeof module !== 'undefined') module.exports = root.Core;
})(typeof globalThis !== 'undefined' ? globalThis : this);
