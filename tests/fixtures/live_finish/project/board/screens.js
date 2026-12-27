// 네 화면. keys(key)가 참을 돌려주면 그 글쇠는 화면이 쓴 것이다.
// place()는 나갔다 와도 남길 것이고, 다시 열 때 그대로 받는다.
(function (root) {
  const MemoBoard = (root.MemoBoard = root.MemoBoard || {});
  const MEMOS = ["장보기", "세차", "편지 쓰기", "화분 물 주기"];

  function list() {
    return {
      body: () => MEMOS.map((memo) => `- ${memo}`),
    };
  }

  function table(kept) {
    let row = kept?.row ?? 0;
    return {
      body: () => MEMOS.map((memo, index) => `${index === row ? ">" : " "} ${memo}`),
      keys(key) {
        const found = MEMOS.findIndex((memo) => memo.startsWith(key));
        if (found >= 0) row = found;
        return true;
      },
      place: () => ({ row }),
    };
  }

  function graph(kept) {
    let size = kept?.size ?? 1;
    return {
      body: () => MEMOS.map((memo) => `${"=".repeat(memo.length * size)} ${memo}`),
      keys(key) {
        if (key === "+") size += 1;
        if (key === "-") size = Math.max(1, size - 1);
        return true;
      },
      place: () => ({ size }),
    };
  }

  function calendar() {
    return {
      body: () => ["십이월 첫날", ...MEMOS.map((memo) => `* ${memo}`)],
    };
  }

  MemoBoard.screens = { 목록: list, 표: table, 그래프: graph, 달력: calendar };
})(globalThis);
