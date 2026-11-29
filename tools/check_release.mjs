// Compare actual patcher outputs against the separate rack-test artifacts.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {buildImage, digest} from '../patch.js';

const project = process.argv[2];
if (!project) throw Error('Pass the path of the Helical development project.');
const read = rel => readFile(resolve(project, rel));
const website = rel => readFile(new URL('../' + rel, import.meta.url));
const manifest = JSON.parse(await website('assets/release.json'));

const resident = await read('firmware-development/2.10-c-r6/build/helical_v2.10-c-r6_candidate.bin');
const oldName = Buffer.from('HMPE.BIN\0');
const nameAt = resident.indexOf(oldName);
assert.ok(nameAt >= 0 && nameAt === resident.lastIndexOf(oldName));
const expected = Buffer.from(resident);
expected.write('HELI.BIN\0', nameAt, 'ascii');
const stock = await read('beta/helical_firmware_v2.10.bin');
assert.deepEqual(Buffer.from(await buildImage(stock, manifest.helical)), expected);

const cuhStock = await read('firmware-development/cuh-1.00-midi-length-r1/Cuh_v1.00.uf2');
const cuhExpected = await read('firmware-development/cuh-1.00-usb-ready-r2/Cuh_v1.00_usb-ready-r2_candidate.uf2');
assert.deepEqual(Buffer.from(await buildImage(cuhStock, manifest.cuh)), cuhExpected);

const payload = await website('downloads/HELI.BIN');
assert.deepEqual(payload, await read('firmware-development/2.10-c-r8-division-resume/HMPE.BIN'));
assert.equal(await digest(payload), manifest.sdHash);
console.log('Helical resident, CUH UF2 and SD payload match the independent reference files.');
