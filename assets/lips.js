// 점(Gaussian)으로 그린 입술. 장식용 그림이며 연구 결과가 아니다.
{
  const canvas = document.getElementById('lips'), ctx = canvas.getContext('2d');
  let seed = 7;
  const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const colors = ['#ff8fa3', '#f2607d', '#d93a5e', '#ffc2cd'];
  const dots = Array.from({length: 1900}, (_, i) => ({
    x: rand() * 2 - 1, v: (rand() + rand()) / 2, upper: i % 2 === 0,
    r: 2.5 + rand() * 6, color: colors[Math.floor(rand() * 4)], a: .3 + rand() * .55
  }));
  const draw = open => {
    const w = canvas.clientWidth, h = canvas.clientHeight, d = Math.min(devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w * d)) { canvas.width = w * d; canvas.height = h * d; }
    ctx.setTransform(d, 0, 0, d, 0, 0);
    ctx.clearRect(0, 0, w, h);
    for (const p of dots) {
      const arch = Math.sqrt(1 - p.x * p.x), gap = arch * open * .13;
      const bow = .27 * arch * (1 - .3 * Math.exp(-(p.x * p.x) / .012));
      const y = p.upper ? -gap - p.v * bow : gap + p.v * .36 * arch;
      ctx.globalAlpha = p.a;
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.ellipse(w * (.5 + p.x * .43), h * (.48 + y * .85), p.r * w / 520, p.r * w / 860, p.x * (p.upper ? .5 : -.5), 0, 7);
      ctx.fill();
    }
  };
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const tick = t => {
    draw(.5 + .28 * Math.sin(t / 520) + .17 * Math.sin(t / 210));
    if (!still.matches) requestAnimationFrame(tick);
  };
  draw(.6);
  if (!still.matches) requestAnimationFrame(tick);
  addEventListener('resize', () => draw(.6));
}
