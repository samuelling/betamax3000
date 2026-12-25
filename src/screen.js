// How large the picture is, and which way up. An iPhone lets no page turn its screen, and most of them are locked upright; there the page lies down on its side
// by itself (phone.js) and you turn the phone. So whoever needs the size of the picture, or the place of a finger on it, asks here and not the window.
export const view = { w: innerWidth, h: innerHeight, side: false };
export function fit(side = view.side) { view.side = side; view.w = side ? innerHeight : innerWidth; view.h = side ? innerWidth : innerHeight; return view }
/** where on the picture a finger or the mouse is */
export const at = e => view.side ? [e.clientY, view.h - e.clientX] : [e.clientX, e.clientY];
/** where on the picture an element is */
export const rect = n => { const r = n.getBoundingClientRect(); return view.side ? { left: r.top, top: view.h - r.right, width: r.height, height: r.width } : r };
