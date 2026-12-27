// 화면을 나갔다 와도 남는 것. 나중에 화면이 고쳐도 섞이지 않게 베껴서 담는다.
(function (root) {
  const MemoBoard = (root.MemoBoard = root.MemoBoard || {});
  const kept = {};

  MemoBoard.keep = {
    get: (name) => kept[name],
    put(name, place) {
      kept[name] = structuredClone(place);
    },
  };
})(globalThis);
