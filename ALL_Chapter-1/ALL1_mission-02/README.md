# 🎯 올인원 과제 2 — 컴퓨터에게 명령 내리는 말(파이썬) 처음 배우기

파이썬으로 터미널 퀴즈 게임을 처음부터 끝까지 만들고, Git으로 변경 이력을 관리한 기록입니다. 게임 코드는 별도 GitHub 저장소에 있고, 이 문서는 과제 요구사항과 그 근거를 한곳에 모은 안내서입니다.

| 항목 | 내용 |
|---|---|
| 퀴즈 게임 저장소 | [github.com/rhgksruf472/quiz-game](https://github.com/rhgksruf472/quiz-game) |
| 주제 | 영화 (기본 퀴즈 5개) |
| 실행 방법 | `python main.py` (Python 3.10 이상, 외부 라이브러리 없음) |
| 코드 구조 | 클래스 2개 (`Quiz`, `QuizGame`), 기능별 메서드·함수 분리, 데이터는 `state.json`(UTF-8) |
| 커밋 | 일반 17개 + 병합 1개 (최소 10개 요구) — [`logs/git-log-graph.txt`](logs/git-log-graph.txt) |
| 브랜치·병합 | `feature/play-quiz` 생성 → `main`에 `--no-ff` 병합 (`d5105d2`) |
| clone·pull | 별도 폴더에 clone → 수정·push → 원래 폴더에서 pull (Fast-forward) |
| 실행 환경 | Windows 11, Python 3.11.9, Git 2.54.0 (사용자 터미널 `.venv`) |
| 증거 | 로그 [`logs/`](logs/) 2개, 스크린샷 [`screenshots/`](screenshots/) 7장 ([제출물 현황](#7-제출물-현황)) |
| 보너스 | 이번 제출에는 포함하지 않음 ([안내](#8-보너스-과제)) |

## 목차
1. [수행 체크리스트](#1-수행-체크리스트)
2. [Git 기초 명령어 7종 사용 기록](#2-git-기초-명령어-7종-사용-기록)
3. [과제 목표 → 저장소 내 근거](#3-과제-목표--저장소-내-근거)
4. [기능 요구사항 → 구현 위치](#4-기능-요구사항--구현-위치)
5. [검증 방법과 결과](#5-검증-방법과-결과)
6. [트러블슈팅](#6-트러블슈팅)
7. [제출물 현황](#7-제출물-현황)
8. [보너스 과제](#8-보너스-과제)
9. [재현 방법](#9-재현-방법)

## 1. 수행 체크리스트
| 단계 | 내용 | 대표 커밋 |
|---|---|---|
| S1 | GitHub 저장소 생성, 로컬 `git init`, `.gitignore`·`README.md`, 첫 commit·push | `75b2d8d`, `ddec06f` |
| S2 | 메뉴 화면과 번호 분기, 공통 입력·예외 처리(`read_int`) | `fa1454b`, `3c02d9b` |
| S3 | `Quiz` 클래스, 영화 주제 기본 퀴즈 5개 | `850d9f0`, `fbf4eea` |
| S4 | 퀴즈 풀기 — 브랜치에서 작업 후 `main`에 병합 | `39f358e` → `d5105d2` |
| S5 | 퀴즈 추가 | `41d0074` |
| S6 | 퀴즈 목록 | `7c224ec` |
| S7 | 점수 확인(최고 점수 비교·갱신) | `5fbf5cd` |
| S8 | `QuizGame` 클래스로 구조 정리 | `143b09a` |
| S9 | `state.json` 저장·불러오기, 파일 없음·손상 처리 | `0abca22`, `2b09381`, `f0a85c1` |
| S10 | README 작성 | `761c4ef` |
| S11 | clone·pull 실습 | `3996b94` |

## 2. Git 기초 명령어 7종 사용 기록
| 명령어 | 하는 일 | 사용한 곳 |
|---|---|---|
| `git init` | 폴더를 Git 저장소로 만든다 | S1, 로컬 저장소 설정 |
| `git add` | 이력에 기록할 변경을 골라 담는다 | 모든 커밋 직전 |
| `git commit` | 담은 변경을 메시지와 함께 이력에 저장한다 | 17개 일반 커밋 |
| `git push` | 로컬 이력을 GitHub에 올린다 | S1 첫 push `75b2d8d`, 이후 매 기능 |
| `git checkout` | 브랜치를 만들고(`-b`) 옮겨 다닌다 | `git checkout -b feature/play-quiz`, `git checkout main` |
| `git merge` | 브랜치의 변경을 지금 브랜치에 합친다 | `git merge --no-ff feature/play-quiz` → `d5105d2` |
| `git clone` | 원격 저장소를 새 폴더에 통째로 복제한다 | S11, `quiz-game-clone` 폴더 |
| `git pull` | 원격의 새 변경을 가져와 합친다 | S11, 복제본에서 push한 `3996b94`를 원래 폴더로 가져옴 |

## 3. 과제 목표 → 저장소 내 근거
근거 위치는 [`main.py`](https://github.com/rhgksruf472/quiz-game/blob/main/main.py)의 줄 번호입니다(2026-11-13 기준).

| 과제 목표 | 근거 |
|---|---|
| 변수가 무엇이고 왜 사용하는지 | `choice`, `correct_count`, `score`, `self.best_score` 등 — 값을 이름표로 담아 나중에 다시 쓴다 (`main.py` 199행, 243-247행 부근) |
| int, str, bool, list, dict의 차이 | int: 정답 번호·점수 / str: 문제·선택지 / bool: `is_correct()`의 반환값 / list: `choices`, `quizzes` / dict: `to_dict()`의 반환값, `state.json`의 한 항목 (28-34행) |
| if/elif/else 조건 분기 | 메뉴 번호에 따라 기능을 고르는 `run()`의 분기 (247-258행), 정답/오답 분기 (`play()`) |
| for와 while의 차이 | `while True`: 올바른 입력이 나올 때까지 반복 (`read_int` 87행) / `for`: 정해진 개수만큼 반복 (문제를 하나씩 출제하는 `play()` 187행) |
| 함수의 매개변수·반환값 | `read_int(prompt, low, high)`는 정수를 반환 (86-105행), `create_default_quizzes()`는 퀴즈 리스트를 반환 (52행) |
| 클래스가 무엇이고 왜 사용하는지 | `Quiz`(문제 한 개)와 `QuizGame`(게임 전체)으로 역할을 나눔 (9행, 118행) |
| `__init__`과 `self` | `Quiz.__init__` (11행), `QuizGame.__init__` (120행) — 객체가 만들어질 때 속성을 채우고, `self`는 그 객체 자신 |
| 속성과 메서드 | `Quiz`: 속성 `question`·`choices`·`answer`, 메서드 `display`·`is_correct` / `QuizGame`: 속성 `quizzes`·`best_score`, 메서드 `play`·`add` 등 |
| 파일을 열고 읽고 쓰는 과정 | `with open(STATE_FILE, "r", encoding="utf-8")`로 읽기 (131행), `"w"`로 쓰기 (160행) — `with`가 다 쓰면 파일을 자동으로 닫는다 |
| JSON이 무엇이고 왜 쓰는지 | `json.load`(132행), `json.dump`(162행) — 파이썬의 list·dict를 글자로 바꿔 저장해 프로그램을 꺼도 남기고, 다른 프로그램도 읽을 수 있다 |
| try/except 오류 처리 | 숫자 변환 실패 `except ValueError` (96행), 파일 손상·읽기 오류 `except (OSError, ValueError, KeyError, TypeError)` (139행), 쓰기 오류 `except OSError` (163행), 중단 `except (KeyboardInterrupt, EOFError)` (259행) |
| Git이 무엇이고 왜 필요한지 | 변경 이력을 기능 단위로 남기고 되돌아볼 수 있다 — [`logs/git-log-graph.txt`](logs/git-log-graph.txt)의 18개 커밋 |
| init, add, commit, push, pull, checkout, clone | 위 [2번 표](#2-git-기초-명령어-7종-사용-기록) |
| 브랜치 생성·병합 | `feature/play-quiz` → `main` 병합 (`d5105d2`), 그래프에서 갈라졌다 합쳐지는 모양 확인 |
| clone 후 pull로 가져오기 | `quiz-game-clone`에서 README 수정·push(`3996b94`) → 원래 폴더 `git pull`(`761c4ef..3996b94`, Fast-forward) → README 마지막 줄에 반영 확인 |

## 4. 기능 요구사항 → 구현 위치
| 요구사항 | 구현 |
|---|---|
| 메뉴·선택·종료·잘못된 입력 | `QuizGame.show_menu`, `QuizGame.run`, `read_int` |
| 공통 입력 기준 (공백 제거, 변환 실패, 범위 밖, 빈 입력) | `read_int` (86행) — 메뉴·정답 입력·정답 번호 입력 세 곳에서 재사용 |
| Ctrl+C·입력 끊김에도 비정상 종료 없음 | `run()`의 `except (KeyboardInterrupt, EOFError)` — 안내 후 저장하고 종료 |
| 파일 없음·손상 시 실행 가능 | `QuizGame.load` — 없으면 기본 퀴즈, 손상이면 안내 후 복구 |
| `Quiz` 클래스 (question·choices·answer, 출력·정답 확인) | `Quiz` (9행) |
| 기본 퀴즈 5개 (영화) | `create_default_quizzes` (52행) |
| 퀴즈 풀기 (정오 안내, 결과 표시, 퀴즈 없음 처리) | `QuizGame.play` |
| 퀴즈 추가 (입력 검사, 파일 저장) | `QuizGame.add` + `save` |
| 퀴즈 목록 (퀴즈 없음 처리) | `QuizGame.show_list` |
| 점수 확인 (비교·갱신·저장, 미플레이 처리) | `QuizGame.show_score`, `QuizGame.play` |
| `QuizGame` 클래스 | 118행 |
| `state.json` UTF-8 저장·불러오기 | `QuizGame.save`, `QuizGame.load` (`encoding="utf-8"`, `ensure_ascii=False`) |
| README 항목 | [quiz-game README](https://github.com/rhgksruf472/quiz-game#readme) — 개요, 주제 선정 이유, 실행 방법, 기능 목록, 파일 구조, 데이터 파일 설명 |

## 5. 검증 방법과 결과
- 기능별로 실제 실행해 출력을 확인했습니다: 메뉴·잘못된 입력(`abc`, `9`, `0`, 빈 Enter, ` 1 `), `Ctrl+C`·`Ctrl+Z`(입력 끊김), 퀴즈 풀기·점수 계산(80점/20점), 최고 점수 비교, 퀴즈 추가, 목록, 빈 퀴즈 처리.
- 저장·불러오기는 [`logs/s9-persistence-test.txt`](logs/s9-persistence-test.txt)에 시나리오 7개의 실측 출력을 보관했습니다: 첫 실행→추가·풀이→종료→재실행 시 퀴즈 6개·최고점수 유지, 손상된 JSON·구조 오류·빈 객체 복구, 입력 끊김 시 저장, 쓰기 불가 시 안내.
- 위 저장 시나리오는 실제 저장소에 `state.json`이 생기지 않도록 임시 폴더에 `main.py`를 복사해 실행했고, 실행 환경은 Python 3.12.10입니다(사용자 터미널은 3.11.9).

## 6. 트러블슈팅
| # | 문제 | 원인 | 해결 | 배운 점 |
|---|---|---|---|---|
| 1 | 첫 커밋이 빈 파일(`0 insertions`)로 올라감 | 내용을 붙여넣고 저장(Ctrl+S)하기 전에 `git add` | 저장 후 `git diff`로 `+` 줄을 확인하고 다시 add·commit·push (`ddec06f`) | `add`는 그 순간 저장된 파일 상태를 담는다. 커밋 출력의 `insertions`를 확인한다 |
| 2 | `git commit`이 "no changes added" | 터미널이 상위 저장소 폴더(`cdy`)에 열려 있었음 | `cd`로 `quiz-game` 폴더로 이동 후 재실행 | git 명령은 명령을 치는 위치의 저장소에 적용된다 |
| 3 | 종료(5번)를 눌러도 메뉴가 다시 뜸 | `if __name__ == "__main__": main()`이 파일에 두 번 있었음 | 중복 제거 (`a3b3062`) | 코드를 교체할 때 옛 코드가 남지 않았는지 `python main.py`로 직접 실행해 확인한다 |
| 4 | 퀴즈를 푼 뒤 메뉴로 안 돌아가고 한 번 더 시작 | `play_quiz()` 호출이 두 줄 남아 있어 한 번 선택에 두 번 실행 | 옛 줄 삭제 | 같은 동작이 두 번 보이면 호출 중복을 의심한다 |

## 7. 제출물 현황
| 제출물 | 상태 |
|---|---|
| GitHub 저장소 URL | ✅ https://github.com/rhgksruf472/quiz-game |
| 개발 환경 설정 스크린샷 (VSCode, Python 버전, Git 설정) | ✅ 아래 스크린샷 ① |
| 프로그램 실행 결과 스크린샷 (퀴즈 추가, 목록, 플레이, 점수) | ✅ 아래 스크린샷 ② (5장) |
| `git log --oneline --graph` 스크린샷 | ✅ 아래 스크린샷 ③ (텍스트 출력은 [`logs/git-log-graph.txt`](logs/git-log-graph.txt)) |

### 스크린샷

<details>
<summary>① 개발 환경 설정: VSCode 터미널에서 Python 버전, Git 버전, Git 사용자 이름, 원격 저장소 확인</summary>

![개발 환경 설정](screenshots/01-dev-environment.png)

`quiz-game` 폴더에서 실행: `python --version` → Python 3.11.9 / `git --version` → git version 2.54.0.windows.1 / `git config user.name` / `git remote -v` → `origin https://github.com/rhgksruf472/quiz-game.git`

</details>

<details>
<summary>② 프로그램 실행 결과: 한 번 실행해서 퀴즈 추가 → 목록 → 풀기 → 점수 확인 → 종료 (5장)</summary>

**퀴즈 추가**: 시작할 때 `state.json`에서 퀴즈 6개를 불러오고(최고 점수 없음), 2번 메뉴에서 문제 1개와 선택지 4개, 정답 번호를 입력해 추가

![퀴즈 추가](screenshots/02-add-quiz.png)

**퀴즈 목록**: 3번 메뉴, 방금 추가한 문제가 7번째로 표시됨 (총 7개)

![퀴즈 목록](screenshots/03-list.png)

**퀴즈 풀기 (시작)**: 1번 메뉴, 총 7문제 출제. 오답이면 정답 번호를 알려줌

![퀴즈 풀기 시작](screenshots/04-play.png)

**퀴즈 풀기 (결과) + 점수 확인**: 7문제 중 2문제 정답(28점) → "새로운 최고 점수" 안내, 4번 메뉴에서 최고 점수 28점 확인

![퀴즈 결과와 점수 확인](screenshots/05-play-result-and-score.png)

**종료**: 5번 메뉴

![종료](screenshots/06-exit.png)

</details>

<details>
<summary>③ git log --oneline --graph: 커밋 18개(일반 17 + 병합 1), feature/play-quiz 브랜치 생성·병합 모양</summary>

![git log --oneline --graph](screenshots/07-git-log-graph.png)

`39f358e`(`feature/play-quiz`)가 갈라졌다가 `d5105d2`(Merge)로 `main`에 합쳐지는 모양(`|\`, `|/`)이 보입니다. 최신 커밋 `3996b94`는 `main`과 `origin/main`이 같은 위치(push 완료).

</details>

## 8. 보너스 과제
이번 제출에는 포함하지 않았습니다(랜덤 출제, 문제 수 선택, 힌트, 퀴즈 삭제, 점수 기록 히스토리).

## 9. 재현 방법
```bash
git clone https://github.com/rhgksruf472/quiz-game.git
cd quiz-game
python --version   # 3.10 이상
python main.py
```
