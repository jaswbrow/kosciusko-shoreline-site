/* The page's one living moment: open water moves and the pontoon rocks on the hero model.
   Progressive enhancement over a plain <img>. Falls back to the still image when WebGL2 is missing,
   when the visitor prefers reduced motion, or when they press pause. Assets come from site-src/hero/render.py. */
(() => {
  'use strict';
  const root = document.querySelector('.hero-model');
  const img = root && root.querySelector('img');
  const btn = document.querySelector('.motion-toggle');
  if (!img || !btn) return;

  // Printed by render.py: where the boat crop sits (x, y, w, h as fractions) and the pixel-to-water-plane matrix.
  const GEO = {"boat": [0.46467, 0.55167, 0.18667, 0.20833], "plane": [-6.87002, -4.38998, -0.0, -6.86044, 10.73758, -0.22226, 7.30019, -3.85123, -0.38669]};

  const VERT = `#version 300 es
  in vec2 p; out vec2 uv;
  void main() { uv = vec2(p.x * .5 + .5, .5 - p.y * .5); gl_Position = vec4(p, 0., 1.); }`;

  const FRAG = `#version 300 es
  precision highp float;
  in vec2 uv; out vec4 color;
  uniform sampler2D base, boat, water;
  uniform mat3 plane; uniform vec4 box; uniform float t, aspect;

  vec2 slope(vec2 p) {            // gradient of a few crossing waves rolling in toward the seawall
    vec2 g = vec2(0.);
    g += vec2( 2.6, .9) * .30 * cos(dot(p, vec2( 2.6, .9)) + t * 1.1);
    g += vec2( 3.7,-2.3) * .15 * cos(dot(p, vec2( 3.7,-2.3)) + t * 1.5 + 1.);
    g += vec2( 6.1, 4.2) * .07 * cos(dot(p, vec2( 6.1, 4.2)) + t * 2.2 + 2.);
    g += vec2(10.3,-6.7) * .035 * cos(dot(p, vec2(10.3,-6.7)) + t * 3.1);
    return g;
  }
  float hash(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); }
  float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(hash(i), hash(i + vec2(1., 0.)), f.x), mix(hash(i + vec2(0., 1.)), hash(i + vec2(1., 1.)), f.x), f.y);
  }
  void main() {
    vec4 c = texture(base, uv);
    float w = texture(water, uv).r;
    if (w > .02) {
      vec3 q = plane * vec3(uv, 1.);
      vec2 s = slope(q.xy / q.z);
      vec2 d = uv + s * vec2(.0022, .0030);
      if (texture(water, d).r > .6) c = mix(c, texture(base, d), w);
      float facing = dot(s, normalize(vec2(-.80, -.42)));      // same direction as the key light
      vec3 lit = c.rgb * (1. + .13 * facing);
      vec2 r = q.xy / q.z;                                      // sun glints: small, brief, only on faces turned to the light
      float chop = noise(r * vec2(9., 15.) + vec2(t * .9, -t * .5)) * noise(r * vec2(17., 8.) - vec2(t * .6, t * .8));
      lit += vec3(.80, .86, .84) * .55 * smoothstep(.42, .66, chop) * smoothstep(.1, .8, facing);
      c.rgb = mix(c.rgb, min(lit, vec3(c.a)), w);
    }
    // the boat: a slow heave and a slight roll, on its own layer
    vec2 b = uv - box.xy - box.zw * .5;
    b.y -= (.0042 * sin(t * 1.1 + .6) + .0014 * sin(t * 1.9));
    float a = .017 * sin(t * .85);
    b.x *= aspect;
    b = mat2(cos(a), -sin(a), sin(a), cos(a)) * b;
    b.x /= aspect;
    vec2 buv = b / box.zw + .5;
    if (all(greaterThan(buv, vec2(0.))) && all(lessThan(buv, vec2(1.)))) {
      vec4 k = texture(boat, buv);
      c = k + c * (1. - k.a);
    }
    color = c;
  }`;

  const load = (name) => new Promise((ok, bad) => {
    const i = new Image(); i.onload = () => ok(i); i.onerror = bad;
    i.src = img.src.replace('hero-lakehouse', name);
  });

  const canvas = document.createElement('canvas');
  canvas.setAttribute('aria-hidden', 'true');
  let gl, U, frame = 0, visible = true, clock = 0, last = 0;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  let playing = !calm.matches;

  function size() {
    const r = Math.min(devicePixelRatio || 1, 2);
    const w = Math.min(img.naturalWidth, Math.round(img.clientWidth * r));
    const h = Math.round(w * img.naturalHeight / img.naturalWidth);
    if (w && (canvas.width !== w || canvas.height !== h)) { canvas.width = w; canvas.height = h; }
  }
  function draw(now) {
    frame = 0;
    if (!playing || !visible || document.hidden) return;
    if (now - last > 30) {                         // about 30 frames a second is plenty for calm water
      clock += Math.min(now - last, 100) / 1000;
      last = now;
      size();
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform1f(U('t'), clock);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      root.classList.add('live');
    }
    frame = requestAnimationFrame(draw);
  }
  const wake = () => { if (gl && !frame) { last = performance.now() - 40; frame = requestAnimationFrame(draw); } };
  const label = () => {
    btn.textContent = playing ? 'Pause motion' : 'Play motion';
  };

  async function start() {
    if (gl) return wake();
    const g = canvas.getContext('webgl2', { premultipliedAlpha: true, antialias: false });
    if (!g) { btn.hidden = true; return; }
    const [boat, behind, water] = await Promise.all(['hero-boat', 'hero-behind', 'hero-water'].map(load));
    await img.decode();

    // The still image, with the boat lifted out
    const W = img.naturalWidth, H = img.naturalHeight, [bx, by, bw, bh] = GEO.boat;
    const base = document.createElement('canvas'); base.width = W; base.height = H;
    const x = base.getContext('2d');
    x.drawImage(img, 0, 0);
    x.clearRect(Math.round(bx * W), Math.round(by * H), behind.naturalWidth, behind.naturalHeight);
    x.drawImage(behind, Math.round(bx * W), Math.round(by * H));

    const prog = g.createProgram();
    [[g.VERTEX_SHADER, VERT], [g.FRAGMENT_SHADER, FRAG]].forEach(([type, src]) => {
      const s = g.createShader(type); g.shaderSource(s, src); g.compileShader(s); g.attachShader(prog, s);
    });
    g.linkProgram(prog);
    if (!g.getProgramParameter(prog, g.LINK_STATUS)) { btn.hidden = true; return; }
    g.useProgram(prog);
    U = (n) => g.getUniformLocation(prog, n);
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
    g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), g.STATIC_DRAW);
    const loc = g.getAttribLocation(prog, 'p');
    g.enableVertexAttribArray(loc); g.vertexAttribPointer(loc, 2, g.FLOAT, false, 0, 0);
    g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    [['base', base], ['boat', boat], ['water', water]].forEach(([name, src], i) => {
      g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture());
      g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, src);
      g.generateMipmap(g.TEXTURE_2D);
      g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR);
      g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE);
      g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE);
      g.uniform1i(U(name), i);
    });
    g.uniformMatrix3fv(U('plane'), false, GEO.plane);
    g.uniform4fv(U('box'), GEO.boat);
    g.uniform1f(U('aspect'), W / H);
    canvas.addEventListener('webglcontextlost', () => { root.classList.remove('live'); gl = null; playing = false; btn.hidden = true; });
    root.append(canvas);
    gl = g;
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) wake(); }).observe(root);
    document.addEventListener('visibilitychange', wake);
    wake();
  }
  const go = () => start().catch(() => { btn.hidden = true; });

  btn.hidden = false; label();
  btn.addEventListener('click', () => { playing = !playing; label(); if (playing) go(); });
  calm.addEventListener('change', () => { playing = !calm.matches; label(); if (playing) go(); });
  if (playing) { if (document.readyState === 'complete') go(); else addEventListener('load', go); }
})();
