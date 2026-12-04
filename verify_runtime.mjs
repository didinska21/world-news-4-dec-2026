import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { validatePng } from './main.ts';

// Independent, bit-at-a-time checksum calculation for synthetic test fixtures.
function chunk(type, payload = Buffer.alloc(0)) {
  const data = Buffer.alloc(payload.length + 12);
  data.writeUInt32BE(payload.length, 0);
  data.write(type, 4, 'ascii');
  payload.copy(data, 8);
  let crc = 0xffffffff;
  for (const byte of data.subarray(4, data.length - 4)) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit++) {
      crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
    }
  }
  data.writeUInt32BE((crc ^ 0xffffffff) >>> 0, data.length - 4);
  return data;
}

const committed = readFileSync(new URL('./entry.png', import.meta.url));
const signature = committed.subarray(0, 8);
const header = Buffer.from(committed.subarray(16, 29));
const scanlines = Buffer.alloc((1 + 1024 * 3) * 1024);
const compressed = deflateSync(scanlines);
const ihdr = chunk('IHDR', header);
const idat = chunk('IDAT', compressed);
const iend = chunk('IEND');
const png = (...chunks) => Buffer.concat([signature, ...chunks]);
const fixture = png(ihdr, idat, iend);

validatePng(committed);
validatePng(fixture);

const wrongWidth = Buffer.from(header);
wrongWidth.writeUInt32BE(1023, 0);
const wrongEncoding = Buffer.from(header);
wrongEncoding[9] = 6;
const corruptChecksum = Buffer.from(fixture);
corruptChecksum[corruptChecksum.length - 1] ^= 1;
const badFilter = Buffer.from(scanlines);
badFilter[0] = 5;
const midpoint = Math.floor(compressed.length / 2);
const cases = [
  ['bad signature', Buffer.concat([Buffer.alloc(8), fixture.subarray(8)]), /signature/],
  ['over size cap', Buffer.alloc(1_048_577), /1 MiB/],
  ['short header', png(chunk('IHDR', header.subarray(0, 12)), idat, iend), /IHDR/],
  ['wrong dimensions', png(chunk('IHDR', wrongWidth), idat, iend), /1024 by 1024/],
  ['unsupported encoding', png(chunk('IHDR', wrongEncoding), idat, iend), /8-bit RGB/],
  ['corrupt checksum', corruptChecksum, /checksum/],
  ['truncated chunk', fixture.subarray(0, 40), /truncated/],
  ['missing end marker', fixture.subarray(0, fixture.length - 12), /incomplete/],
  ['no image data', png(ihdr, iend), /image data/],
  ['empty image data', png(ihdr, chunk('IDAT'), iend), /compressed/],
  ['duplicate header', png(ihdr, ihdr, idat, iend), /duplicate/],
  ['trailing bytes', Buffer.concat([fixture, Buffer.from('extra')]), /trailing/],
  ['unknown critical chunk', png(ihdr, chunk('ABCD'), idat, iend), /critical/],
  ['nonconsecutive image chunks', png(ihdr, chunk('IDAT', compressed.subarray(0, midpoint)),
    chunk('tEXt', Buffer.from('note\0test')), chunk('IDAT', compressed.subarray(midpoint)), iend),
    /nonconsecutive/],
  ['invalid row filter', png(ihdr, chunk('IDAT', deflateSync(badFilter)), iend), /filter/],
  ['short scanline data', png(ihdr, chunk('IDAT', deflateSync(scanlines.subarray(0, -1))), iend),
    /scanline dimensions/],
  ['excess inflated data', png(ihdr, chunk('IDAT', deflateSync(Buffer.alloc(scanlines.length + 1))),
    iend), /compressed/],
  ['compressed-stream trailing bytes', png(ihdr, chunk('IDAT', Buffer.concat([compressed,
    Buffer.from([0, 0, 0])])), iend), /compressed/],
];

for (const [name, bytes, expected] of cases) {
  assert.throws(() => validatePng(bytes), expected, name);
}
console.log(`PASS: 2 valid PNGs accepted; ${cases.length} malformed PNG cases rejected.`);
