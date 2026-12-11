function randomSequence(seed) {
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}

function makeTexture(THREE, size, anisotropy, paint) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  paint(canvas.getContext("2d"), size);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.anisotropy = anisotropy;
  return texture;
}

function paintOak(context, size) {
  const random = randomSequence(2753);
  const rowHeight = size / 16;
  const plankWidth = size / 2;
  for (let row = 0; row < 16; row += 1) {
    const y = row * rowHeight;
    const offset = Math.floor(random() * plankWidth);
    for (let plank = 0; plank < 2; plank += 1) {
      const grain = randomSequence(row * 8191 + plank * 1733 + 13);
      const tone = Math.round((grain() - 0.5) * 23);
      const x = offset + plank * plankWidth;
      for (const left of [x, x - size]) {
        const strokes = randomSequence(row * 19391 + plank * 73 + 5903);
        context.fillStyle = `rgb(${171 + tone} ${137 + tone} ${101 + tone})`;
        context.fillRect(left, y, plankWidth, rowHeight);
        const wash = context.createLinearGradient(0, y, 0, y + rowHeight);
        wash.addColorStop(0, "rgba(95,65,42,0.12)");
        wash.addColorStop(0.47, "rgba(251,221,169,0.15)");
        wash.addColorStop(1, "rgba(104,74,51,0.09)");
        context.fillStyle = wash;
        context.fillRect(left, y, plankWidth, rowHeight);
        context.save();
        context.beginPath();
        context.rect(left, y, plankWidth, rowHeight);
        context.clip();
        for (let line = 0; line < 48; line += 1) {
          const height = y + 2 + strokes() * (rowHeight - 4);
          const shift = (strokes() - 0.5) * 9;
          context.strokeStyle = line % 3 === 0 ? "rgba(255,229,183,0.15)" : "rgba(82,56,37,0.15)";
          context.lineWidth = 0.4 + strokes() * 1.1;
          context.beginPath();
          context.moveTo(left, height);
          context.bezierCurveTo(left + 160, height + shift, left + 334, height - shift, left + plankWidth, height + shift / 2);
          context.stroke();
        }
        context.restore();
        context.fillStyle = "rgba(70,47,32,0.32)";
        context.fillRect(left, y, 1.8, rowHeight);
      }
    }
    context.fillStyle = "rgba(68,48,35,0.38)";
    context.fillRect(0, y, size, 1.4);
    context.fillStyle = "rgba(255,225,175,0.26)";
    context.fillRect(0, y + 1.4, size, 1);
  }
}

function paintPlaster(context, size) {
  const random = randomSequence(7319);
  const noise = [[5, 18], [13, 8]].map(([grid, amplitude]) => ({
    grid, amplitude, samples: Array.from({ length: grid * grid }, random),
  }));
  const pixels = context.createImageData(size, size);
  function sample({ grid, samples }, x, y) {
    const gx = x * grid / size;
    const gy = y * grid / size;
    const x0 = Math.floor(gx);
    const y0 = Math.floor(gy);
    const tx = gx - x0;
    const ty = gy - y0;
    const sx = tx * tx * (3 - 2 * tx);
    const sy = ty * ty * (3 - 2 * ty);
    const x1 = (x0 + 1) % grid;
    const y1 = (y0 + 1) % grid;
    const top = samples[y0 * grid + x0] * (1 - sx) + samples[y0 * grid + x1] * sx;
    const bottom = samples[y1 * grid + x0] * (1 - sx) + samples[y1 * grid + x1] * sx;
    return top * (1 - sy) + bottom * sy;
  }
  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      let grey = 239 + (random() - 0.5) * 15;
      for (const layer of noise) grey += (sample(layer, x, y) - 0.5) * layer.amplitude;
      const index = 4 * (x + y * size);
      pixels.data[index] = pixels.data[index + 1] = pixels.data[index + 2] = grey;
      pixels.data[index + 3] = 255;
    }
  }
  context.putImageData(pixels, 0, 0);
}

export function createInteriorMaterials(THREE, renderer, bounds) {
  const anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const oak = makeTexture(THREE, 1024, anisotropy, paintOak);
  const plaster = makeTexture(THREE, 256, anisotropy, paintPlaster);
  oak.repeat.set((bounds.maxX - bounds.minX) / 3.84, (bounds.maxZ - bounds.minZ) / 3.84);
  return {
    floor: new THREE.MeshStandardMaterial({ map: oak, roughness: 0.79 }),
    wall: new THREE.MeshStandardMaterial({ color: 0xece3d2, map: plaster, bumpMap: plaster, bumpScale: 0.011, roughness: 0.96 }),
    ceiling: new THREE.MeshStandardMaterial({
      color: 0xf5eee2, map: plaster, roughness: 0.98, emissive: 0xe9dfcf, emissiveIntensity: 0.23,
    }),
  };
}

