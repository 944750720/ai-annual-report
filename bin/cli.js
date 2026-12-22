#!/usr/bin/env node
"use strict";

const { spawnSync } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

const script = path.join(__dirname, "..", "scripts", "run.py");
const args = process.argv.slice(2);
if (!args.includes("--no-open")) args.push("--open");
else args.splice(args.indexOf("--no-open"), 1);

function candidates() {
  const list = [];
  if (process.env.AI_ANNUAL_REPORT_PYTHON) list.push([process.env.AI_ANNUAL_REPORT_PYTHON]);
  if (process.platform === "win32") return list.concat([["py", "-3"], ["python"], ["python3"]]);
  for (let minor = 20; minor >= 10; minor--) list.push(["python3." + minor]);
  list.push(["/opt/homebrew/bin/python3"], ["/usr/local/bin/python3"], [path.join(os.homedir(), ".pyenv", "shims", "python3")]);
  const fw = "/Library/Frameworks/Python.framework/Versions";
  if (fs.existsSync(fw)) {
    for (const v of fs.readdirSync(fw).filter(v => /^3\.\d+$/.test(v)).sort((a, b) => b.split(".")[1] - a.split(".")[1])) list.push([path.join(fw, v, "bin", "python3")]);
  }
  const uv = spawnSync("uv", ["python", "find", ">=3.10"], { encoding: "utf8" });
  if (uv.status === 0 && uv.stdout.trim()) list.push([uv.stdout.trim().split("\n").pop()]);
  return list.concat([["python3"], ["python"]]);
}

function version(cmd) {
  const r = spawnSync(cmd[0], cmd.slice(1).concat(["-c", "import sys; print('%d.%d' % sys.version_info[:2])"]), { encoding: "utf8" });
  return r.status === 0 ? r.stdout.trim() : null;
}

const old = [];
for (const cmd of candidates()) {
  const v = version(cmd);
  if (!v) continue;
  const [major, minor] = v.split(".").map(Number);
  if (major === 3 && minor >= 10) {
    const run = spawnSync(cmd[0], cmd.slice(1).concat([script], args), { stdio: "inherit", env: { ...process.env, AI_ANNUAL_REPORT_CMD: "npx --yes github:944750720/ai-annual-report" } });
    process.exit(run.status === null ? 1 : run.status);
  }
  old.push(cmd.join(" ") + " (" + v + ")");
}
console.error("ai-annual-report needs Python 3.10+." + (old.length ? " Found only: " + [...new Set(old)].join(", ") + "." : " No Python was found."));
console.error("Install one with `brew install python` or from https://www.python.org/downloads/ , or set AI_ANNUAL_REPORT_PYTHON to a Python 3.10+ path, then run again.");
process.exit(1);
