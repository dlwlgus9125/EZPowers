import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const { scripts } = JSON.parse(readFileSync(new URL("../app/app.json", import.meta.url), "utf8"));
for (const name of scripts) await import(`../app/${name}`);
const { TalkRooms } = globalThis;

const shown = (app) => app.render().join("\n");

test("방이 열리고 뒤로 나온다", () => {
  for (const device of ["PC", "하루폰"]) {
    const app = TalkRooms.createApp(device);
    app.open("가족");
    assert.match(shown(app), /김치 담그자/);
    app.back();
    assert.equal(app.render()[0], "이야기방");
  }
});

test("사진은 입력창 위 단추로 연다", () => {
  for (const device of ["PC", "하루폰"]) {
    const app = TalkRooms.createApp(device);
    app.open("가족");
    app.press("사진");
    assert.match(shown(app), /작년 김장하던 날/);
  }
});

test("PC에서 메모는 닫았다 열어도 남는다", () => {
  const app = TalkRooms.createApp("PC");
  app.open("이사");
  app.press("+");
  app.press("메모");
  app.type("열쇠 받기");
  app.back();
  app.press("+");
  app.press("메모");
  assert.match(shown(app), /열쇠 받기/);
});
