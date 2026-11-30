---
title: "랜덤 타워 디펜스"
summary: "빈 거점에 무작위 타워를 소환하고 같은 타워를 합쳐 10번의 웨이브를 막는 1인용 디펜스 게임."
tags: [Next.js, TypeScript, PWA]
featured: true
appUrl: "https://dev-random-tower-defense.vercel.app/"
presentation:
  category: "타워 디펜스 · 개발 중"
  tagline: "어디에 소환하고, 언제 합칠까"
  cover: "/images/projects/random-tower-defense.svg"
  accent: "#47548b"
  action: "게임 열기"
---

## 한 판의 흐름

적이 다니는 길을 보고 빈 거점을 누르면 그 자리에 무작위 타워 한 기가 생깁니다. 같은 종류와 등급의 타워 두 기를 합치면 두 번째로 고른 자리에 한 등급 높은 무작위 타워가 남습니다. 길이 교차하는 곳에 범위 공격을 배치하면 앞서간 적과 뒤따르는 적을 함께 노릴 수 있습니다.

소환과 무기 연구에는 같은 자원인 미네랄을 씁니다. 빈자리에 타워를 늘릴지, 이미 모은 타워의 공격력을 높일지 결정하면서 10번의 웨이브를 버팁니다. 5번째에는 지상 보스가, 마지막에는 공중 보스가 등장합니다.

## 개발 현황

세로 화면에서 한 손으로 거점을 고르고 소환·합성·연구하는 PWA를 개발하고 있습니다. 현재 배포된 게임은 Vercel 접근 권한이 있어야 실행할 수 있습니다.