export function mapPlasterUV(geometry, x, y, z) {
  const { position, normal, uv } = geometry.attributes;
  const tileSize = 1.65;
  for (let i = 0; i < position.count; i += 1) {
    const axisX = Math.abs(normal.getX(i)) > 0.5;
    const axisY = Math.abs(normal.getY(i)) > 0.5;
    const u = axisX ? position.getZ(i) + z : position.getX(i) + x;
    const v = axisY ? position.getZ(i) + z : position.getY(i) + y;
    uv.setXY(i, u / tileSize, v / tileSize);
  }
}

function instancedFixtures(THREE, scene, geometry, material, placements) {
  const mesh = new THREE.InstancedMesh(geometry, material, placements.length);
  const transform = new THREE.Object3D();
  for (const [index, [x, y, z, width, height, depth, yaw = 0]] of placements.entries()) {
    transform.position.set(x, y, z);
    transform.rotation.y = yaw;
    transform.scale.set(width, height, depth);
    transform.updateMatrix();
    mesh.setMatrixAt(index, transform.matrix);
  }
  mesh.computeBoundingSphere();
  scene.add(mesh);
}

export function addOfficeCeiling(THREE, scene, { bounds, wallHeight }, material) {
  const width = bounds.maxX - bounds.minX;
  const depth = bounds.maxZ - bounds.minZ;
  const x = (bounds.minX + bounds.maxX) / 2;
  const z = (bounds.minZ + bounds.maxZ) / 2;
  const geometry = new THREE.PlaneGeometry(width, depth);
  geometry.rotateX(Math.PI / 2);
  mapPlasterUV(geometry, x, wallHeight, z);
  const ceiling = new THREE.Mesh(geometry, material);
  ceiling.position.set(x, wallHeight, z);
  scene.add(ceiling);

  const rail = new THREE.MeshStandardMaterial({ color: 0x363d36, roughness: 0.58, metalness: 0.28 });
  const shade = new THREE.MeshStandardMaterial({ color: 0x546356, roughness: 0.62, metalness: 0.12 });
  const diffuser = new THREE.MeshStandardMaterial({ color: 0xffebce, emissive: 0xffce92, emissiveIntensity: 1.35, roughness: 0.42 });
  const bars = [
    [0, 17.1, 3.8, 0], [5.1, 16.1, 2.8, 0],
    [0, 10.5, 2.9, Math.PI / 2], [0, 3.7, 2.9, Math.PI / 2], [0, -3.5, 2.9, Math.PI / 2],
    [-9, 10, 4.1, 0], [-9, 4.3, 4.1, 0], [9, 10, 4.1, 0], [9, 4.3, 4.1, 0],
    [-8, -5.1, 2.9, 0], [8, -5.1, 3.4, 0],
  ];
  const box = new THREE.BoxGeometry();
  instancedFixtures(THREE, scene, box, rail, bars.map(([px, pz, length, yaw]) =>
    [px, wallHeight - 0.08, pz, length, 0.12, 0.18, yaw]));
  instancedFixtures(THREE, scene, box, diffuser, bars.map(([px, pz, length, yaw]) =>
    [px, wallHeight - 0.148, pz, length - 0.10, 0.025, 0.122, yaw]));

  const pendants = [[-1.5, -15], [0, -15], [1.5, -15], [-10.6, -20.9], [-7.8, -20.9]];
  const mount = new THREE.CylinderGeometry(0.10, 0.10, 0.055, 16);
  const cord = new THREE.CylinderGeometry(0.016, 0.016, 0.48, 8);
  const cone = new THREE.CylinderGeometry(0.19, 0.36, 0.26, 28);
  const globe = new THREE.SphereGeometry(0.31, 24, 12);
  instancedFixtures(THREE, scene, mount, rail, pendants.map(([px, pz]) => [px, wallHeight - 0.024, pz, 1, 1, 1]));
  instancedFixtures(THREE, scene, cord, rail, pendants.map(([px, pz]) => [px, wallHeight - 0.29, pz, 1, 1, 1]));
  instancedFixtures(THREE, scene, cone, shade, pendants.map(([px, pz]) => [px, wallHeight - 0.63, pz, 1, 1, 1]));
  instancedFixtures(THREE, scene, globe, diffuser, pendants.map(([px, pz]) => [px, wallHeight - 0.768, pz, 1, 0.28, 1]));
}
