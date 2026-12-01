import {
  Box3, BoxGeometry, CylinderGeometry, Group,
  MathUtils, Mesh, MeshStandardMaterial, Object3D, PointLight, SphereGeometry,
  Vector3, type Camera, type Scene,
} from 'three';
import { hoverTargets, type HoverTarget } from './types';
import { createFountain } from './fountain';

/** Each response belongs to the object: flowing water, a page, foliage, a wag,
 * or music. Nothing scales/explodes the whole island. Pivots are authored in the
 * Blender source; transient effects are separate from navigation/picking bounds. */
export function createEffects(root: Object3D, scene: Scene, camera: Camera) {
  let active: HoverTarget | null = null, reduced = true;
  const strength = Object.fromEntries(hoverTargets.map(view => [view, 0])) as Record<HoverTarget, number>;
  const parts = new Map<string, { object: Object3D; position: Vector3; rotation: Object3D['rotation'] }>();
  for (const name of ['Library_FeatureBook', 'Desk_Page', 'Desk_Lamp', 'Radio',
    'Plants_Monstera_Foliage', 'Plants_Sansevieria_Foliage', 'Plants_Pothos_Foliage']) {
    const object = root.getObjectByName(name);
    if (object) parts.set(name, { object, position: object.position.clone(), rotation: object.rotation.clone() });
  }
  const at = (name: string, fallback: string) => {
    const anchor = root.getObjectByName(name);
    if (anchor) return anchor.getWorldPosition(new Vector3());
    const object = root.getObjectByName(fallback);
    return object ? new Box3().setFromObject(object).getCenter(new Vector3()) : new Vector3();
  };
  function rotate(name: string, axis: 'x' | 'y' | 'z', amount: number) {
    const part = parts.get(name); if (part) part.object.rotation[axis] = part.rotation[axis] + amount;
  }
  function move(name: string, axis: 'x' | 'y' | 'z', amount: number) {
    const part = parts.get(name); if (part) part.object.position[axis] = part.position[axis] + amount;
  }

  const fountainOrigin = at('Fountain_WaterAnchor', 'Categories');
  const basinAnchor = root.getObjectByName('Fountain_BasinAnchor');
  const basinY = basinAnchor ? basinAnchor.getWorldPosition(new Vector3()).y + .005 - fountainOrigin.y : -.6591;
  const fountain = createFountain(fountainOrigin, basinY);
  const { water } = fountain; scene.add(water);

  const notes = new Group(); notes.name = 'Hover_RadioNotes';
  notes.position.copy(at('Radio_NoteAnchor', 'Mailbox')); notes.visible = false; scene.add(notes);
  const noteMaterial = new MeshStandardMaterial({ color: '#e3ae65', roughness: .7, emissive: '#9f703d', emissiveIntensity: .3 });
  const noteHead = new SphereGeometry(1, 12, 8), noteStem = new CylinderGeometry(.017, .017, .31, 7), noteBar = new BoxGeometry(.18, .045, .04);
  const symbols = Array.from({ length: 3 }, (_, i) => {
    const symbol = new Group();
    for (const x of i === 1 ? [-.08, .1] : [0]) {
      const head = new Mesh(noteHead, noteMaterial); head.scale.set(.09, .06, .04); head.position.set(x, 0, 0); head.rotation.z = .2;
      const stem = new Mesh(noteStem, noteMaterial); stem.position.set(x + .07, .145, 0); symbol.add(head, stem);
    }
    const bar = new Mesh(noteBar, noteMaterial); bar.position.set(i === 1 ? .08 : .14, .29, 0); bar.rotation.z = -.12; symbol.add(bar);
    notes.add(symbol); return symbol;
  });
  const lamp = new PointLight('#ffe3a0', 0, 2.8, 2);
  lamp.position.copy(at('Desk_LightAnchor', 'Desk_Lamp')).add(new Vector3(0,.08,0)); scene.add(lamp);
  let dark = false;
  const idleFlow = .45;
  let swayPhase = 0, nodPhase = 0;
  const bulbMaterial = (name: string) => new MeshStandardMaterial({
    name, color: '#fff1cf', roughness: .5, emissive: '#ffd596', emissiveIntensity: .05,
  });
  const gardenLights = Array.from({ length: 2 }, (_, index) => {
    const anchor = root.getObjectByName(`GardenLight_${index}`);
    const position = (anchor?.getWorldPosition(new Vector3()) ?? new Vector3());
    const material = bulbMaterial(`GardenLight_BulbMaterial_${index}`);
    const bulb = new Mesh(noteHead, material);
    bulb.name = `GardenLight_Bulb_${index}`; bulb.scale.set(.075,.105,.075); bulb.position.copy(position); scene.add(bulb);
    const light = new PointLight('#ffd79a', 0, 4.2, 2);
    light.name = `GardenLight_Point_${index}`; light.position.copy(position); scene.add(light);
    return { light, material, position: position.toArray() };
  });
  const deskBulbMaterial = bulbMaterial('Desk_BulbMaterial');
  const deskBulb = new Mesh(noteHead, deskBulbMaterial);
  deskBulb.name = 'Desk_Bulb'; deskBulb.scale.setScalar(.045); deskBulb.position.copy(lamp.position).add(new Vector3(0,-.06,0)); scene.add(deskBulb);

  function lanterns(time: number) {
    gardenLights.forEach((fixture, i) => {
      // Two incommensurate waves give a candle-like, never-repeating flicker.
      const flicker = reduced ? 1 : 1 + .06 * Math.sin(time * 7.3 + i * 2.1) + .035 * Math.sin(time * 17.9 + i);
      fixture.light.intensity = dark ? 7.5 * flicker : 0;
      fixture.material.emissiveIntensity = dark ? 2 * flicker : .05;
    });
  }
  function theme(value: boolean) {
    dark = value;
    lanterns(0);
    deskBulbMaterial.emissiveIntensity = value ? 1.8 : .05;
  }

  function update(time: number, dt: number, nextReduced: boolean) {
    reduced = nextReduced;
    for (const view of hoverTargets) strength[view] = reduced ? Number(active === view) : MathUtils.damp(strength[view], Number(active === view), 7, dt);
    const library = strength.library, desk = strength.recent, plants = strength.tags, radio = strength.mail;
    move('Library_FeatureBook', 'z', library * .16);
    // Tilting around the book's bottom-center otherwise lowers its outer
    // corner into the shelf. Lift slightly while drawing it forward.
    move('Library_FeatureBook', 'y', library * .008);
    rotate('Library_FeatureBook', 'z', library * -.075);
    // Between visits a passing breeze lifts the loose page corner now and then.
    const breeze = reduced ? 0 : Math.max(0, Math.sin(time * .45)) ** 6 * (.1 + .04 * Math.sin(time * 5.3));
    rotate('Desk_Page', 'z', reduced ? 0 : desk * (.7 + .35 * Math.sin(time * 2.2)) + (1 - desk) * breeze);
    lamp.intensity = desk * 2.4 + (dark ? 1.2 : 0);
    // A slow idle breeze, then a livelier rustle when a visitor arrives. The
    // speed-up is integrated per frame: sin(time * changingFrequency) would
    // jump by time * Δfrequency radians each frame and make the leaves convulse.
    if (!reduced) { swayPhase += dt * (1.1 + plants * 1.9); nodPhase += dt * (.8 + plants * 1.3); }
    for (const [i, name] of ['Plants_Monstera_Foliage', 'Plants_Sansevieria_Foliage', 'Plants_Pothos_Foliage'].entries()) {
      const wind = .006 + plants * .029;
      rotate(name, 'z', reduced ? 0 : wind * (Math.sin(swayPhase + i) + .3 * Math.sin(time * 3.7 + i * 2)));
      rotate(name, 'x', reduced ? 0 : wind * .6 * Math.cos(nodPhase + i));
    }
    lanterns(time);
    rotate('Radio', 'z', reduced ? 0 : radio * Math.sin(time * 8) * .035);
    // The fountain always trickles; hovering opens it to full flow.
    fountain.update(time, Math.max(strength.categories, idleFlow), reduced);
    notes.visible = !reduced && radio > .008;
    if (notes.visible) symbols.forEach((note, i) => {
      const t = (time * .6 + i / 3) % 1;
      note.position.set(Math.sin(t * 4 + i) * .18, .2 + t * .8, 0);
      note.quaternion.copy(camera.quaternion); note.rotateZ(Math.sin(time * 2 + i) * .17);
      note.scale.setScalar(radio * Math.sin(t * Math.PI) * .9);
    });
  }
  return {
    update, theme,
    hover(view: HoverTarget | null) { active = view; },
    state() { return { active, strength: { ...strength }, fountainVisible: water.visible, notesVisible: notes.visible, lampIntensity: lamp.intensity,
      gardenLights: gardenLights.map(fixture => ({ intensity: fixture.light.intensity, emissiveIntensity: fixture.material.emissiveIntensity, position: fixture.position })),
      reduced, pivots: [...parts.keys()] }; },
  };
}
