// The pictures for what you do with your hands. On a phone they come at half the size, and as soon as the graphics card has one the rest of the machine lets go of it.
import * as T from 'three'; import { S } from '../state.js'; import { grab } from '../util.js';
const L = [], O = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
export async function pic(n, srgb, o = {}) {
  let im = await grab(`a/h/${n}.webp`, r => r.blob()).then(b => createImageBitmap(b, O)); if (S.phone && im.width > 256) { const q = await createImageBitmap(im, { ...O, resizeWidth: im.width >> 1, resizeHeight: Math.max(1, im.height >> 1), resizeQuality: 'high' }).catch(() => null); if (q) { im.close(); im = q } }
  const t = new T.Texture(im); t.flipY = false; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.clamp ? T.ClampToEdgeWrapping : T.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true; t.onUpdate = () => { t.onUpdate = null; im.close() }; L.push(t); return t;
}
/** over to the graphics card, one after the other, before anybody looks at them */
export async function upload(r) { for (const t of L.splice(0)) { if (t.onUpdate) r.initTexture(t); await new Promise(f => setTimeout(f, 24)) } }
