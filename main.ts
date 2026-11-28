// World news in one image - Friday 27 November 2026 (Node 22, standard library only).
// The image is drawn by draw.py - a deterministic pure-stdlib Python script, no network -
// and this program runs it so it writes entry.png to the output directory.
// The committed entry.png beside this file is the same image, already drawn.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { spawnSync } from "node:child_process";
import process from "node:process";

const result = spawnSync("python3", ["draw.py"], { stdio: "inherit" });
process.exit(result.status === null ? 1 : result.status);
