import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateSync } from 'node:zlib';

const MAX_BYTES = 1_048_576;
const PNG_SIGNATURE = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
const CRC_TABLE = Uint32Array.from({ length: 256 }, (_, value) => {
  for (let bit = 0; bit < 8; bit++) {
    value = value & 1 ? 0xedb88320 ^ (value >>> 1) : value >>> 1;
  }
  return value >>> 0;
});

function crc32(bytes: Uint8Array): number {
  let value = 0xffffffff;
  for (const byte of bytes) {
    value = CRC_TABLE[(value ^ byte) & 255] ^ (value >>> 8);
  }
  return (value ^ 0xffffffff) >>> 0;
}

/** Validate the complete, non-interlaced 8-bit RGB PNG shipped by this entry. */
export function validatePng(source: Buffer): void {
  if (source.length < 33 || source.length > MAX_BYTES) {
    throw new Error('entry.png must be a complete PNG no larger than 1 MiB');
  }
  if (!source.subarray(0, 8).equals(PNG_SIGNATURE)) {
    throw new Error('entry.png has an invalid PNG signature');
  }
  if (source.readUInt32BE(8) !== 13 || source.toString('ascii', 12, 16) !== 'IHDR') {
    throw new Error('entry.png must begin with a 13-byte IHDR chunk');
  }
  if (source.readUInt32BE(16) !== 1024 || source.readUInt32BE(20) !== 1024) {
    throw new Error('entry.png must measure exactly 1024 by 1024 pixels');
  }
  if (source[24] !== 8 || source[25] !== 2 || source[26] !== 0 ||
      source[27] !== 0 || source[28] !== 0) {
    throw new Error('entry.png must use non-interlaced, 8-bit RGB PNG encoding');
  }

  let offset = 8;
  let sawHeader = false;
  let sawEnd = false;
  let dataClosed = false;
  const imageData: Buffer[] = [];
  while (offset < source.length) {
    if (source.length - offset < 12) {
      throw new Error('entry.png has a truncated PNG chunk');
    }
    const length = source.readUInt32BE(offset);
    const end = offset + 12 + length;
    if (end > source.length) {
      throw new Error('entry.png has a truncated PNG chunk payload');
    }
    const type = source.toString('latin1', offset + 4, offset + 8);
    if (!/^[A-Za-z]{2}[A-Z][A-Za-z]$/.test(type)) {
      throw new Error('entry.png has an invalid PNG chunk type');
    }
    const expectedCrc = source.readUInt32BE(offset + 8 + length);
    if (crc32(source.subarray(offset + 4, offset + 8 + length)) !== expectedCrc) {
      throw new Error(`entry.png has an invalid ${type} chunk checksum`);
    }
    if (type === 'IHDR') {
      if (sawHeader || offset !== 8 || length !== 13) {
        throw new Error('entry.png has a duplicate or misplaced IHDR chunk');
      }
      sawHeader = true;
    } else if (type === 'IDAT') {
      if (!sawHeader || dataClosed) {
        throw new Error('entry.png has nonconsecutive IDAT chunks');
      }
      imageData.push(source.subarray(offset + 8, offset + 8 + length));
    } else if (type === 'IEND') {
      if (length !== 0 || imageData.length === 0) {
        throw new Error('entry.png needs image data and an empty IEND chunk');
      }
      if (end !== source.length) {
        throw new Error('entry.png has trailing bytes after IEND');
      }
      sawEnd = true;
    } else {
      if (type[0] === type[0].toUpperCase()) {
        // The renderer never emits a palette or another critical chunk.
        throw new Error(`entry.png has an unsupported critical chunk: ${type}`);
      }
    }
    if (imageData.length > 0 && type !== 'IDAT') dataClosed = true;
    offset = end;
  }
  if (!sawHeader || !sawEnd) {
    throw new Error('entry.png is incomplete: missing IHDR or IEND');
  }

  const rowBytes = 1 + 1024 * 3;
  const expectedBytes = rowBytes * 1024;
  const compressed = Buffer.concat(imageData);
  let pixels: Buffer;
  try {
    const decoded = inflateSync(compressed, { maxOutputLength: expectedBytes, info: true });
    if (decoded.engine.bytesWritten !== compressed.length) {
      throw new Error('extra data in compressed stream');
    }
    pixels = decoded.buffer;
  } catch {
    throw new Error('entry.png contains invalid compressed image data');
  }
  if (pixels.length !== expectedBytes) {
    throw new Error('entry.png image data does not match its scanline dimensions');
  }
  for (let row = 0; row < 1024; row++) {
    if (pixels[row * rowBytes] > 4) {
      throw new Error(`entry.png has an invalid scanline filter at row ${row}`);
    }
  }
}

async function main(): Promise<void> {
  const source = await readFile(new URL('./entry.png', import.meta.url));
  validatePng(source);
  const destination = resolve(process.env.MAKEFUN_OUTPUT_DIR || '/output');
  await mkdir(destination, { recursive: true });
  await writeFile(resolve(destination, 'entry.png'), source);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((error: unknown) => {
    console.error(error instanceof Error ? error.message : String(error));
    process.exitCode = 1;
  });
}
