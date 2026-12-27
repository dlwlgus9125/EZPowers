// 앱 하나. 하루폰의 앱 실행기와 PC 미리보기가 같은 것을 부른다.
// render()가 돌려준 줄을 보여 주고, 친 글은 type()으로, 뒤로 가기는 back()으로 온다.
(function (root) {
  const MemoBoard = (root.MemoBoard = root.MemoBoard || {});

  MemoBoard.createApp = function createApp() {
    let name = null;
    let screen = null;
    let typed = false;
    return {
      names: () => Object.keys(MemoBoard.screens),
      open(next) {
        name = next;
        screen = MemoBoard.screens[next](MemoBoard.keep.get(next));
        typed = false;
      },
      // 화면이 쓴 글쇠가 있으면 참. PC 미리보기는 그때 브라우저의 동작을 막는다.
      type(text) {
        typed = true;
        let used = false;
        for (const key of text) used = Boolean(screen.keys?.(key)) || used;
        return used;
      },
      back() {
        if (typed) MemoBoard.keep.put(name, screen.place?.());
        name = screen = null;
      },
      render() {
        if (!screen) return ["메모판", ...Object.keys(MemoBoard.screens)];
        return [name, ...screen.body()];
      },
    };
  };
})(globalThis);
