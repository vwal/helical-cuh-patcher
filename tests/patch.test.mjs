import test from 'node:test';
import assert from 'node:assert/strict';
import {buildImage, digest} from '../patch.js';

const original = Uint8Array.of(1, 2, 3);
const expected = Uint8Array.of(1, 6, 3, 0, 8);
const spec = {
  inputSize: original.length, outputSize: expected.length,
  inputHash: await digest(original), outputHash: await digest(expected),
  runs: [[1, 'Bg=='], [4, 'CA==']]
};

test('patches isolated runs and preserves the stock input', async () => {
  const result = new Uint8Array(await buildImage(original.buffer, spec));
  assert.deepEqual(result, expected);
  assert.deepEqual(original, Uint8Array.of(1, 2, 3));
});
test('rejects altered stocks, incorrect sizes, and an already-patched image', async () => {
  for (const bad of [Uint8Array.of(0, 2, 3), Uint8Array.of(1), expected]) {
    await assert.rejects(buildImage(bad.buffer, spec), /required SDKC original/);
  }
});
test('rejects out-of-bounds or overlapping runs and verifies final output', async () => {
  for (const runs of [[[5, 'AA==']], [[-1, 'AA==']], [[1, 'Bg=='], [1, 'CA==']]]) {
    await assert.rejects(buildImage(original.buffer, {...spec, runs}), /bounds/);
  }
  await assert.rejects(buildImage(original.buffer, {...spec, runs: []}), /Output verification/);
});
