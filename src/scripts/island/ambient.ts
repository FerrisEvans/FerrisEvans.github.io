import {
  AdditiveBlending, BufferGeometry, CapsuleGeometry, CircleGeometry, Color, DoubleSide,
  Float32BufferAttribute, InstancedMesh, MathUtils, Matrix4, MeshBasicMaterial,
  MeshStandardMaterial, Object3D, SphereGeometry, Vector3, type Scene,
} from 'three';

/** Small garden life that belongs to no hover target: butterflies by day,
 * fireflies at night, steam above the hot drinks and leaves drifting from the
 * trees. Every system is instanced (one draw call each), lives outside the
 * picked model, and disappears entirely under reduced motion. */
export function createAmbient(root: Object3D, scene: Scene) {
  const world = (name: string) => root.getObjectByName(name)?.getWorldPosition(new Vector3()) ?? null;
  // Deterministic jitter keeps the composition identical between visits.
  let seed = 7;
  const random = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const dummy = new Object3D(), matrix = new Matrix4(), flap = new Matrix4(), mirror = new Matrix4().makeScale(-1, 1, 1);
  const color = new Color(), previous = new Vector3(), velocity = new Vector3();
  dummy.rotation.order = 'YXZ';
  let reduced = true, dark = false, night = 0, day = 1;

  // Butterflies circle the flowers the friends tend: the host's pot, the
  // rabbit's nursery, the potting table and the fountain clearing.
  const homes = ['Dog_FlowerAnchor', 'Rabbit_WaterTargetAnchor', 'Plants_Sansevieria', 'Fountain_BasinAnchor']
    .map(world).filter((point): point is Vector3 => Boolean(point));
  const outline = [[0, .02], [.05, .095], [.12, .118], [.158, .066], [.12, .006], [.112, -.04], [.086, -.092], [.04, -.104], [.01, -.05], [0, -.02]];
  const positions = [0, 0, 0], shades = [.62, .58, .5], indices: number[] = [];
  outline.forEach(([x, z], i) => {
    positions.push(x * 1.25, 0, z * 1.25);
    // Darker wing roots and a pale rim read as pattern without a texture.
    const edge = Math.hypot(x, z) / .17; const tone = .68 + .32 * edge;
    shades.push(tone, tone * .97, tone * .9);
    if (i) indices.push(0, i, i + 1);
  });
  const wingGeometry = new BufferGeometry();
  wingGeometry.setAttribute('position', new Float32BufferAttribute(positions, 3));
  wingGeometry.setAttribute('color', new Float32BufferAttribute(shades, 3));
  wingGeometry.setIndex(indices); wingGeometry.computeVertexNormals();
  const butterflyCount = homes.length ? 5 : 0;
  const wings = new InstancedMesh(wingGeometry, new MeshStandardMaterial({ vertexColors: true, side: DoubleSide, roughness: .75 }), Math.max(1, butterflyCount * 2));
  wings.name = 'Ambient_ButterflyWings'; wings.frustumCulled = false;
  const bodyGeometry = new CapsuleGeometry(.014, .085, 3, 6).rotateX(Math.PI / 2);
  const bodies = new InstancedMesh(bodyGeometry, new MeshStandardMaterial({ color: '#3b302b', roughness: .8 }), Math.max(1, butterflyCount));
  bodies.name = 'Ambient_ButterflyBodies'; bodies.frustumCulled = false;
  const palette = ['#f2d27a', '#a9c9e8', '#f1a98f', '#fff4dc', '#c9b6e4'];
  const butterflies = Array.from({ length: butterflyCount }, (_, i) => {
    const tint = new Color(palette[i % palette.length]);
    wings.setColorAt(i * 2, tint); wings.setColorAt(i * 2 + 1, tint);
    return { home: homes[i % homes.length], rx: .55 + random() * .4, rz: .4 + random() * .35, speed: .32 + random() * .18,
      phase: random() * Math.PI * 2, lift: .35 + random() * .35, flutter: 15 + random() * 5, position: new Vector3() };
  });
  scene.add(wings, bodies);

  // Fireflies hover where the garden edges darken: hedges, bushes, tree feet.
  const glowMaterial = new MeshBasicMaterial({ color: '#ffe7a1', transparent: true, opacity: .95, blending: AdditiveBlending, depthWrite: false, toneMapped: false });
  const edges = [[-5.38, 2.88], [-3.52, 3.54], [4.9, 2.94], [5.85, -1.7], [-2.5, 3.85], [2.05, 3.97], [-5.55, 1.47],
    [5.6, 1.57], [-5.03, -3.95], [5.95, -1.15], [-4.45, .12], [1.5, 3.23]];
  const fireflies = Array.from({ length: 30 }, (_, i) => {
    const [x, y] = edges[i % edges.length];
    return { base: new Vector3(x + (random() - .5) * 1.1, .85 + random() * 1.1, -y + (random() - .5) * 1.1),
      phase: random() * 40, speed: .25 + random() * .35, blink: 1.6 + random() * 2.2 };
  });
  const glows = new InstancedMesh(new SphereGeometry(1, 8, 6), glowMaterial, fireflies.length);
  glows.name = 'Ambient_Fireflies'; glows.frustumCulled = false; scene.add(glows);

  // Steam: soft puffs above the tea on the picnic tray and the desk mug.
  const steamMaterial = new MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .26, depthWrite: false });
  const steamSources = ['Picnic_SteamAnchor', 'Desk_SteamAnchor'].map(world).filter((point): point is Vector3 => Boolean(point));
  const puffsPerSource = 7;
  const steam = new InstancedMesh(new SphereGeometry(1, 10, 8), steamMaterial, Math.max(1, steamSources.length * puffsPerSource));
  steam.name = 'Ambient_Steam'; steam.frustumCulled = false; scene.add(steam);

  // Leaves fall from inside each measured crown and settle on the lawn.
  const crowns: { centre: Vector3; radius: number; ground: number }[] = [];
  root.traverse(object => {
    if (!object.name.startsWith('Tree_LeafAnchor_')) return;
    crowns.push({ centre: object.getWorldPosition(new Vector3()), radius: Number(object.userData.crown_radius) || .8,
      ground: Number(object.userData.ground) || .45 });
  });
  crowns.sort((a, b) => a.centre.x - b.centre.x);
  const leafGeometry = new CircleGeometry(.055, 7).scale(1, .55, 1);
  const leafMaterial = new MeshStandardMaterial({ side: DoubleSide, roughness: .9 });
  const leafPalette = ['#9bbd6a', '#c3cf7c', '#d8b264', '#86a85e'];
  const leaves = Array.from({ length: crowns.length ? 12 : 0 }, (_, i) => ({
    crown: crowns[i % crowns.length], period: 8 + random() * 6, offset: random() * 20,
    angle: random() * Math.PI * 2, reach: Math.sqrt(random()), sway: 1.4 + random(), spin: random() * Math.PI * 2,
  }));
  const fallen = new InstancedMesh(leafGeometry, leafMaterial, Math.max(1, leaves.length));
  fallen.name = 'Ambient_Leaves'; fallen.frustumCulled = false;
  leaves.forEach((_, i) => fallen.setColorAt(i, color.set(leafPalette[i % leafPalette.length])));
  scene.add(fallen);

  const hide = (mesh: InstancedMesh, index: number) => {
    matrix.makeScale(0, 0, 0); mesh.setMatrixAt(index, matrix);
  };
  function update(time: number, dt: number, nextReduced: boolean) {
    reduced = nextReduced;
    night = reduced ? Number(dark) : MathUtils.damp(night, Number(dark), 2.5, dt);
    day = 1 - night;
    const live = !reduced;
    wings.visible = bodies.visible = live && butterflyCount > 0 && day > .02;
    if (wings.visible) butterflies.forEach((b, i) => {
      const w = time * b.speed + b.phase;
      const at = (s: number, target: Vector3) => target.set(
        b.home.x + Math.sin(s) * b.rx + Math.sin(s * .37) * .25,
        b.home.y + b.lift + Math.sin(s * 2.3) * .13 + Math.sin(s * 9.1) * .025,
        b.home.z + Math.sin(s * 2) * b.rz);
      at(w, b.position); at(w - .02, previous);
      velocity.subVectors(b.position, previous);
      const heading = Math.atan2(velocity.x, velocity.z);
      // Butterflies alternate quick flapping with short glides.
      const glide = MathUtils.smoothstep(Math.sin(time * .9 + b.phase * 3), .55, .95);
      const angle = (1 - glide) * Math.sin(time * b.flutter + b.phase) * .95 + .35 - glide * .25;
      dummy.position.copy(b.position);
      dummy.rotation.set(-velocity.y * 12, heading, Math.sin(time * 1.3 + b.phase) * .15);
      dummy.rotation.order = 'YXZ';
      dummy.scale.setScalar(day); dummy.updateMatrix();
      bodies.setMatrixAt(i, dummy.matrix);
      wings.setMatrixAt(i * 2, matrix.multiplyMatrices(dummy.matrix, flap.makeRotationZ(angle)));
      wings.setMatrixAt(i * 2 + 1, matrix.multiplyMatrices(dummy.matrix, flap.makeRotationZ(-angle)).multiply(mirror));
    });
    if (wings.visible) { wings.instanceMatrix.needsUpdate = true; bodies.instanceMatrix.needsUpdate = true; }

    glows.visible = live && night > .02;
    if (glows.visible) {
      fireflies.forEach((f, i) => {
        const s = time * f.speed + f.phase;
        dummy.position.set(f.base.x + Math.sin(s * 1.3) * .35 + Math.sin(s * 3.1) * .06,
          f.base.y + Math.sin(s * 1.7) * .22, f.base.z + Math.cos(s * 1.1) * .35);
        const pulse = Math.max(0, Math.sin((time + f.phase) * Math.PI * 2 / f.blink)) ** 3;
        dummy.rotation.set(0, 0, 0); dummy.scale.setScalar((.012 + .02 * pulse) * night); dummy.updateMatrix();
        glows.setMatrixAt(i, dummy.matrix);
      });
      glows.instanceMatrix.needsUpdate = true;
    }

    steam.visible = live && steamSources.length > 0;
    if (steam.visible) {
      steamMaterial.opacity = .26 - .1 * night;
      steamSources.forEach((source, s) => {
        for (let k = 0; k < puffsPerSource; k++) {
          const t = (time * .3 + k / puffsPerSource + s * .37) % 1;
          dummy.position.set(source.x + Math.sin(t * 5 + k * 1.7 + s) * .05 * t,
            source.y + t * .6, source.z + Math.cos(t * 4 + k) * .05 * t);
          dummy.rotation.set(0, 0, 0);
          dummy.scale.setScalar((.025 + .065 * t) * Math.sin(Math.PI * t) ** .8);
          dummy.updateMatrix(); steam.setMatrixAt(s * puffsPerSource + k, dummy.matrix);
        }
      });
      steam.instanceMatrix.needsUpdate = true;
    }

    fallen.visible = live && leaves.length > 0;
    if (fallen.visible) {
      leaves.forEach((leaf, i) => {
        const cycle = (time + leaf.offset) / leaf.period, t = cycle % 1;
        const { centre, radius, ground } = leaf.crown;
        // 0–.72 falling, .72–.9 resting on the grass, then quietly shrinking away.
        if (t > .96) { hide(fallen, i); return; }
        const angle = leaf.angle + Math.floor(cycle) * 2.4;
        const fall = Math.min(1, t / .72);
        const startY = centre.y - radius * .15, height = startY - ground - .012;
        const drift = fall * radius * .6;
        dummy.position.set(
          centre.x + Math.cos(angle) * radius * leaf.reach * .75 + Math.sin(fall * 7 * leaf.sway + angle) * .28 * fall + drift,
          startY - height * (fall * fall * .35 + fall * .65),
          centre.z + Math.sin(angle) * radius * leaf.reach * .75 + Math.cos(fall * 5 * leaf.sway) * .2 * fall);
        const settle = MathUtils.smoothstep(t, .66, .74);
        dummy.rotation.set(MathUtils.lerp(Math.sin(time * 3.2 + leaf.spin) * 1.1, -Math.PI / 2, settle),
          leaf.spin + fall * 4, MathUtils.lerp(Math.cos(time * 2.6 + leaf.spin) * .8, 0, settle));
        dummy.scale.setScalar(Math.min(1, t * 20) * (1 - MathUtils.smoothstep(t, .9, .96)));
        dummy.updateMatrix(); fallen.setMatrixAt(i, dummy.matrix);
      });
      fallen.instanceMatrix.needsUpdate = true;
    }
  }
  return {
    update,
    theme(value: boolean) { dark = value; },
    state() {
      return { reduced, night, butterflies: wings.visible ? butterflyCount : 0, fireflies: glows.visible ? fireflies.length : 0,
        steamSources: steam.visible ? steamSources.length : 0, leaves: fallen.visible ? leaves.length : 0, crowns: crowns.length };
    },
  };
}
