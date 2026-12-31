#!/usr/bin/env node
// 无第三方依赖的 Tauri MCP bridge WebSocket 客户端：Node 22+ 全局 WebSocket。
import fs from "node:fs";
import path from "node:path";

const usage = `Usage:
  mcp-bridge.mjs exec <script> [--port 9223] [--window main] [--timeout 30000]
  mcp-bridge.mjs shot <out.png> [--port 9223] [--window main] [--timeout 60000]
  mcp-bridge.mjs call <command> [jsonArgs] [--port 9223] [--timeout 30000]`;

const argv = process.argv.slice(2);
const flags = { port: "9223", window: "main", timeout: "30000" };
const positional = [];
for (let i = 0; i < argv.length; i++) {
  const arg = argv[i];
  if (arg === "--port" || arg === "--window" || arg === "--timeout") {
    if (argv[i + 1] === undefined) {
      console.error(`missing value for ${arg}`);
      process.exit(64);
    }
    flags[arg.slice(2)] = argv[++i];
  } else if (arg.startsWith("--")) {
    console.error(`unknown option: ${arg}`);
    console.error(usage);
    process.exit(64);
  } else {
    positional.push(arg);
  }
}

const [mode, ...rest] = positional;
if (!mode || !["exec", "shot", "call"].includes(mode)) {
  console.error(usage);
  process.exit(64);
}
if (typeof globalThis.WebSocket !== "function") {
  console.error("Node 22+ is required (global WebSocket is unavailable)");
  process.exit(66);
}

const port = Number(flags.port);
if (!Number.isInteger(port) || port <= 0) {
  console.error(`invalid --port: ${flags.port}`);
  process.exit(64);
}
const timeoutMs = Number(flags.timeout);
const id = `mcp-${Date.now()}-${Math.random().toString(16).slice(2)}`;

function request(command, args) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(`ws://127.0.0.1:${port}`);
    const timer = setTimeout(() => {
      try { ws.close(); } catch {}
      reject(new Error(`bridge timeout after ${timeoutMs}ms`));
    }, timeoutMs);
    ws.onopen = () => ws.send(JSON.stringify({ id, command, args }));
    ws.onmessage = (event) => {
      let msg;
      try { msg = JSON.parse(event.data); } catch { return; }
      if (msg.id !== id) return;
      clearTimeout(timer);
      ws.close();
      resolve(msg);
    };
    ws.onerror = () => {
      clearTimeout(timer);
      reject(new Error(`cannot connect to ws://127.0.0.1:${port}`));
    };
  });
}

function fail(msg) {
  console.error(msg.error ? `${msg.error}\n${JSON.stringify(msg, null, 2)}` : JSON.stringify(msg, null, 2));
  process.exit(2);
}

try {
  if (mode === "exec") {
    const script = rest[0];
    if (!script) { console.error("exec requires a script string"); process.exit(64); }
    const msg = await request("execute_js", { script, windowLabel: flags.window });
    if (!msg.success) fail(msg);
    console.log(typeof msg.data === "string" ? msg.data : JSON.stringify(msg.data, null, 2));
  } else if (mode === "shot") {
    const out = rest[0];
    if (!out) { console.error("shot requires an output path"); process.exit(64); }
    const msg = await request("capture_native_screenshot", { format: "png", windowLabel: flags.window });
    if (!msg.success) fail(msg);
    const info = msg.data;
    const dataUrl = info && (info.dataUrl || (info.data && info.data.dataUrl));
    if (typeof dataUrl !== "string" || !dataUrl.startsWith("data:image/")) {
      fail({ error: "bridge returned no image dataUrl", response: msg });
    }
    const bytes = Buffer.from(dataUrl.replace(/^data:image\/png;base64,/, ""), "base64");
    fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
    fs.writeFileSync(out, bytes);
    console.log(JSON.stringify({ out, bytes: bytes.length, ...info, dataUrl: undefined }));
  } else {
    const [command, argsText] = rest;
    if (!command) { console.error("call requires a bridge command"); process.exit(64); }
    let args = {};
    if (argsText) {
      try { args = JSON.parse(argsText); } catch (e) {
        console.error(`invalid jsonArgs: ${e.message}`);
        process.exit(64);
      }
    }
    const msg = await request(command, args);
    console.log(JSON.stringify(msg, null, 2));
    if (!msg.success) process.exit(2);
  }
} catch (error) {
  console.error(error && error.message ? error.message : String(error));
  process.exit(1);
}
