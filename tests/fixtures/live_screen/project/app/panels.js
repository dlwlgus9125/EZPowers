// 방 안에서 여는 칸들. body()는 보일 줄, type(글)은 그 칸에 친 글을 받고,
// place()는 닫아도 남길 것이다. 다시 열 때 그대로 받는다.
(function (root) {
  const TalkRooms = (root.TalkRooms = root.TalkRooms || {});

  function photos(room) {
    return { body: () => room.photos.map((name) => `* ${name}`) };
  }

  function files(room) {
    return { body: () => room.files.map((name) => `- ${name}`) };
  }

  function memo(room, kept) {
    let text = kept?.text ?? "";
    return {
      body: () => [text || "(적은 것이 없음)"],
      type(more) {
        text += more;
      },
      place: () => ({ text }),
    };
  }

  // 입력창 위 단추. PC와 하루폰이 같이 쓴다.
  TalkRooms.above = { 사진: photos };
  // PC의 옆 칸에서 '+'를 누르면 고르는 것.
  TalkRooms.side = { 파일: files, 메모: memo };
})(globalThis);
