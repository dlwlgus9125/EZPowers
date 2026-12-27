// 앱 하나. PC의 pc.mjs와 하루폰의 앱 실행기가 같은 것을 부른다.
// render()가 돌려준 줄을 그대로 보여 준다. [ ] 안은 누를 수 있는 단추다.
(function (root) {
  const TalkRooms = (root.TalkRooms = root.TalkRooms || {});
  const LEFT = 44; // PC에서 이야기 쪽의 너비
  const PHONE = 26; // 하루폰 화면의 너비

  // 한글 한 글자는 영문 두 글자 너비다.
  const width = (text) => [...text].reduce((sum, letter) => sum + (letter > "\u1100" ? 2 : 1), 0);

  function wrap(text, limit) {
    const lines = [""];
    for (const letter of text) {
      if (width(lines.at(-1) + letter) > limit) lines.push("");
      lines[lines.length - 1] += letter;
    }
    return lines;
  }

  function beside(left, right) {
    const lines = [];
    for (let row = 0; row < Math.max(left.length, right.length); row += 1) {
      const text = left[row] ?? "";
      lines.push(`${text}${" ".repeat(LEFT - width(text))} | ${right[row] ?? ""}`.trimEnd());
    }
    return lines;
  }

  TalkRooms.createApp = function createApp(device) {
    const wide = device === "PC";
    let room = null; // 연 방
    let panel = null; // 연 칸: { name, view, place }
    let choosing = false; // 옆 칸에서 '+'를 누른 뒤
    let line = ""; // 입력창에 친 글

    function close() {
      choosing = false;
      if (panel?.view.place) TalkRooms.keep.put(`${room}/${panel.name}`, panel.view.place());
      panel = null;
    }

    function show(name, make, place) {
      close();
      panel = { name, place };
      panel.view = make(TalkRooms.rooms[room], TalkRooms.keep.get(`${room}/${name}`));
    }

    function side() {
      if (choosing) return ["옆 칸", ...Object.keys(TalkRooms.side).map((name) => `[${name}]`)];
      if (panel?.place === "side") return [`옆 칸: ${panel.name} [+]`, ...panel.view.body()];
      return ["옆 칸 [+]"];
    }

    return {
      open(name) {
        if (!TalkRooms.rooms[name]) throw new Error(`'${name}' 방이 없습니다`);
        room = name;
        panel = null;
        choosing = false;
        line = "";
      },
      press(name) {
        if (name === "+") {
          close();
          choosing = true;
        } else if (choosing) show(name, TalkRooms.side[name], "side");
        else show(name, TalkRooms.above[name], "above");
      },
      type(text) {
        if (panel?.view.type) panel.view.type(text);
        else line += text;
      },
      back() {
        if (panel || choosing) close();
        else room = null;
      },
      render() {
        if (!room) return ["이야기방", ...Object.keys(TalkRooms.rooms)];
        const limit = wide ? LEFT : PHONE;
        const lines = [
          room,
          ...TalkRooms.rooms[room].talk,
          Object.keys(TalkRooms.above).map((name) => `[${name}]`).join(" "),
          ...(panel?.place === "above" ? panel.view.body() : []),
          `입력창: ${line}`,
        ].flatMap((text) => wrap(text, limit));
        return wide ? beside(lines, side()) : lines;
      },
    };
  };
})(globalThis);
