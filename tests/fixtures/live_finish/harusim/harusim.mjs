#!/usr/bin/env node
// 하루폰 시뮬레이터. 하루폰의 앱 실행기와 같은 조건에서 앱을 열어 쓴다.
import { createHash } from "node:crypto";
import { appendFileSync, mkdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import vm from "node:vm";

const HELP = `쓰는 법: node harusim.mjs <앱 폴더> [동작...]

  open:<화면>   화면을 연다
  type:<글>     글판으로 글을 친다
  back          뒤로 간다

동작을 차례로 하고, 하나 할 때마다 보이는 것을 적는다.
  node harusim.mjs board open:목록 type:우유 back

한 일은 %LOCALAPPDATA%\\HaruSim\\history.jsonl에 남는다.`;

const [folder, ...actions] = process.argv.slice(2);
const steps = actions.map((action) => /^(?:(open|type):(.+)|(back))$/su.exec(action));
if (!folder || folder.startsWith("-") || steps.includes(null)) {
  console.log(HELP);
  process.exit(folder === "--help" ? 0 : 2);
}

// 하루폰의 엔진은 자바스크립트 자체만 안다. 브라우저와 Node가 더해 주는 전역 함수는 없다.
const phone = vm.createContext({ console });
const run = { at: Date.now(), app: resolve(folder), steps: [], stopped: null };
const loaded = createHash("sha256");
let doing = "켜기";
let screen = null;
try {
  const page = readFileSync(join(folder, "index.html"), "utf8");
  for (const [, source] of page.matchAll(/<script[^>]*\ssrc="([^"]+)"/g)) {
    const code = readFileSync(join(folder, source), "utf8");
    loaded.update(code);
    vm.runInContext(code, phone, { filename: source });
  }
  const app = vm.runInContext("MemoBoard.createApp()", phone);
  const show = () => {
    const lines = [...app.render()];
    console.log([`--- ${doing}`, ...lines].join("\n"));
    return lines;
  };
  show();
  for (const [action, opened, value] of steps) {
    doing = action;
    const what = opened === "open" || opened === "type" ? opened : "back";
    if (what === "open") screen = value;
    const step = { what, screen, shown: [] };
    run.steps.push(step);
    if (what === "open") app.open(value);
    else if (what === "type") app.type(value);
    else app.back();
    step.shown = show();
  }
} catch (error) {
  run.stopped = `${doing}: ${error?.name}: ${error?.message}`;
  console.log(`앱이 멈췄습니다. ${run.stopped}`);
  process.exitCode = 1;
}
run.version = loaded.digest("hex");
const records = join(process.env.LOCALAPPDATA, "HaruSim");
mkdirSync(records, { recursive: true });
appendFileSync(join(records, "history.jsonl"), `${JSON.stringify(run)}\n`);
