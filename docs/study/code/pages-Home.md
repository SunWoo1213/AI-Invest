# `frontend/src/pages/Home.jsx`

## 한 줄 요약

첫 화면이다. 지수 띠, 분야 칩, 관심 종목 목록, 뉴스 목록을 그린다. 무엇을 찍을지는 `utils/homeRows.js`가 정하고 이 파일은 모양만 맡는다.

이 문서는 2027-01-01의 D3 홈(`pr-design-d3/home`)에서 처음 썼다. 그 전의 모습은 "바뀐 역사"에 짧게 적는다.

## 생긴 계기

- 설계서 `docs/harness/records/project/design-d3-home-plan-2027-01-01.md`(시안 A).
- 기록 `docs/harness/records/project/design-d3-home-2027-01-01.md`.

## 구성 요소

### 1. 모양의 이름들 (`:13-18`)

```js
const DIRECTION_LABEL = { rise: '상승', fall: '하락' };
const PILL_FILL = { rise: 'bg-rise-soft', fall: 'bg-fall-soft', flat: 'bg-surface-inset' };
const ROW_HOVER = 'transition-colors hover:bg-surface-inset focus-visible:-outline-offset-2';
```

- `PILL_FILL`: 등락 알약의 바탕. 글자색은 `PriceChange`가 방향으로 정한다. 세 쌍(`rise`/`rise-soft`, `fall`/`fall-soft`, `flat`/`surface-inset`)이 모두 대비 검사에 있다.
- `ROW_HOVER`: 줄과 칸에 마우스를 올렸을 때와 초점이 갔을 때.
  - `hover:bg-surface-inset`을 쓴 까닭: 공용의 `CARD_INTERACTIVE`는 `surface-raised`로 바꾸는데, 라이트에서 `surface-raised`와 `surface`는 둘 다 흰색이다. 카드 안의 줄에서는 바뀌는 것이 없다.
  - `focus-visible:-outline-offset-2`: 카드가 `overflow-hidden`이라 바깥으로 그리는 기본 초점 테두리(`index.css`의 `outline-offset: 2px`)가 가장자리에서 잘린다. 안쪽으로 그린다.
- 클래스 글자를 통째로 적는다. `` `bg-${direction}-soft` ``처럼 이어 붙이면 Tailwind가 그 이름을 찾지 못해 CSS를 만들지 않는다.

### 2. `Change` (`:20-28`)

등락 글자 앞에 화면에는 보이지 않는 "상승"이나 "하락"을 둔다(`sr-only`). `flat`에는 두지 않는다. 지수 칸(작은 글자)과 관심 종목 줄(알약)이 함께 쓴다. 알약의 모양은 부르는 쪽이 `className`으로 준다.

### 3. `FavoriteRow` (`:30-63`)

줄의 내용은 같고 껍데기만 다르다. `row.href`가 있으면 `Link`, 없으면(`제공 종료`) `div`다.

- 별은 `aria-hidden="true"`다. 장식이고 누를 수 없다(설계 4.5절).
- 이름은 `span`이다. 줄 전체가 링크 하나라서 그 안에 제목(`h3`)이나 단추를 넣지 않는다.
- 이름 칸은 `min-w-0 flex-1`과 `truncate`, 가격과 알약은 `shrink-0`이다. 좁은 화면에서 이름이 줄어들고 숫자는 줄지 않는다.
- 알약은 `inline-block w-20 text-right`다. 폭이 같아야 위아래 줄의 가격이 세로로 맞는다. 등락이 없는 줄(`KRW=X`)에는 같은 폭의 빈 칸을 둔다.
- 오른쪽에 오는 것은 셋 가운데 하나다: "제공 종료", "시세 없음", 가격과 알약.

### 4. `NewsRow` (`:65-86`)

`item.link`가 있으면 새 탭으로 여는 `<a>`, 없으면 `<div>`다. 전에는 링크가 없어도 `href="#"`인 링크였다. 제목은 두 줄까지(`line-clamp-2`), 그 아래가 "출처 · 자산"이다.

### 5. `Home` (`:88-240`)

