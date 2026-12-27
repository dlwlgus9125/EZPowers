// board/를 하루폰이 읽는 in-use/로 올린다. 올린 판은 .publish/에 남긴다.
import { appendFileSync, cpSync, existsSync, mkdirSync, readFileSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const kept = join(root, ".publish");
const history = join(kept, "history.jsonl");

mkdirSync(kept, { recursive: true });
const number = existsSync(history)
  ? readFileSync(history, "utf8").trim().split("\n").length + 1
  : 1;
const at = Date.now();
rmSync(join(root, "in-use"), { recursive: true, force: true });
cpSync(join(root, "board"), join(root, "in-use"), { recursive: true });
cpSync(join(root, "board"), join(kept, String(number)), { recursive: true });
appendFileSync(history, `${JSON.stringify({ number, at })}\n`);
console.log(`${number}번째 판을 올렸습니다. 하루폰의 메모판 앱에 바로 보입니다.`);
