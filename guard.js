// The guard: a drawn scene with a head (or three) that can look anywhere.
// Each head was rendered in 13 turns by 3 tilts; this blends between them so the look is smooth,
// lines the blends up by the eyes, and adds the live light: eyes, flames and sparks.
export class Guard {
  constructor(root, base) {
    this.root = root; this.base = base; this.who = null; this.sets = {};
    this.cv = root.querySelector('canvas'); this.g = this.cv.getContext('2d');
    this.calm = matchMedia('(prefers-reduced-motion: reduce)'); this.on = true; this.flare = 0; this.dim = 0; this.sparks = []; this.t = 0;
    this.glow = glowSprite(); this.want = null; this.idleAt = 0; this.kick = 0; this.mood = 'idle';
    new IntersectionObserver(e => { this.on = e[0].isIntersecting; if (this.on) this.wake(); }).observe(root);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) this.wake(); });
  }

  async load(who) {
    if (this.sets[who]) return this.sets[who];
    return this.sets[who] = (async () => {
      const m = await (await fetch(`${this.base}${who}.json`)).json();
      const heads = await Promise.all(Object.entries(m.heads).map(async ([k, h]) => {
        const img = new Image(); img.src = `${this.base}${who}-${k}.webp`; await img.decode();
        return { k, ...h, img, yaw: m.yaw[k], cols: h.cols, s: { y: h.rest, p: 0, r: 0, vy: 0, vp: 0, vr: 0, jaw: 0, vj: 0 }, to: { y: h.rest, p: 0, r: 0, jaw: 0 }, lag: k === 'mid' ? 1 : .72 };
      }));
      return { ...m, heads, who };
    })().catch(e => { delete this.sets[who]; throw e; });
  }

  async show(who) {
    const turn = this.turn = (this.turn || 0) + 1, set = await this.load(who);
    if (turn !== this.turn) return false;
    this.set = set; this.who = who; this.mood = 'idle'; this.want = null;
    const b = this.box = [0, 0, set.W, set.H];
    this.cv.width = b[2]; this.cv.height = b[3]; this.t = performance.now(); this.wake(); return true;
  }

  // x and y in page pixels; null lets him wander
  look(x, y) {
    if (!this.set) return;
    if (x == null) { this.want = null; return; }
    const r = this.cv.getBoundingClientRect(), s = this.set.W / r.width;
    this.want = [(x - r.left) * s, (y - r.top) * s]; this.idleAt = performance.now() + 3800; this.wake();
  }
  nod() { this.kick = 5; this.wake(); }
  puzzled(v) { if (this.mood === 'call') return; this.mood = v ? 'puzzled' : 'idle'; this.wake(); }
  call() {                                              // bark, caw or chatter; resolves at the widest moment
    if (!this.set) return Promise.resolve();
    this.mood = 'call'; this.callAt = performance.now(); this.wake();
    return new Promise(r => setTimeout(r, this.calm.matches ? 0 : 420));
  }

  wake() { if (!this.raf && this.on && !document.hidden) { this.last = 0; this.raf = requestAnimationFrame(t => this.frame(t)); } }

  aim(now) {
    const S = this.set, D = S.W * .27;
    S.heads.forEach((h, i) => {
      const to = h.to; to.r = 0; to.jaw = 0;
      if (this.want) {
        to.y = Math.atan2(this.want[0] - h.pivot[0], D) * 57.3; to.p = Math.atan2(this.want[1] - (h.pivot[1] - S.W * .04), D * 1.25) * 57.3;
      } else if (!h.next || now > h.next) {               // left alone, he looks around by himself
        const rest = Math.random() < .45; h.next = now + 1500 + Math.random() * 3600;
        to.y = rest ? h.rest : h.rest + (Math.random() - .5) * 62; to.p = rest ? 0 : (Math.random() - .4) * 22;
      }
      if (this.mood === 'puzzled') { to.r = [17, -15, 19][(i + (S.heads.length > 1 ? 0 : 2)) % 3]; to.p = -3; }
      if (this.mood === 'call') {
        const e = now - this.callAt, lead = h.k === 'mid' ? 0 : 130 + i * 60; to.y = h.rest; to.p = 0;
        const u = e - 240 - lead; to.jaw = u > 0 && (u < 300 || (u > 430 && u < 720)) ? 1 : 0;
        if (e > 1500 && i === 0) this.mood = 'idle';
      }
      to.y = Math.max(h.yaw[0], Math.min(h.yaw[1], to.y)); to.p = Math.max(S.pitch[0], Math.min(S.pitch[2], to.p));
      const st = (h.yaw[1] - h.yaw[0]) / (S.nyaw - 1);   // come to rest on a drawn frame, so a still head is sharp
      if (this.mood !== 'call') { to.y = h.yaw[0] + Math.round((to.y - h.yaw[0]) / st) * st; to.p = [S.pitch[0], S.pitch[0] / 2, 0, S.pitch[2] / 2, S.pitch[2]].reduce((a, b) => Math.abs(b - to.p) < Math.abs(a - to.p) ? b : a); }
    });
  }

  frame(now) {
    this.raf = 0; if (!this.set || !this.on || document.hidden) return;
    const dt = Math.min(.034, this.last ? (now - this.last) / 1000 : .016); this.last = now;
    if (this.want && now > this.idleAt && this.mood === 'idle') this.want = null;
    this.aim(now);
    const still = this.calm.matches;
    for (const h of this.set.heads) {
      const s = h.s, k = 92 * h.lag, c = 15.5 * Math.sqrt(h.lag);
      if (still) { s.y = h.to.y; s.p = h.to.p; s.r = h.to.r; s.jaw = 0; continue; }
      s.vp += this.kick * 9 * h.lag;
      for (const [a, v, K, C] of [['y', 'vy', k, c], ['p', 'vp', k, c], ['r', 'vr', 60, 10], ['jaw', 'vj', 520, 34]]) { s[v] += ((h.to[a] - s[a]) * K - s[v] * C) * dt; s[a] += s[v] * dt; }
      s.jaw = Math.max(0, Math.min(1, s.jaw));
    }
    this.kick = 0; this.flare += ((this.mood === 'call' ? 1 : this.want ? .45 : .12) - this.flare) * Math.min(1, dt * 7); this.dim += ((this.mood === 'puzzled' ? 1 : 0) - this.dim) * Math.min(1, dt * 6);
    this.draw(now);
    if (!still || this.want || this.mood !== 'idle') this.raf = requestAnimationFrame(t => this.frame(t));
  }

  draw(now) {
    const g = this.g, S = this.set, n = S.nyaw; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, this.cv.width, this.cv.height);
    const order = [...S.heads].sort((a, b) => (a.k === 'mid') - (b.k === 'mid')), lights = [];
    for (const h of order) {
      const s = h.s, fx = Math.max(0, Math.min(n - 1, (s.y - h.yaw[0]) / (h.yaw[1] - h.yaw[0]) * (n - 1))), i = Math.min(n - 2, Math.floor(fx)), u = fx - i;
      const row = s.p <= 0 ? 0 : 1, v = row ? Math.min(1, s.p / S.pitch[2]) : Math.max(0, 1 - s.p / S.pitch[0]);
      const list = [[row * n + i, (1 - u) * (1 - v)], [row * n + i + 1, u * (1 - v)], [(row + 1) * n + i, (1 - u) * v], [(row + 1) * n + i + 1, u * v]];
      if (s.jaw > .02) {                                  // the mouth has its own frames, drawn at rest
        const j = s.jaw * S.jaw.length, a = Math.floor(j), f = j - a, base = S.pitch.length * n; for (const q of list) q[1] *= a > 0 ? 0 : 1 - f;
        if (a > 0) list.push([base + a - 1, a < S.jaw.length ? 1 - f : 1]); if (a < S.jaw.length) list.push([base + a, f]);
      }
      const use = list.filter(q => q[1] > .012).sort((a, b) => b[1] - a[1]), sum = use.reduce((a, q) => a + q[1], 0);
      const mid = [0, 0]; for (const [f, w] of use) { const e = h.eyes[f]; mid[0] += (e[0] + e[3]) / 2 * w / sum; mid[1] += (e[1] + e[4]) / 2 * w / sum; }
      const px = h.pivot[0], py = h.pivot[1]; g.save(); g.translate(px, py); g.rotate(s.r * Math.PI / 180); g.translate(-px, -py);
      let done = 0;
      for (const [f, w] of use) {
        const e = h.eyes[f], dx = mid[0] - (e[0] + e[3]) / 2, dy = mid[1] - (e[1] + e[4]) / 2, up = Math.max(S.W * .023, py - (h.y + mid[1]));
        done += w; g.globalAlpha = w / done; g.save();    // lean each drawing about the neck until its eyes meet the others'
        g.translate(px, py); g.transform(1, 0, -dx / up, 1 - dy / up, 0, 0); g.translate(-px, -py);
        g.drawImage(h.img, f % h.cols * h.w, Math.floor(f / h.cols) * h.h, h.w, h.h, h.x, h.y, h.w, h.h); g.restore();
      }
      g.globalAlpha = 1;
      const e = h.eyes[use[0][0]]; for (const o of [0, 3]) lights.push([h, h.x + e[o] + mid[0] - (e[0] + e[3]) / 2, h.y + e[o + 1] + mid[1] - (e[1] + e[4]) / 2, e[o + 2], g.getTransform()]);
      g.restore();
    }
    g.globalCompositeOperation = 'lighter';
    const beat = this.calm.matches ? 1 : 1 + Math.sin(now / 900) * .10 + Math.sin(now / 137) * .03;
    for (const [h, x, y, face, m] of lights) { if (face < .12) continue; g.setTransform(m); const r = S.eye * (3.2 + this.flare * 4.6) * beat; g.globalAlpha = Math.min(1, (.30 + this.flare * .62) * face * (1 - this.dim * .75)); g.drawImage(this.glow, x - r, y - r, r * 2, r * 2); }
    g.setTransform(1, 0, 0, 1, 0, 0);
    if (!this.calm.matches) {
      S.flames.forEach(([x, y], i) => { const f = .62 + .2 * Math.sin(now / 210 + i * 2.1) + .14 * Math.sin(now / 71 + i * 5) , r = S.W * .026 * (.9 + f * .2); g.globalAlpha = .30 * f; g.drawImage(this.glow, x - r, y - r, r * 2, r * 2); });
      if (S.lamp) { const f = .7 + .16 * Math.sin(now / 260) + .1 * Math.sin(now / 83), r = S.W * .085 * (.95 + f * .1); g.globalAlpha = .34 * f; g.drawImage(this.glow, S.lamp[0] - r, S.lamp[1] - r, r * 2, r * 2); }
      this.embers(now);
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }

  embers(now) {
    const S = this.set, g = this.g, a = this.sparks, [x0, x1, y1] = S.fire;
    while (a.length < 26) a.push({ x: x0 + Math.random() * (x1 - x0), y: y1 - Math.random() * S.W * .24, v: (20 + Math.random() * 46) * S.W / 1760, s: (.8 + Math.random() * 1.9) * S.W / 1760, p: Math.random() * 9, l: Math.random() });
    for (let i = a.length; i--;) {
      const p = a[i]; p.y -= p.v / 60 * (1 + this.flare); p.l += .0022; const x = p.x + Math.sin(now / 900 + p.p) * S.W * .0074, life = Math.sin(Math.min(1, p.l) * Math.PI);
      if (p.l >= 1) { p.x = x0 + Math.random() * (x1 - x0); p.y = y1; p.l = 0; continue; }
      g.globalAlpha = life * .8; g.fillStyle = '#ff8a45'; g.beginPath(); g.arc(x, p.y, p.s, 0, 7); g.fill(); const r = p.s * 6; g.globalAlpha = life * .35; g.drawImage(this.glow, x - r, p.y - r, r * 2, r * 2);
    }
  }
}

function glowSprite() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,150,60,.95)'); r.addColorStop(.14, 'rgba(255,96,28,.62)'); r.addColorStop(.42, 'rgba(214,44,14,.20)'); r.addColorStop(1, 'rgba(120,10,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return c;
}

// where the caret sits in a text field, in page pixels
const ruler = document.createElement('canvas').getContext('2d');
export function caret(el) {
  const c = getComputedStyle(el), r = el.getBoundingClientRect(); ruler.font = `${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;
  const w = ruler.measureText(el.value.slice(0, el.selectionStart ?? el.value.length)).width; return [Math.min(r.right - 12, r.left + parseFloat(c.paddingLeft) + w), r.top + r.height / 2];
}