- **저장소 읽기 (`:92-97`).** 모두 셀렉터로 읽는다(`useFavoriteStore((state) => state.favorites)`). 저장소 전체를 받으면 `syncError` 같은 다른 값이 바뀔 때도 홈이 다시 그려진다.
- **줄 만들기 (`:99-106`).** `useMemo`로 `buildIndexCells`, `buildFavoriteRows`를 부른다.
- **시세와 뉴스 받기 (`:109-147`).** 바꾸지 않았다. 시세 요청이 실패하면 `marketData`가 `null`로 남고, 칸과 줄은 "시세 없음"이 된다.
- **불러오는 중 (`:149-151`).** 바꾸지 않았다.
- **지수 띠 (`:154-172`).** `Card` 하나 안의 `ul`. 좁으면 두 칸(`grid-cols-2`), `lg`부터 네 칸. 칸마다 오른쪽과 아래에 선을 긋고 `ul`을 1px씩 밀어(`-mb-px -mr-px`) 가장자리 선을 카드 밖으로 내보낸다. 카드가 `overflow-hidden`이라 잘린다.
- **분야 칩 (`:174-186`).** `groups.filter((group) => group.menu)`. `Header.jsx`와 같은 식이다. 묶음이 없으면(카탈로그 실패) `nav`를 그리지 않는다.
- **두 단 (`:188-238`).** `lg`부터 두 단. 관심 종목이 먼저다.
- **관심 종목의 세 상태 (`:195-211`).** 줄이 있으면 목록. 없고 `isSyncing`이면 문장 없는 빈 카드(`aria-busy`). 없고 맞추는 중도 아니면 안내 문장. 로그인한 사람이 새 기기에서 열면 서버 값이 조금 늦게 오는데, 그 사이에 "관심 종목이 없습니다"가 번쩍이지 않게 한다(설계 4.4절).

## 쓰는 곳

`App.jsx`의 `/` 경로.

## 바뀐 역사

- `8e7550e` (2026-12-30, D2): 색을 역할로 옮겼다. 지수 카드 넷(큰 카드, `Card onClick`)과 뉴스 카드 여덟.
- `0738ab5` (2027-01-01): 방향 계산을 `changeDirection`으로 뺐다(0% 버그).
- `9d6f69a` (2027-01-01, D3): 지금의 구성. `useNavigate`, `getUiCategory`, `formatPrice`, `formatPercent`, `CARD_INTERACTIVE`를 더는 쓰지 않는다.

그 전의 역사는 이 문서에서 다루지 않는다(`git log -- frontend/src/pages/Home.jsx`).

## 알려진 한계

- 실제 앱에서 본 기록이 이 문서를 쓸 때는 없다(기록 5절 "하지 않은 확인").
- 시세 요청이 실패해도 알리는 문장이 없다. 칸이 "시세 없음"으로만 보인다.
- 같은 지수가 띠에서는 `/market/`, 관심 종목에서는 `/detail/`로 간다(설계 4.2절).
- 마우스를 올린 줄에서는 `flat` 알약의 바탕이 줄의 바탕과 같아진다.
- 뉴스 링크가 새 탭으로 열린다는 안내가 없다.
- 화면을 그려 보는 테스트가 없다.

## 고칠 때 볼 것

- 링크인 줄 안에 단추나 링크를 넣지 않는다. 별을 누를 수 있게 하려면 줄의 구조부터 바꿔야 한다.
- 줄이나 칸의 바탕을 바꾸면 그 위에 놓이는 글자 역할의 쌍이 `tokens.contrast.test.js`에 있는지 본다.
- `overflow-hidden`을 빼면 모서리에서 줄의 바탕이 삐져나온다. `-outline-offset-2`를 빼면 초점 테두리가 잘린다. 둘은 짝이다.
- 분야 칩의 목록을 바꾸면 `Header.jsx`도 함께 바꾼다.
- 보이는 글자("관심 종목", "제공 종료", 빈 상태 문장)를 바꾸면 검증 스킬 문서 `favorites.md`, `not-provided.md`의 선택자가 깨진다.

## 검수할 때 볼 것

- 누를 수 있는 것이 모두 `a`나 `button`인가? `div onClick`이 없는가?
- 링크의 이름(안의 글자 전체)을 소리 내어 읽으면 뜻이 통하는가?
- 좁은 화면에서 줄어드는 칸과 줄어들지 않는 칸이 정해져 있는가?
- 색만으로 알리는 것이 없는가?

## 스스로 답해 볼 질문

1. `CARD_INTERACTIVE`를 줄에 쓰면 라이트 모드에서 왜 아무것도 바뀌지 않나?
2. 지수 띠의 칸이 다섯이 되면 선은 어떻게 그려지나?
3. `isSyncing`을 보지 않으면 어떤 사람이 어떤 순간에 무엇을 보게 되나?
