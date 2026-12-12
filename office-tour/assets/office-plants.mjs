export function addDecorativePlants(THREE, scene, placements, colliders) {
  const vector = (x, y, z) => new THREE.Vector3(x, y, z);
  const ceramic = new THREE.MeshStandardMaterial({ roughness: 0.84 });
  const foliage = new THREE.MeshStandardMaterial({ roughness: 0.78, side: THREE.DoubleSide });
  const stripedFoliage = new THREE.MeshStandardMaterial({
    roughness: 0.76, side: THREE.DoubleSide, vertexColors: true,
  });
  const pot = new THREE.LatheGeometry([
    [0, 0], [0.72, 0], [0.8, 0.08], [0.94, 0.85], [1, 0.89],
    [1, 1], [0.87, 1], [0.83, 0.87], [0, 0.87],
  ].map(([x, y]) => new THREE.Vector2(x, y)), 22);
  const cylinder = new THREE.CylinderGeometry(1, 1, 1, 12);
  const stemGeometry = new THREE.CylinderGeometry(1, 0.92, 1, 6);
  const parts = {
    pot: { geometry: pot, material: ceramic },
    soil: { geometry: cylinder, material: ceramic },
    stand: { geometry: cylinder, material: ceramic },
    stem: { geometry: stemGeometry, material: ceramic },
    monstera: { geometry: monsteraLeaf(THREE), material: foliage },
    snake: { geometry: snakeLeaf(THREE), material: stripedFoliage },
    kentia: { geometry: kentiaLeaf(THREE), material: foliage },
    pothos: { geometry: pothosLeaf(THREE), material: foliage },
  };

  const plants = {
    monstera: { radius: 0.32, height: 0.41, color: 0xc6ac90, grow: growMonstera },
    snake: { radius: 0.24, height: 0.37, color: 0x9c775d, grow: growSnake },
    kentia: { radius: 0.37, height: 0.49, color: 0xccb69f, grow: growKentia },
    pothos: { radius: 0.24, height: 0.29, color: 0xb08466, stand: 0.46, grow: growPothos },
  };
  const up = vector(0, 1, 0);
  const root = new THREE.Matrix4();
  const local = new THREE.Matrix4();
  const basis = new THREE.Matrix4();
  const rotation = new THREE.Quaternion();
  const identity = new THREE.Quaternion();
  const batches = new Map();

  for (const { kind, x, z, scale } of placements) {
    const { radius, height, color, stand = 0, grow } = plants[kind];
    root.compose(vector(x, 0, z), rotation.setFromAxisAngle(up, x * 0.45 + z * 0.2), vector(scale, scale, scale));
    if (stand) {
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
        add("stand", vector(sx * 0.14, stand / 2, sz * 0.14), vector(0.023, stand, 0.023), 0x77604a);
      }
      add("stand", vector(0, stand, 0), vector(radius, 0.045, radius), 0x77604a);
    }
    add("pot", vector(0, stand, 0), vector(radius, height, radius), color);
    const base = stand + height * 0.94;
    add("soil", vector(0, base - 0.02, 0), vector(radius * 0.85, 0.04, radius * 0.85), 0x514432);
    grow(leaf, stem, base, vector);
    const diameter = 2 * radius * scale;
    colliders.push({ x, z, width: diameter, depth: diameter });
  }

  // Repeated pots, stems, and foliage share geometry and draw calls across rooms.
  for (const [kind, instances] of batches) {
    const { geometry, material } = parts[kind];
    const mesh = new THREE.InstancedMesh(geometry, material, instances.length);
    const color = new THREE.Color();
    for (const [index, instance] of instances.entries()) {
      mesh.setMatrixAt(index, instance.matrix);
      mesh.setColorAt(index, color.setHex(instance.tint));
    }
    mesh.castShadow = kind !== "soil" && kind !== "stem";
    mesh.receiveShadow = true;
    scene.add(mesh);
  }

  function add(kind, position, scale, tint, orientation = identity) {
    if (!batches.has(kind)) batches.set(kind, []);
    local.compose(position, orientation, scale);
    batches.get(kind).push({ matrix: new THREE.Matrix4().multiplyMatrices(root, local), tint });
  }

  function stem(start, end, radius, tint = 0x65783c) {
    const axis = end.clone().sub(start);
    const center = start.clone().addScaledVector(axis, 0.5);
    const length = axis.length();
    add("stem", center, vector(radius, length, radius), tint,
      rotation.setFromUnitVectors(up, axis.divideScalar(length)));
  }

  function leaf(kind, start, direction, width, length, tint, roll = 0) {
    const axis = direction.clone().normalize();
    const across = vector(axis.z, 0, -axis.x).normalize().applyAxisAngle(axis, roll);
    const normal = vector(0, 0, 0).crossVectors(across, axis);
    add(kind, start, vector(width, length, length), tint,
      rotation.setFromRotationMatrix(basis.makeBasis(across, axis, normal)));
  }
}

