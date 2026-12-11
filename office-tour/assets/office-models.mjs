const LOAD_RADIUS = 13;
const CONCURRENT_LOADS = 3;

export function createOfficeModelLoader(THREE, scene, canvas) {
  const models = new Map();
  const loaded = [];
  const unavailable = [];
  let loader;
  let player;
  let loading = 0;
  let placed = 0;

  function add(name, position, dimensions, yaw, drawFallback) {
    const first = scene.children.length;
    drawFallback();
    const item = { position, dimensions, yaw, fallback: scene.children.slice(first) };
    if (!models.has(name)) models.set(name, { name, placements: [], status: "pending" });
    models.get(name).placements.push(item);
  }

  function update(position) {
    if (player && Math.hypot(player.x - position.x, player.z - position.z) < 0.75) return;
    player = { ...position };
    pump();
  }

  function pump() {
    if (loading >= CONCURRENT_LOADS) return;
    const nearby = [];
    for (const model of models.values()) {
      if (model.status !== "pending") continue;
      const distance = Math.min(...model.placements.map(({ position: [x, , z] }) =>
        Math.hypot(player.x - x, player.z - z)));
      if (distance <= LOAD_RADIUS) nearby.push({ model, distance });
    }
    nearby.sort((a, b) => a.distance - b.distance);
    for (const { model } of nearby.slice(0, CONCURRENT_LOADS - loading)) load(model);
  }

  async function load(model) {
    model.status = "loading";
    loading += 1;
    try {
      loader ??= import("three/addons/loaders/GLTFLoader.js").then(({ GLTFLoader }) => new GLTFLoader());
      const url = new URL(`./models/${model.name}.glb`, import.meta.url);
      const { scene: template } = await (await loader).loadAsync(url.href);
      const bounds = new THREE.Box3().setFromObject(template);
      const size = bounds.getSize(new THREE.Vector3());
      if (![size.x, size.y, size.z].every((dimension) => Number.isFinite(dimension) && dimension > 0)) {
        throw new Error("Model has invalid bounds");
      }
      const origin = bounds.getCenter(new THREE.Vector3());
      origin.y = bounds.min.y;
      template.position.sub(origin);
      template.traverse((node) => {
        if (node.isMesh) {
          node.castShadow = true;
          node.receiveShadow = true;
        }
      });
      // Clones share the model's geometry and materials. Each placement only supplies its transform.
      for (const { position, dimensions, yaw, fallback } of model.placements) {
        const instance = new THREE.Group();
        instance.name = model.name;
        instance.position.set(...position);
        instance.scale.set(dimensions[0] / size.x, dimensions[1] / size.y, dimensions[2] / size.z);
        instance.rotation.y = yaw;
        instance.add(template.clone(true));
        scene.add(instance);
        for (const object of fallback) {
          scene.remove(object);
          object.traverse((node) => node.geometry?.dispose());
        }
      }
      model.status = "loaded";
      loaded.push(model.name);
      placed += model.placements.length;
      canvas.dataset.officeModels = loaded.join(" ");
      canvas.dataset.officeModelPlacements = String(placed);
    } catch (error) {
      model.status = "unavailable";
      unavailable.push(model.name);
      canvas.dataset.officeModelFallbacks = unavailable.join(" ");
      console.warn(`MMC OFFICE TOUR could not load ${model.name}`, error);
    } finally {
      loading -= 1;
      pump();
    }
  }

  return { add, update };
}
