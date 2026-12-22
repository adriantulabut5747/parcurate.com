// The guard: a drawn scene with a head (or three) that can look anywhere.
// Each head was rendered in 13 turns by 3 tilts, with a rough map of its depth. For any look in between, the nearest
// pictures are bent to that exact angle and mixed, so a turn is smooth and has no double edges. Then the live light
// goes on top: eyes, flames and sparks.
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
        const img = await picture(`${this.base}${who}-${k}.webp`);
        return { k, ...h, img, yaw: m.yaw[k], cols: h.cols, s: { y: h.rest, p: 0, r: 0, vy: 0, vp: 0, vr: 0, jaw: 0, vj: 0 }, to: { y: h.rest, p: 0, r: 0, jaw: 0 }, lag: k === 'mid' ? 1 : .72 };
      }));
      return { ...m, heads, who };
    })().catch(e => { delete this.sets[who]; throw e; });
  }

  async show(who) {
    const turn = this.turn = (this.turn || 0) + 1, set = await this.load(who);
    if (turn !== this.turn) return false;
    this.bend ??= Bend.make() || false;
    if (this.bend) { if (this.set !== set) this.set?.heads.forEach(h => { if (h.gl) this.bend.drop(h); }); set.heads.forEach(h => { if (!h.gl) this.bend.add(h); }); }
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
      const off = (v, a, b) => { const u = (v - a) / (b - a), k = Math.floor(u), f = u - k; return f > .38 && f < .62 ? a + (k + (f < .5 ? .38 : .62)) * (b - a) : v; };      // come to rest nearer one picture than two
      to.y = off(to.y, h.yaw[0], h.yaw[0] + (h.yaw[1] - h.yaw[0]) / (S.nyaw - 1)); to.p = to.p < 0 ? off(to.p, S.pitch[0], 0) : off(to.p, 0, S.pitch[2]);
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
      const row = s.p <= 0 ? 0 : 1, v = row ? Math.min(1, Math.max(0, s.p / S.pitch[2])) : Math.max(0, 1 - s.p / S.pitch[0]);
      const list = [[row * n + i, (1 - u) * (1 - v)], [row * n + i + 1, u * (1 - v)], [(row + 1) * n + i, (1 - u) * v], [(row + 1) * n + i + 1, u * v]], base = S.pitch.length * n;
      if (s.jaw > .02) {                                  // the mouth has its own frames, drawn at rest
        const j = s.jaw * S.jaw.length, a = Math.floor(j), f = j - a; for (const q of list) q[1] *= a > 0 ? 0 : 1 - f;
        if (a > 0) list.push([base + a - 1, a < S.jaw.length ? 1 - f : 1]); if (a < S.jaw.length) list.push([base + a, f]);
      }
      const eyes = [0, 3].map(o => { let x = 0, y = 0, c = 0, t = 0; for (const [f, w] of list) { const e = h.eyes[f]; x += e[o] * w; y += e[o + 1] * w; c += e[o + 2] * w; t += w; } return [x / t, y / t, c / t]; });
      const px = h.pivot[0], py = h.pivot[1]; g.save(); g.translate(px, py); g.rotate(s.r * Math.PI / 180); g.translate(-px, -py);
      let use = list.map(([f, w]) => [f, s.jaw > .02 ? w : w ** 5]).filter(q => q[1] > .0004); const sum = use.reduce((a, q) => a + q[1], 0); use = use.map(([f, w]) => [f, w / sum]);
      const pose = f => f >= base ? [h.rest, 0] : [h.yaw[0] + (h.yaw[1] - h.yaw[0]) * (f % n) / (n - 1), S.pitch[Math.floor(f / n)]];
      if (h.gl && this.bend.ok) g.drawImage(this.bend.draw(S, h, use, pose, h.yaw[0] + (h.yaw[1] - h.yaw[0]) * fx / (n - 1), s.p, base), 0, 0, h.w, h.h, h.x, h.y, h.w, h.h);
      else { const f = use.sort((a, b) => b[1] - a[1])[0][0]; g.drawImage(h.img, f % h.cols * h.w, Math.floor(f / h.cols) * h.h, h.w, h.h, h.x, h.y, h.w, h.h); }
      for (const [x, y, face] of eyes) lights.push([h, h.x + x, h.y + y, face, g.getTransform()]);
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

// Bends a picture of a head to a nearby angle, using the depth map that came with it.
// read as a file first, so WebGL may use it wherever the page is framed; a plain image if that is refused
async function picture(src) {
  const img = new Image();
  try { const r = await fetch(src); if (!r.ok) throw 0; const url = URL.createObjectURL(await r.blob()); img.src = url; await img.decode(); URL.revokeObjectURL(url); } catch { img.src = src; await img.decode(); }
  return img;
}

const VS = `attribute vec2 g;attribute float d;uniform vec4 box,cell;uniform vec2 full;uniform vec3 at;uniform mat3 m;uniform float reach;varying vec2 uv;
void main(){float k=full.x*1.25,cx=full.x*(.5+2.55/14.),y=at.y+(d-.5)*2.*reach,far=y+17.5;vec2 p=box.xy+g*box.zw;
vec3 v=m*(vec3((p.x-cx)*far/k,y,(full.y*.5-p.y)*far/k-1.2)-at)+at;far=v.y+17.5;
vec2 o=vec2(cx+k*v.x/far,full.y*.5-k*(v.z+1.2)/far)-box.xy;gl_Position=vec4(o.x/box.z*2.-1.,1.-o.y/box.w*2.,clamp(v.y/5.,-1.,1.),1.);uv=cell.xy+g*cell.zw;}`;
const FS = `precision mediump float;varying highp vec2 uv;uniform sampler2D t;uniform float w;void main(){vec4 c=texture2D(t,uv);if(c.a<.02)discard;gl_FragColor=c*w;}`;
export class Bend {
  static make() { try { return new Bend(); } catch { return null; } }
  constructor() {
    const cv = this.cv = document.createElement('canvas'), gl = this.gl = cv.getContext('webgl', { alpha: true, depth: true, antialias: false }); if (!gl) throw new Error('no WebGL');
    this.ok = true; cv.addEventListener('webglcontextlost', () => { this.ok = false; });      // without WebGL he turns frame by frame
    const p = this.p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) + gl.getAttachedShaders(p).map(o => gl.getShaderInfoLog(o))); gl.useProgram(p);
    this.u = Object.fromEntries(['box', 'cell', 'full', 'at', 'm', 'reach', 'w'].map(k => [k, gl.getUniformLocation(p, k)])); this.a = [gl.getAttribLocation(p, 'g'), gl.getAttribLocation(p, 'd')]; this.a.forEach(a => gl.enableVertexAttribArray(a));
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); this.grids = {};
  }
  grid(n) {
    const gl = this.gl; if (this.grids[n]) return this.grids[n]; const v = [], x = [];
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { v.push(i / n, j / n); if (i < n && j < n) { const a = j * (n + 1) + i, b = a + n + 1; x.push(a, b, a + 1, a + 1, b, b + 1); } }
    const vb = gl.createBuffer(), ib = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(x), gl.STATIC_DRAW);
    return this.grids[n] = { vb, ib, count: x.length, per: (n + 1) ** 2 };
  }
  add(h) {
    const gl = this.gl; if (!h.deep || Math.max(h.img.naturalWidth, h.img.naturalHeight) > gl.getParameter(gl.MAX_TEXTURE_SIZE)) return;
    const tx = gl.createTexture(), db = gl.createBuffer(); gl.bindTexture(gl.TEXTURE_2D, tx); try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, h.img); } catch { gl.deleteTexture(tx); return; }
    for (const [k, v] of [['MIN_FILTER', 'LINEAR'], ['MAG_FILTER', 'LINEAR'], ['WRAP_S', 'CLAMP_TO_EDGE'], ['WRAP_T', 'CLAMP_TO_EDGE']]) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl[v]);
    gl.bindBuffer(gl.ARRAY_BUFFER, db); gl.bufferData(gl.ARRAY_BUFFER, Uint8Array.from(atob(h.deep), c => c.charCodeAt(0)), gl.STATIC_DRAW); h.gl = { tx, db, W: h.img.naturalWidth, H: h.img.naturalHeight };
  }
  drop(h) { this.gl.deleteTexture(h.gl.tx); this.gl.deleteBuffer(h.gl.db); h.gl = null; }      // only the one on show stays on the graphics card
  draw(S, h, use, pose, yaw, pitch, rest) {
    const gl = this.gl, u = this.u, G = this.grid(h.grid), cv = this.cv; if (cv.width !== h.w || cv.height !== h.h) { cv.width = h.w; cv.height = h.h; gl.viewport(0, 0, h.w, h.h); }
    gl.clear(gl.COLOR_BUFFER_BIT); gl.bindTexture(gl.TEXTURE_2D, h.gl.tx); gl.uniform4f(u.box, h.x, h.y, h.w, h.h); gl.uniform2f(u.full, S.W, S.H); gl.uniform3f(u.at, ...h.at); gl.uniform1f(u.reach, h.reach);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, G.ib); gl.bindBuffer(gl.ARRAY_BUFFER, G.vb); gl.vertexAttribPointer(this.a[0], 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, h.gl.db);
    for (const [f, w] of use) {
      const [y, p] = pose(f); gl.uniformMatrix3fv(u.m, false, swing(yaw, pitch - p, -y)); gl.uniform4f(u.cell, f % h.cols * h.w / h.gl.W, Math.floor(f / h.cols) * h.h / h.gl.H, h.w / h.gl.W, h.h / h.gl.H); gl.uniform1f(u.w, w);
      gl.vertexAttribPointer(this.a[1], 1, gl.UNSIGNED_BYTE, true, 0, Math.min(f, rest) * G.per); gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.colorMask(false, false, false, false); gl.depthFunc(gl.LESS); gl.drawElements(gl.TRIANGLES, G.count, gl.UNSIGNED_SHORT, 0);      // nearest parts first, so a beak hides the hood behind it
      gl.colorMask(true, true, true, true); gl.depthFunc(gl.EQUAL); gl.drawElements(gl.TRIANGLES, G.count, gl.UNSIGNED_SHORT, 0);
    }
    return cv;
  }
}
function swing(a, b, c) {                                 // turn by c, tip by b, turn by a, in degrees; columns first
  const r = Math.PI / 180, A = Math.cos(a * r), B = Math.sin(a * r), C = Math.cos(b * r), D = Math.sin(b * r), E = Math.cos(c * r), F = Math.sin(c * r);
  return [A * E - B * C * F, B * E + A * C * F, D * F, -A * F - B * C * E, -B * F + A * C * E, D * E, B * D, -A * D, C];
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
