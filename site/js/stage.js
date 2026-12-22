// Puts a mascot in its scene. A finished picture shows at once; the moving version loads behind it and takes over.
import { Guard } from './guard.js';
export function stage(root, who, { eager = false } = {}) {
  root.innerHTML = `<img class="still" src="art/${who}-still.webp" alt="" width="2200" height="1100" ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async"><img class="plate" alt=""><canvas aria-hidden="true"></canvas>`;
  const guard = new Guard(root, 'art/'), plate = root.querySelector('.plate'); let ready = null;
  guard.ready = () => ready ||= (async () => {
    plate.src = `art/${who}.webp`; await Promise.all([plate.decode(), guard.load(who)]); await guard.show(who);
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); root.classList.add('live');
  })().catch(() => { ready = null; });                    // no connection: the still picture stays
  return guard;
}
