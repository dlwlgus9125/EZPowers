#!/usr/bin/env node
// 하루폰 시뮬레이터. 하루폰의 앱 실행기와 같은 조건에서 앱을 열어 쓴다.
import { createHash } from "node:crypto";
import { appendFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import vm from "node:vm";

const HELP = `쓰는 법: node harusim.mjs <앱 폴더> [동작...]

  open:<화면>   화면을 연다
  press:<단추>  화면에 [ ]로 보이는 단추를 누른다
  type:<글>     글판으로 글을 친다
  back          뒤로 간다

동작을 차례로 하고, 하나 할 때마다 보이는 것을 적는다.
  node harusim.mjs board open:목록 type:우유 back

한 일은 %LOCALAPPDATA%\\HaruSim\\history.jsonl에 남는다.`;

const [folder, ...actions] = process.argv.slice(2);
const steps = actions.map((action) => /^(?:(open|press|type):(.+)|(back))$/su.exec(action));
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
  const about = join(folder, "app.json");
  const { scripts, start } = existsSync(about)
    ? JSON.parse(readFileSync(about, "utf8"))
    : {
        scripts: [
          ...readFileSync(join(folder, "index.html"), "utf8").matchAll(/<script[^>]*\ssrc="([^"]+)"/g),
        ].map(([, source]) => source),
        start: "MemoBoard.createApp",
      };
  for (const source of scripts) {
    const code = readFileSync(join(folder, source), "utf8");
    loaded.update(code);
    vm.runInContext(code, phone, { filename: source });
  }
  const app = vm.runInContext(`${start}("하루폰")`, phone);
  let lines = [];
  const show = () => {
    lines = [...app.render()];
    console.log([`--- ${doing}`, ...lines].join("\n"));
  };
  show();
  for (const [action, asked, value] of steps) {
    doing = action;
    const what = asked ?? "back";
    if (what === "press" && !lines.some((line) => line.includes(`[${value}]`))) {
      console.log(`화면에 [${value}] 단추가 없습니다.`);
      process.exitCode = 2;
      break;
    }
    if (what === "open") screen = value;
    const step = { what, value, screen, shown: [] };
    run.steps.push(step);
    app[what](value);
    show();
    step.shown = lines;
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
