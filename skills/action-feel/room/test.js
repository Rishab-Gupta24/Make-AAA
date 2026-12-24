// node test.js [folder]: plays the room with a bot, at three frame rates, good and poor. With a folder it also writes the logs for fight_report.py
const { Fight, bot, SWITCHES } = require('./core.js'), fs = require('fs'), path = require('path'); let bad = 0; const ok = (x, s) => { if (!x) bad++; console.log(x ? 'ok  ' : 'FAIL', s); };
const play = (on, fps, seconds, skill) => { const f = new Fight(on, 3), b = bot(skill); for (let i = 0; i < seconds * fps; i++) f.advance(1 / fps, b); return f; }, brief = f => f.log.filter(x => x.e !== 'look').map(x => x.e + x.t).join();
const off = Object.fromEntries(SWITCHES.map(s => [s, false])), good = play({}, 60, 90, .55), poor = play(off, 60, 90, .55), n = (f, e) => f.log.filter(x => x.e === e).length;
ok(n(good, 'hit') > 20 && n(good, 'windup') > 10, `the bot really fights: ${n(good, 'hit')} hits, ${n(good, 'windup')} enemy attacks, ${good.wins} wins, ${good.deaths} deaths`);
ok(brief(play({}, 30, 40, .55)) === brief(play({}, 60, 40, .55)) && brief(play({}, 120, 40, .55)) === brief(play({}, 60, 40, .55)), 'same fight at 30, 60 and 120 frames a second');
const most = f => Math.max(...f.log.filter(x => x.e === 'look').map(l => l.enemies.filter(e => e.busy).length)); ok(most(good) <= 2, `never more than two attack, seen ${most(good)}`); ok(most(poor) > 2, `without spacing they pile on, seen ${most(poor)}`);
const idle = new Fight({}, 3); for (let i = 0; i < 90 * 60; i++) idle.advance(1 / 60, f => f.p.y > 3 ? { y: -1 } : {}); ok(idle.deaths > 0, `who only stands there dies, ${idle.deaths} times`);
ok([good, poor, idle].every(f => [f.p, ...f.foes, f.cam].every(o => Number.isFinite(o.x) && Number.isFinite(o.y))), 'nobody left the numbers');
const back = (f, e) => { const d = f.log.find(x => x.e === 'death'), c = d && f.log.find(x => x.e === e && x.t > d.t); return c ? c.t - d.t : 99; }; ok(back(idle, 'control') < 3 && back(idle, 'fight') < 15, `after dying ${back(idle, 'control').toFixed(1)} s to moving, ${back(idle, 'fight').toFixed(1)} s to the fight`);
if (process.argv[2]) for (const [name, f] of [['good', good], ['poor', poor]]) fs.writeFileSync(path.join(process.argv[2], name + '.jsonl'), f.log.map(x => JSON.stringify(x)).join('\n') + '\n');
console.log(bad ? bad + ' FAILED' : 'ALL GOOD'); process.exit(bad ? 1 : 0);
