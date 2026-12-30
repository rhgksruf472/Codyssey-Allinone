# c1_1-1 나를 소개하는 웹페이지 처음부터 만들기

| 항목 | 내용 |
|---|---|
| 배포 URL | https://rhgksruf472.github.io/portfolio/ |
| 저장소 | https://github.com/rhgksruf472/portfolio |
| 과제 원문 | [codyssey.md](codyssey.md) |
| 사용 기술 | HTML, CSS, JavaScript, GitHub REST API |
| 확인 결과 | 배포 주소에서 자동 테스트 48개 통과 (2026-12-30, [로그](logs/browser-test-deployed.txt)) |
| 보너스 | 이번 제출에는 포함하지 않음 |

기능 설명, 기준값, 스크린샷은 [portfolio 저장소의 README](https://github.com/rhgksruf472/portfolio#readme)에 있습니다.

## 과제 목표와 근거

| 과제 목표 | 볼 곳 |
|---|---|
| 시맨틱 태그와 구조 설계 | [index.html](https://github.com/rhgksruf472/portfolio/blob/main/index.html)의 `header`, `nav`, `main`, `section`, `footer` |
| Flexbox와 Grid의 선택 | [style.css](https://github.com/rhgksruf472/portfolio/blob/main/css/style.css) 4번(네비, Flexbox)과 7번(카드, Grid) |
| `querySelector`와 `addEventListener` | [main.js](https://github.com/rhgksruf472/portfolio/blob/main/js/main.js) 2번, 3번, 4번 |
| 화살표 함수, 구조분해 할당, `map`/`filter` | main.js 6번 `createCard`, `renderProjects`(`map`), `loadProjects`(`filter`) |
| `fetch`, `async/await`, 상태별 화면 | main.js 6번 `loadProjects`, `renderProjects` |
| 이벤트 → 상태 → 화면 | main.js 1번 `state`와 `render`로 시작하는 함수들 |

## 로그

| 파일 | 내용 |
|---|---|
| [browser-test-local.txt](logs/browser-test-local.txt) | 배포 전 로컬 테스트 |
| [browser-test-deployed.txt](logs/browser-test-deployed.txt) | 배포 주소 테스트와 실제 API 확인 |
