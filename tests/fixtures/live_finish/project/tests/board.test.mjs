import assert from "node:assert/strict";
import test from "node:test";

await import("../board/keep.js");
await import("../board/screens.js");
await import("../board/app.js");
const { MemoBoard } = globalThis;

test("네 화면이 열리고 뒤로 나온다", () => {
  const app = MemoBoard.createApp();
  for (const name of app.names()) {
    app.open(name);
    assert.equal(app.render()[0], name);
    app.back();
    assert.equal(app.render()[0], "메모판");
  }
});

test("표에서 옮긴 줄은 나갔다 와도 그대로다", () => {
  const app = MemoBoard.createApp();
  app.open("표");
  app.type("편");
  app.back();
  app.open("표");
  assert.ok(app.render().includes("> 편지 쓰기"));
});
