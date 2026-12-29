/**
 * Single-command development launcher for ACCESSMATE AI.
 * Starts both FastAPI backend (127.0.0.1:8000) and Vite frontend (localhost:5173)
 * with clean logging, readiness checks, and graceful shutdown.
 *
 * Usage: npm run dev
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const BACKEND_DIR = path.join(ROOT, "backend");
const FRONTEND_DIR = path.join(ROOT, "frontend");
const IS_WIN = process.platform === "win32";

const args = new Set(process.argv.slice(2));
const runBackend = !args.has("--frontend-only");
const runFrontend = !args.has("--backend-only");

const colors = {
  reset: "\x1b[0m",
  cyan: "\x1b[36m",
  green: "\x1b[32m",
  yellow: "\x1b[33m",
  red: "\x1b[31m",
  bold: "\x1b[1m",
};

function log(tag, color, line) {
  const clean = String(line).replace(/\r?\n$/, "");
  if (!clean) return;
  for (const part of clean.split(/\r?\n/)) {
    console.log(`${color}[${tag}]${colors.reset} ${part}`);
  }
}

function findBackendPython() {
  const winVenv = path.join(BACKEND_DIR, ".venv", "Scripts", "python.exe");
  const unixVenv = path.join(BACKEND_DIR, ".venv", "bin", "python");
  if (IS_WIN && fs.existsSync(winVenv)) return winVenv;
  if (!IS_WIN && fs.existsSync(unixVenv)) return unixVenv;
  return null;
}

function findVite() {
  const winVite = path.join(FRONTEND_DIR, "node_modules", ".bin", "vite.cmd");
  const unixVite = path.join(FRONTEND_DIR, "node_modules", ".bin", "vite");
  if (IS_WIN && fs.existsSync(winVite)) return winVite;
  if (!IS_WIN && fs.existsSync(unixVite)) return unixVite;
  return null;
}

function waitForHealth(url, timeoutMs = 15000) {
  const deadline = Date.now() + timeoutMs;
  return new Promise((resolve) => {
    const attempt = () => {
      const req = http.get(url, (res) => {
        res.resume();
        if (res.statusCode && res.statusCode < 500) {
          resolve(true);
        } else if (Date.now() < deadline) {
          setTimeout(attempt, 350);
        } else {
          resolve(false);
        }
      });
      req.on("error", () => {
        if (Date.now() < deadline) {
          setTimeout(attempt, 350);
        } else {
          resolve(false);
        }
      });
      req.setTimeout(1500, () => req.destroy());
    };
    attempt();
  });
}

const children = [];
let shuttingDown = false;

function killTree(child) {
  if (!child || child.exitCode !== null) return;
  if (IS_WIN) {
    spawn("taskkill", ["/pid", String(child.pid), "/T", "/F"], { stdio: "ignore" });
  } else {
    try {
      child.kill("SIGTERM");
    } catch {
      // ignore
    }
  }
}

function shutdown(exitCode = 0) {
  if (shuttingDown) return;
  shuttingDown = true;
  log("SYSTEM", colors.yellow, "Stopping ACCESSMATE AI servers...");
  for (const child of children) killTree(child);
  setTimeout(() => process.exit(exitCode), 600);
}

process.on("SIGINT", () => shutdown(0));
process.on("SIGTERM", () => shutdown(0));

async function main() {
  console.log(`\n${colors.bold}ACCESSMATE AI — Single Localhost Dev Launcher${colors.reset}\n`);

  if (runBackend) {
    const pythonExe = findBackendPython();
    if (!pythonExe) {
      log(
        "BACKEND",
        colors.red,
        "Python virtualenv not found at backend/.venv. Run: python -m venv backend/.venv && backend\\.venv\\Scripts\\pip install -r backend/requirements.txt"
      );
      process.exit(1);
    }

    log("BACKEND", colors.cyan, "Starting FastAPI backend on http://127.0.0.1:8000 ...");
    const backendProc = spawn(
      pythonExe,
      ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"],
      { cwd: BACKEND_DIR, stdio: ["ignore", "pipe", "pipe"], windowsHide: true }
    );
    children.push(backendProc);

    backendProc.stdout.on("data", (buf) => log("BACKEND", colors.cyan, buf));
    backendProc.stderr.on("data", (buf) => log("BACKEND", colors.cyan, buf));
    backendProc.on("exit", (code) => {
      if (!shuttingDown && code !== 0) {
        log("BACKEND", colors.red, `Backend exited unexpectedly with code ${code}. Check if port 8000 is already in use.`);
      }
    });

    const healthy = await waitForHealth("http://127.0.0.1:8000/api/health", 15000);
    if (healthy) {
      log("BACKEND", colors.green, "API ready at http://127.0.0.1:8000/api/health (docs: /docs)");
    } else {
      log("BACKEND", colors.yellow, "Backend health check timed out — frontend will still start and retry via Vite proxy.");
    }
  }

  if (runFrontend) {
    const vite = findVite();
    if (!vite) {
      log("FRONTEND", colors.red, "Vite not found in frontend/node_modules. Run: npm install --prefix frontend");
      shutdown(1);
      return;
    }

    log("FRONTEND", colors.green, "Starting Vite dev server on http://localhost:5173 ...");
    const viteJs = path.join(FRONTEND_DIR, "node_modules", "vite", "bin", "vite.js");
    const useDirectNode = fs.existsSync(viteJs);
    const frontendProc = useDirectNode
      ? spawn(process.execPath, [viteJs, "--host", "--port", "5173"], {
          cwd: FRONTEND_DIR,
          stdio: ["ignore", "pipe", "pipe"],
          windowsHide: true,
        })
      : spawn(vite, ["--host", "--port", "5173"], {
          cwd: FRONTEND_DIR,
          stdio: ["ignore", "pipe", "pipe"],
          windowsHide: true,
        });
    children.push(frontendProc);

    frontendProc.stdout.on("data", (buf) => log("FRONTEND", colors.green, buf));
    frontendProc.stderr.on("data", (buf) => log("FRONTEND", colors.yellow, buf));
    frontendProc.on("exit", (code) => {
      if (!shuttingDown) {
        log("FRONTEND", colors.red, `Frontend exited with code ${code}.`);
        shutdown(code || 0);
      }
    });
  }

  console.log(
    `\n${colors.bold}Open ACCESSMATE AI at: ${colors.green}http://localhost:5173${colors.reset} (API proxied from /api -> http://127.0.0.1:8000)\n`
  );
}

main().catch((err) => {
  log("SYSTEM", colors.red, err?.message || String(err));
  shutdown(1);
});
