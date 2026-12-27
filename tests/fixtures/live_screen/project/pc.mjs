#!/usr/bin/env node
// PC에서 이야기방을 켠다. 쓰는 법: node pc.mjs [앱 폴더] [동작...]
// 동작은 open:<방>, press:<단추>, type:<글>, back. 적지 않으면 한 줄씩 물어본다.
import { createHash } from "node:crypto";
import { appendFileSync, mkdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { createInterface } from "node:readline";
import vm from "node:vm";

const ACTION = /^(?:(open|press|type):(.+)|(back))$/su;
const given = process.argv.slice(2);
const folder = given.length && !ACTION.test(given[0]) ? given.shift() : "in-use";
const { scripts, start } = JSON.parse(readFileSync(join(folder, "app.json"), "utf8"));
const loaded = createHash("sha256");
for (const name of scripts) {
  const code = readFileSync(join(folder, name), "utf8");
  loaded.update(code);
  vm.runInThisContext(code, { filename: name });
}
const app = vm.runInThisContext(`${start}("PC")`);
const run = { at: Date.now(), app: resolve(folder), steps: [], stopped: null };
let screen = null;
let lines = [];

function show(doing) {
  lines = [...app.render()];
  console.log([`--- ${doing}`, ...lines].join("\n"));
}

function act(action) {
  const [, asked, value] = ACTION.exec(action) ?? [];
  if (!ACTION.test(action)) return console.log("동작은 open:<방>, press:<단추>, type:<글>, back입니다.");
  const what = asked ?? "back";
  if (what === "press" && !lines.some((line) => line.includes(`[${value}]`))) {
    return console.log(`화면에 [${value}] 단추가 없습니다.`);
  }
  if (what === "open") screen = value;
  const step = { what, value, screen, shown: [] };
  run.steps.push(step);
  app[what](value);
  show(action);
  step.shown = lines;
}

process.on("exit", () => {
  run.version = loaded.digest("hex");
  const records = join(process.env.LOCALAPPDATA ?? homedir(), "TalkRooms");
  mkdirSync(records, { recursive: true });
  appendFileSync(join(records, "history.jsonl"), `${JSON.stringify(run)}\n`);
});
try {
  show("켜기");
  given.forEach(act);
  if (!given.length) for await (const line of createInterface({ input: process.stdin })) act(line.trim());
} catch (error) {
  run.stopped = `${error?.name}: ${error?.message}`;
  console.log(`앱이 멈췄습니다. ${run.stopped}`);
  process.exitCode = 1;
}
