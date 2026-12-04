import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const MAX_BYTES = 1_048_576;
const PNG_SIGNATURE = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

async function main(): Promise<void> {
  const source = await readFile(new URL('./entry.png', import.meta.url));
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
  const destination = resolve(process.env.MAKEFUN_OUTPUT_DIR || '/output');
  await mkdir(destination, { recursive: true });
  await writeFile(resolve(destination, 'entry.png'), source);
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
});
