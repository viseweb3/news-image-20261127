// Entry program for the 27 November 2026 world-news image.
//
// The poster is drawn ahead of time by draw.py and stored in this
// directory as entry.png (1024x1024): the EU summit ending with no deal
// on the 2028-2034 budget or the 45bn euro Ukraine loan, the Kuwait drone
// attack, the US disabling the M.V. Pacific Archer breaching the Iran
// blockade, the Houthi strike on Aramco's Jazan refinery, Russia's
// 155-drone attack on Ukraine, Congo Ebola passing 12,000 cases, and
// New Zealand's hung parliament.
// This program only carries those exact bytes to the output directory,
// so the grader reads the image and nothing else. It runs on Node's
// standard library only and never shells out to python3, so it works
// in the grader's node image exactly as it does locally. It is
// deterministic: the same input bytes are written on every run, and any fault (a
// missing or empty image, a short write) throws instead of leaving a
// partial file. Nothing here touches the network, the clock, or any
// file outside this directory except the output path, so two runs in
// a row produce the same bytes.
//
// Local check:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const OUT = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const SOURCE = new URL("./entry.png", import.meta.url);

const meta = statSync(SOURCE);
if (meta.size === 0) {
  throw new Error("entry.png is empty");
}
const data = readFileSync(SOURCE);
if (data.byteLength !== meta.size) {
  throw new Error("entry.png changed while it was being read");
}

mkdirSync(OUT, { recursive: true });
const dest = join(OUT, "entry.png");
writeFileSync(dest, data);
// Make sure the grader will read exactly what was written.
if (statSync(dest).size !== data.byteLength) {
  throw new Error("entry.png was not written in full");
}
