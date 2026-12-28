// Names pinned to places in a scene, in the style of the "note" card: a thin line grows from the place to small white text with a soft halo.
// const L = await names(THREE, [{ text, at: [x, y, z], dx, dy, side, size, t }]); scene.add(L.group); text may hold line breaks; side 'l' = text left of the line's end, 'c' = centred above or below it.
// in update(), or the first sub-frame uses the previous projection and the names ghost: c.aspect = W / H; c.updateProjectionMatrix(); c.updateMatrixWorld(); L.set(c, time)
export async function names(THREE, list, gain = 3, font = '/tex/BeVietnamPro-ExtraBold.ttf') {
  const f = new FontFace('BVPx', 'url(' + font + ')'); await f.load(); document.fonts.add(f);
  const group = new THREE.Group(), geo = new THREE.PlaneGeometry(1, 1), mat = (map, op = 1) => new THREE.MeshBasicMaterial({ map, color: new THREE.Color(gain, gain, gain), transparent: true, opacity: op, depthTest: false, depthWrite: false, fog: false });
  const it = list.map(o => {
    const c = document.createElement('canvas'), g = c.getContext('2d'); const rows = o.text.split('\n'); c.width = 1400; c.height = 320 + (rows.length - 1) * 180; g.font = '150px BVPx'; const w = Math.max(...rows.map(r => g.measureText(r).width)); c.width = Math.ceil(w + 160); g.font = '150px BVPx'; g.textBaseline = 'middle';
    g.textAlign = o.side === 'c' ? 'center' : o.side === 'l' ? 'right' : 'left'; const tx = o.side === 'c' ? c.width / 2 : o.side === 'l' ? c.width - 80 : 80, put = () => rows.forEach((r, j) => g.fillText(r, tx, 165 + j * 180));
    g.shadowColor = 'rgba(0,0,0,.75)'; g.shadowBlur = 46; g.fillStyle = '#fff'; put(); g.shadowBlur = 14; put(); g.shadowBlur = 0; put();
    const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; const txt = new THREE.Mesh(geo, mat(map)), line = new THREE.Mesh(geo, mat(null)), dot = new THREE.Mesh(new THREE.CircleGeometry(.5, 40), mat(null)); for (const m of [line, dot, txt]) { m.renderOrder = 99; m.frustumCulled = false; group.add(m); }
    return { ...o, txt, line, dot, ar: c.width / c.height, pad: 80 / c.height, tall: c.height / 320 };
  });
  const v = new THREE.Vector3(), a = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), sm = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
  return { group, set(cam, t) {
    cam.matrixWorld.extractBasis(X, Y, Z); const ty = Math.tan(cam.fov * Math.PI / 360) / cam.zoom, tx = ty * cam.aspect, at = (nx, ny) => a.copy(cam.position).addScaledVector(Z, -1).addScaledVector(X, nx * tx).addScaledVector(Y, ny * ty).clone();
    for (const o of it) {
      const p = sm((t - o.t) / .4), q = sm((t - o.t - .22) / .3); v.set(...o.at).project(cam); const e = [v.x + (o.dx ?? .1) * p, v.y + (o.dy ?? .2) * p], A = at(v.x, v.y), B = at(e[0], e[1]), d = B.clone().sub(A), L = d.length() + 1e-6, size = (o.size ?? .062) * ty * 2, thin = ty * 2 * .0026;
      for (const m of [o.txt, o.line, o.dot]) { m.quaternion.copy(cam.quaternion); m.visible = t > o.t; } const ang = Math.atan2(d.dot(Y), d.dot(X));
      o.line.position.copy(A).add(B).multiplyScalar(.5); o.line.rotateZ(ang); o.line.scale.set(L, thin, 1); o.line.material.opacity = .9 * p; o.dot.position.copy(A); o.dot.scale.setScalar(thin * 5.5 * p + 1e-6); o.dot.material.opacity = p;
      const side = o.side === 'l' ? -1 : 1, h = size * 2.13 * o.tall; o.txt.scale.set(h * o.ar, h, 1); o.txt.position.copy(B); o.txt.material.opacity = q;
      if (o.side === 'c') o.txt.position.addScaledVector(Y, Math.sign(o.dy) * (h / 2 - size * .45)); else o.txt.position.addScaledVector(X, side * (h * o.ar / 2 - h * o.pad + size * .22));
    } } };
}