function growMonstera(leaf, stem, base, vector) {
  const greens = [0x356340, 0x3d7345, 0x517e45, 0x315f40];
  const inclines = [-0.08, 1.3, 0.72, 0.4];
  const rolls = [0.34, -0.15, -0.55, 0.08];
  for (let i = 0; i < 8; i += 1) {
    const angle = i * 2.4;
    const dx = Math.cos(angle);
    const dz = Math.sin(angle);
    const reach = 0.25 + (i % 3) * 0.07;
    const rise = 0.34 + (i % 4) * 0.15;
    const stalk = vector(dx * reach * 0.4, base + rise * 0.57, dz * reach * 0.4);
    const tip = vector(dx * reach, base + rise, dz * reach);
    stem(vector(0, base - 0.03, 0), stalk, 0.016);
    stem(stalk, tip, 0.011);
    leaf("monstera", tip, vector(dx, inclines[i % 4], dz),
      0.50 - (i % 3) * 0.045, 0.54 - (i % 3) * 0.035, greens[i % 4], rolls[i % 4]);
  }
}

function growSnake(leaf, _stem, base, vector) {
  for (let i = 0; i < 10; i += 1) {
    const angle = i * 2.4;
    const dx = Math.cos(angle);
    const dz = Math.sin(angle);
    const spread = 0.11 + (i % 4) * 0.12;
    leaf("snake", vector(dx * 0.09, base - 0.02, dz * 0.09), vector(dx * spread, 1, dz * spread),
      0.13 + (i % 3) * 0.02, 0.93 + (i % 4) * 0.14 - spread, 0xffffff);
  }
}

function growKentia(leaf, stem, base, vector) {
  stem(vector(0, base - 0.02, 0), vector(0.04, base + 0.81, 0), 0.037, 0x786841);
  const greens = [0x537d3b, 0x476d37, 0x678945];
  for (let i = 0; i < 10; i += 1) {
    const angle = i * 2.4;
    const dx = Math.cos(angle);
    const dz = Math.sin(angle);
    const reach = 0.66 + (i % 3) * 0.15;
    const rise = 0.26 + (i % 4) * 0.18;
    const crown = base + 0.81 - (i % 3) * 0.14;
    const at = (t) => vector(0.04 + dx * reach * t, crown + Math.sin(t * 2.38) * rise - t * 0.18, dz * reach * t);
    for (let step = 0; step < 9; step += 1) {
      stem(at(step / 9), at((step + 1) / 9), 0.011 - step * 0.0008);
    }
    for (let j = 1; j < 9; j += 1) {
      const t = j / 9;
      const length = Math.sin(t * Math.PI) * 0.27 + 0.07;
      for (const side of [-1, 1]) {
        leaf("kentia", at(t), vector(dx * 0.69 - dz * side, 0.05 - t * 0.46, dz * 0.69 + dx * side),
          0.063, length, greens[(i + j) % greens.length]);
      }
    }
  }
}

