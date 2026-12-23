// Speaks every line ahead of time by walking through the chapters without a browser.
import { CH } from './chapters.mjs'; import { prepare, clipOf } from './say.mjs'; const L = []; let n = 0;
const K = new Proxy({}, { get: () => async () => ({ x: 0, y: 0, w: 0, h: 0 }) }); for (const c of Object.values(CH)) await c.run(K, async (t, f, o = {}) => { L.push([t, o]); });
await prepare(L); for (const [t, o] of L) n += clipOf(t, o).dur + (o.gap ?? 420) / 1000; console.log(L.length, 'lines,', (n / 60).toFixed(1), 'minutes');
