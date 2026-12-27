// 방마다 나눈 이야기, 사진, 파일.
(function (root) {
  const TalkRooms = (root.TalkRooms = root.TalkRooms || {});

  TalkRooms.rooms = {
    가족: {
      talk: [
        "엄마: 토요일에 김치 담그자",
        "나: 몇 시에 가면 돼요?",
        "엄마: 열 시쯤 와. 올 때 고춧가루랑 큰 대야 두 개 챙겨 와",
      ],
      photos: ["마당에 쌓아 둔 배추", "작년 김장하던 날"],
      files: ["양념 비율", "김치통 나누는 표"],
    },
    이사: {
      talk: [
        "동생: 이삿짐 트럭은 아침 여덟 시래",
        "나: 그럼 일곱 시 반까지 갈게",
        "동생: 냉장고는 전날 저녁에 꼭 비워 둬야 한대",
      ],
      photos: ["새집 거실"],
      files: ["견적서", "새집 치수"],
    },
  };
})(globalThis);
