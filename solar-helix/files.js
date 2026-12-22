// One way to reach the page's own files: from beside the page, or from inside it in the single-file build.
const packed = globalThis.HELIX_FILES;
export const blob = async name => {
  if (packed) { const [type, b64] = packed[name], s = atob(b64), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return new Blob([a], { type }); }
  const r = await fetch('./' + name); if (!r.ok) throw new Error(name + ' ' + r.status); return r.blob();
};
export const url = name => packed ? `data:${packed[name][0]};base64,${packed[name][1]}` : './' + name;
export const single = !!packed;
