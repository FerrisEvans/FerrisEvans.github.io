import test from 'node:test';
import assert from 'node:assert/strict';
import { Group, Matrix4, Object3D, Scene, Vector3 } from 'three';
import { createAmbient } from '../../../src/scripts/island/ambient.ts';
import { releaseObjectResources } from '../../../src/scripts/island/resources.ts';

function fixture(t) {
  const root = new Group(), scene = new Scene(); scene.add(root);
  const place = (name, x, y, z, extras = {}) => {
    const object = new Object3D(); object.name = name; object.position.set(x, y, z);
    Object.assign(object.userData, extras); root.add(object);
  };
  place('Dog_FlowerAnchor', -1, 1.7, 2.4);
  place('Rabbit_WaterTargetAnchor', 5, .56, 3.1);
  place('Picnic_SteamAnchor', -3.6, .9, 2.5);
  place('Desk_SteamAnchor', -.3, 1.5, .2);
  for (const [i, x] of [-4, 1, 4].entries()) place(`Tree_LeafAnchor_${i}`, x, 3, -3, { crown_radius: .9, ground: .45 });
  root.updateMatrixWorld(true);
  const ambient = createAmbient(root, scene);
  t.after(() => releaseObjectResources(scene));
  return { ambient, scene };
}

const names = ['Ambient_ButterflyWings', 'Ambient_ButterflyBodies', 'Ambient_Fireflies', 'Ambient_Steam', 'Ambient_Leaves'];

test('day garden has butterflies, steam and falling leaves that settle on the lawn', t => {
  const { ambient, scene } = fixture(t);
  let lowest = Infinity;
  const leaves = scene.getObjectByName('Ambient_Leaves');
  for (let time = 0; time < 20; time += .1) {
    ambient.update(time, .1, false);
    for (let i = 0; i < leaves.count; i++) {
      // decompose() reports unit scale for a collapsed (hidden) matrix; read the column instead.
      const m = new Matrix4(); leaves.getMatrixAt(i, m);
      if (new Vector3().setFromMatrixColumn(m, 0).length() > .01) lowest = Math.min(lowest, new Vector3().setFromMatrixPosition(m).y);
    }
  }
  const state = ambient.state();
  assert.equal(state.butterflies, 5); assert.equal(state.fireflies, 0);
  assert.equal(state.steamSources, 2); assert.equal(state.crowns, 3); assert(state.leaves > 0);
  assert(lowest >= .45 && lowest < .5, `leaves land on the authored ground, not below it (${lowest})`);
});

test('night swaps butterflies for fireflies; reduced motion hides every system', t => {
  const { ambient, scene } = fixture(t);
  ambient.theme(true);
  for (let time = 0; time < 4; time += .1) ambient.update(time, .1, false);
  assert(ambient.state().night > .95);
  assert.equal(ambient.state().butterflies, 0);
  assert.equal(ambient.state().fireflies, 30);
  ambient.update(5, .1, true);
  for (const name of names) assert.equal(scene.getObjectByName(name).visible, false, `${name} is hidden under reduced motion`);
  assert.equal(ambient.state().night, 1, 'reduced motion snaps to the current theme');
});

test('a model without anchors still runs without ambient props', t => {
  const root = new Group(), scene = new Scene(); scene.add(root);
  const ambient = createAmbient(root, scene);
  t.after(() => releaseObjectResources(scene));
  ambient.update(1, .1, false);
  const state = ambient.state();
  assert.equal(state.butterflies, 0); assert.equal(state.steamSources, 0); assert.equal(state.leaves, 0);
});
