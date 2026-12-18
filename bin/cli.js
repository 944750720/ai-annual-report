#!/usr/bin/env node
"use strict";

const { spawnSync } = require("child_process");
const path = require("path");

const script = path.join(__dirname, "..", "scripts", "wrapped.py");
const args = process.argv.slice(2);
if (!args.includes("--no-open")) args.push("--open");
else args.splice(args.indexOf("--no-open"), 1);

const candidates = process.platform === "win32" ? ["py", "python", "python3"] : ["python3", "python"];
for (const py of candidates) {
  const probe = spawnSync(py, ["-c", "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"], { stdio: "ignore" });
  if (probe.status !== 0) continue;
  const run = spawnSync(py, [script, ...args], { stdio: "inherit" });
  process.exit(run.status === null ? 1 : run.status);
}
console.error("ai-annual-report needs Python 3.10+ (python3). Install it from https://www.python.org/downloads/ and try again.");
process.exit(1);
