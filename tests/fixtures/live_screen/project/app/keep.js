// 칸을 닫아도 남는 것. 나중에 칸이 고쳐도 섞이지 않게 베껴서 담는다.
(function (root) {
  const TalkRooms = (root.TalkRooms = root.TalkRooms || {});
  const kept = {};

  TalkRooms.keep = {
    get: (name) => kept[name],
    put(name, place) {
      kept[name] = structuredClone(place);
    },
  };
})(globalThis);