function growPothos(leaf, stem, base, vector) {
  const greens = [0x5b8241, 0x738e43, 0x456e3b, 0x859c50];
  for (let i = 0; i < 6; i += 1) {
    const angle = i * Math.PI / 3;
    const dx = Math.cos(angle);
    const dz = Math.sin(angle);
    const at = (t) => {
      const reach = Math.sin(t * 1.4) * 0.35;
      return vector(dx * reach, base + Math.sin(t * 2.9) * 0.24 - t * t * (0.33 + (i % 3) * 0.12), dz * reach);
    };
    for (let j = 1; j <= 5; j += 1) {
      const t = j / 5;
      const point = at(t);
      const side = j % 2 ? 0.85 : -0.85;
      stem(at((j - 1) / 5), point, 0.009);
      leaf("pothos", point, vector(dx - dz * side, 0.48 - t, dz + dx * side),
        0.19 - t * 0.055, 0.25 - t * 0.055, greens[(i + j) % greens.length]);
    }
  }
}

function monsteraLeaf(THREE) {
  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  const edge = [
    [0.14, 0.03], [0.36, 0.14], [0.50, 0.29], [0.23, 0.28], [0.46, 0.40],
    [0.47, 0.51], [0.25, 0.44], [0.42, 0.62], [0.38, 0.71], [0.18, 0.63],
    [0.29, 0.81], [0.21, 0.88], [0.10, 0.81], [0.12, 0.95], [0, 1],
  ];
  for (const [x, y] of edge) shape.lineTo(x, y);
  for (const [x, y] of edge.slice(0, -1).reverse()) shape.lineTo(-x, y);
  shape.closePath();
  for (const [x, y] of [[0.13, 0.35], [-0.13, 0.53], [0.095, 0.69], [-0.11, 0.22]]) {
    const cut = new THREE.Path();
    cut.absellipse(x, y, 0.033, 0.06, 0, Math.PI * 2, true);
    shape.holes.push(cut);
  }
  return leafSurface(THREE, shape, 0.21);
}

function kentiaLeaf(THREE) {
  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  shape.quadraticCurveTo(0.68, 0.40, 0, 1);
  shape.quadraticCurveTo(-0.82, 0.40, 0, 0);
  return leafSurface(THREE, shape, 0.22);
}

function pothosLeaf(THREE) {
  const shape = new THREE.Shape();
  shape.moveTo(0, 0.14);
  shape.bezierCurveTo(0.42, -0.25, 0.79, 0.24, 0.30, 0.67);
  shape.quadraticCurveTo(0.12, 0.84, 0, 1);
  shape.quadraticCurveTo(-0.12, 0.84, -0.30, 0.67);
  shape.bezierCurveTo(-0.79, 0.24, -0.42, -0.25, 0, 0.14);
  return leafSurface(THREE, shape, 0.17);
}

function leafSurface(THREE, shape, curl) {
  const geometry = new THREE.ShapeGeometry(shape, 5);
  const positions = geometry.attributes.position;
  for (let i = 0; i < positions.count; i += 1) {
    const x = positions.getX(i);
    const y = positions.getY(i);
    positions.setZ(i, curl * (y * y - 0.65 * Math.abs(x) * Math.sin(Math.PI * y)));
  }
  geometry.computeVertexNormals();
  return geometry;
}

function snakeLeaf(THREE) {
  const positions = [];
  const colors = [];
  const faces = [];
  const margin = new THREE.Color(0xb4ad60);
  const center = new THREE.Color();
  const sections = 12;
  for (let row = 0; row <= sections; row += 1) {
    const y = row / sections;
    const width = Math.max(0.005, Math.sin(Math.PI * (0.21 + 0.79 * y)) * 0.5);
    center.setHex(row % 2 ? 0x5c794a : 0x365b3e);
    for (const column of [-1, -0.78, 0, 0.78, 1]) {
      positions.push(column * width, y, y * y * 0.19 - Math.abs(column) * width * 0.10);
      const color = Math.abs(column) === 1 ? margin : center;
      colors.push(color.r, color.g, color.b);
    }
    if (row === sections) continue;
    for (let column = 0; column < 4; column += 1) {
      const a = row * 5 + column;
      faces.push(a, a + 1, a + 5, a + 1, a + 6, a + 5);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(faces);
  geometry.computeVertexNormals();
  return geometry;
}
