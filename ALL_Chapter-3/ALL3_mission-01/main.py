"""
Mini NPU Simulator
==================
MAC(Multiply-Accumulate, 곱하고 더하기) 연산으로
입력 패턴이 어느 필터(Cross 십자가 / X)와 더 닮았는지 판정하는 콘솔 프로그램.

- 모드 1: 3×3 필터 2개(A, B)와 3×3 패턴을 직접 입력해 판정
- 모드 2: data.json의 필터(5×5, 13×13, 25×25)와 패턴을 불러와 일괄 판정 + PASS/FAIL
- 모드 3(보너스): 패턴 생성기 + 1차원 배열 최적화 전/후 성능 비교

외부 라이브러리 없이 표준 라이브러리(json, math, os, re, sys, time, unicodedata)만 사용한다.
실행: python main.py            (같은 폴더의 data.json 사용)
      python main.py 경로.json  (다른 JSON 파일을 분석할 때)
"""

import json
import math
import os
import re
import sys
import time
import unicodedata

# ============================================================
# 0. 설정값 (상수: 프로그램 전체에서 바꾸지 않고 쓰는 값)
# ============================================================
# main.py가 있는 폴더의 data.json (어느 폴더에서 실행해도 같은 파일을 찾도록 절대 경로로 만든다)
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

EPSILON = 1e-9               # 두 점수의 차이가 이보다 작으면 "동점"으로 본다 (부동소수점 오차 허용)
REPEAT = 10                  # 성능 측정 반복 횟수 (과제 최소 기준 10회)
BONUS_REPEAT = 1000          # 보너스 최적화 비교용 반복 횟수 (2차원·1차원 모두 같은 횟수, 작은 차이를 안정적으로 보려고 크게)
PERF_SIZES = [3, 5, 13, 25]  # 성능 분석 표에 넣을 크기 N

# 프로그램 안에서 쓰는 "표준 라벨" 2가지 + 판정 불가
CROSS = "Cross"
X = "X"
UNDECIDED = "UNDECIDED"

# 데이터에 섞여 들어오는 여러 표기를 표준 라벨로 바꾸는 표 (소문자로 바꾼 뒤 찾는다)
#   expected 값: '+' → Cross, 'x' → X
#   filter 키:   'cross' → Cross, 'x' → X
LABEL_MAP = {
    "+": CROSS,
    "cross": CROSS,
    "x": X,
}

# 키 규칙: 필터는 "size_N", 패턴은 "size_N_idx" (정규 표현식으로 N을 꺼낸다)
#   ^ = 시작, $ = 끝, (\d+) = 숫자 한 개 이상을 "꺼낼 부분"으로 표시, (.+) = 아무 글자 한 개 이상
FILTER_KEY_RULE = re.compile(r"^size_(\d+)$")
PATTERN_KEY_RULE = re.compile(r"^size_(\d+)_(.+)$")


# ============================================================
# 1. 데이터 구조: N×N 2차원 리스트 (리스트 안에 리스트)
#    matrix[행][열] → 행(row) = 위에서 몇 번째 줄, 열(col) = 왼쪽에서 몇 번째 칸 (0부터 셈)
# ============================================================
def create_matrix(n):
    """n×n 크기의 0.0으로 채운 2차원 리스트를 만든다."""
    # [[0.0] * n] * n 으로 만들면 n개의 행이 "같은 한 줄"을 공유해서 한 칸만 바꿔도 모든 줄이 바뀐다.
    # 그래서 반복문으로 행마다 새 리스트를 따로 만든다.
    return [[0.0] * n for _ in range(n)]


def set_value(matrix, row, col, value):
    """(row, col) 위치에 값을 저장한다."""
    matrix[row][col] = value


def get_value(matrix, row, col):
    """(row, col) 위치의 값을 읽어온다."""
    return matrix[row][col]


def check_matrix(data):
    """data가 '정사각형 모양의 숫자 2차원 리스트'인지 검사한다.
    올바르면 (크기 N, None), 문제가 있으면 (None, 이유 문구)를 돌려준다."""
    if not isinstance(data, list) or len(data) == 0:
        return None, "2차원 배열(리스트의 리스트)이 아닙니다"
    n = len(data)                                   # 행(줄) 수
    for r, row in enumerate(data):
        if not isinstance(row, list):
            return None, f"{r + 1}번째 행이 리스트가 아닙니다"
        if len(row) != n:                           # 열 수 ≠ 행 수 → 정사각형이 아님
            return None, f"{r + 1}번째 행의 칸 수({len(row)})가 행 수({n})와 다릅니다"
        for value in row:
            # True/False도 파이썬에서는 숫자(1/0)로 취급되므로 따로 막는다
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return None, f"{r + 1}번째 행에 숫자가 아닌 값({value!r})이 있습니다"
            if not math.isfinite(value):            # NaN(숫자 아님), 무한대는 점수 비교가 불가능
                return None, f"{r + 1}번째 행에 계산할 수 없는 값({value})이 있습니다"
    return n, None


def to_matrix(data, n):
    """검사를 통과한 2차원 리스트를 새 N×N 행렬에 한 칸씩 저장한다 (값은 실수 float로 통일)."""
    matrix = create_matrix(n)
    for r in range(n):
        for c in range(n):
            set_value(matrix, r, c, float(data[r][c]))
    return matrix


def format_number(value):
    """행렬을 화면에 보여줄 때 1.0은 1로, 0.5는 0.5로 짧게 표시한다."""
    return f"{value:g}"


def print_matrix(matrix):
    """행렬을 한 줄씩 화면에 출력한다."""
    n = len(matrix)
    for r in range(n):
        print("  " + " ".join(format_number(get_value(matrix, r, c)) for c in range(n)))


# ============================================================
# 2. MAC 연산 (외부 라이브러리 없이 반복문으로 직접 구현)
# ============================================================
def mac(pattern, filt):
    """같은 위치의 숫자끼리 곱하고(Multiply) 그 결과를 모두 더해(Accumulate) 점수를 돌려준다.
    N×N이면 곱셈을 N² 번 하므로 시간 복잡도는 O(N²)이다.
    (filter는 파이썬 내장 함수 이름이라 변수 이름을 filt로 쓴다)"""
    n = len(pattern)
    total = 0.0
    for r in range(n):              # 위에서 아래로 한 줄씩
        for c in range(n):          # 왼쪽에서 오른쪽으로 한 칸씩
            total += pattern[r][c] * filt[r][c]
    return total


def flatten(matrix):
    """[보너스] N×N 2차원 리스트를 길이 N²의 1차원 리스트로 펼친다 (줄을 차례로 이어 붙임)."""
    flat = []
    for row in matrix:
        flat.extend(row)
    return flat


def mac_flat(pattern_flat, filter_flat):
    """[보너스] 1차원으로 펼친 두 배열의 MAC.
    2차원은 '행 찾기 → 그 행에서 칸 찾기' 두 단계로 접근하지만, 1차원은 번호 하나로 바로 접근한다.
    곱셈 횟수는 똑같이 N²번이라 시간 복잡도는 여전히 O(N²)이고, 한 번의 접근 비용만 줄어든다."""
    total = 0.0
    for i in range(len(pattern_flat)):
        total += pattern_flat[i] * filter_flat[i]
    return total


# ============================================================
# 3. 점수 비교와 라벨 정규화
# ============================================================
def compare_scores(score_a, score_b):
    """두 점수를 비교해 "A"(A가 큼), "B"(B가 큼), "TIE"(동점) 중 하나를 돌려준다.
    컴퓨터의 실수 계산은 0.1 + 0.2 = 0.30000000000000004 처럼 아주 작은 오차가 생긴다.
    그래서 '완전히 같은가(==)' 대신 '차이가 EPSILON보다 작은가'로 동점을 판단한다."""
    if abs(score_a - score_b) < EPSILON:
        return "TIE"
    if score_a > score_b:
        return "A"
    return "B"


def normalize_label(raw):
    """'+', 'cross', 'x', 'Cross', 'X' 같은 여러 표기를 표준 라벨 Cross / X로 바꾼다.
    앞뒤 공백을 지우고 소문자로 바꾼 뒤 LABEL_MAP에서 찾는다. 모르는 표기면 None."""
    if not isinstance(raw, str):
        return None
    return LABEL_MAP.get(raw.strip().lower())


# ============================================================
# 4. 성능 측정
# ============================================================
def measure_ms(func, a, b, repeat=REPEAT):
    """func(a, b)를 repeat번 실행하고 1회 평균 시간(ms, 밀리초)을 돌려준다.
    입력·출력·파일 읽기 시간은 빼고 '연산 함수 호출 구간'만 잰다.
    시계를 호출마다 켜고 끄면 시계 자체의 시간이 섞이므로, repeat번을 한 번에 재고 나눈다."""
    func(a, b)                                  # 준비 운동 1회 (측정 제외: 첫 호출에만 생기는 지연을 뺀다)
    start = time.perf_counter()                 # 아주 정밀한 시계 (단위: 초)
    for _ in range(repeat):
        func(a, b)
    elapsed = time.perf_counter() - start
    return elapsed / repeat * 1000              # 1회 평균(초) → 밀리초로 바꾸기 (×1000)


def print_performance_table(rows):
    """성능 표를 출력한다. rows = [(N, 평균 ms), ...]
    '곱셈 1회당(ns)' = 평균 시간 ÷ N². 이 값이 크기와 상관없이 비슷하면 시간이 N²에 비례한다는 근거가 된다."""
    widths = [10, 15, 15, 16]
    print_table_row(["크기(N×N)", "평균 시간(ms)", "연산 횟수(N²)", "곱셈 1회당(ns)"], widths)
    print("-" * sum(widths))
    for n, avg_ms in rows:
        ops = n * n
        per_op_ns = avg_ms * 1_000_000 / ops    # ms → ns(나노초)는 ×1,000,000
        print_table_row([f"{n}×{n}", f"{avg_ms:.4f}", str(ops), f"{per_op_ns:.1f}"], widths)


def measure_sizes(sizes):
    """크기별로 십자가 패턴 × 십자가 필터를 만들어 MAC 평균 시간을 잰다 (생성기 재활용)."""
    rows = []
    for n in sizes:
        pattern = generate_cross(n)
        filt = generate_cross(n)
        rows.append((n, measure_ms(mac, pattern, filt)))
    return rows


# ============================================================
# 5. 패턴 생성기 (보너스)
# ============================================================
def generate_cross(n):
    """n×n 십자가 패턴: 가운데 가로줄과 가운데 세로줄이 1, 나머지 0. (n이 홀수여야 정확한 가운데가 있다)"""
    matrix = create_matrix(n)
    mid = n // 2                                # 가운데 위치 (예: 5 // 2 = 2 → 0,1,[2],3,4)
    for i in range(n):
        set_value(matrix, mid, i, 1.0)          # 가운데 가로줄
        set_value(matrix, i, mid, 1.0)          # 가운데 세로줄
    return matrix


def generate_x(n):
    """n×n X 패턴: 두 대각선이 1, 나머지 0."""
    matrix = create_matrix(n)
    for i in range(n):
        set_value(matrix, i, i, 1.0)            # 왼쪽 위 → 오른쪽 아래 대각선
        set_value(matrix, i, n - 1 - i, 1.0)    # 오른쪽 위 → 왼쪽 아래 대각선
    return matrix


# ============================================================
# 6. 화면 출력 도우미
# ============================================================
def print_section(title):
    """'[1] 필터 입력' 같은 단계 제목을 구분선과 함께 출력한다."""
    print()
    print("#" + "-" * 40)
    print(f"# {title}")
    print("#" + "-" * 40)


def screen_width(text):
    """글자가 화면에서 차지하는 칸 수. 한글처럼 넓은 글자는 2칸, 영어·숫자는 1칸."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def print_table_row(cells, widths):
    """표 한 줄 출력: 첫 칸은 왼쪽 정렬, 나머지(숫자)는 오른쪽 정렬. 한글 폭을 계산해 줄을 맞춘다."""
    line = ""
    for i, (cell, width) in enumerate(zip(cells, widths)):
        space = " " * max(width - screen_width(cell), 0)
        line += cell + space if i == 0 else space + cell
    print(line)


# ============================================================
# 7. 모드 1: 사용자 입력 (3×3)
# ============================================================
def read_matrix_from_console(name, n=3):
    """콘솔에서 n줄을 입력받아 n×n 행렬로 저장한다.
    줄마다 칸 수와 숫자 여부를 검사하고, 틀리면 안내 후 그 줄을 다시 입력받는다."""
    print(f"{name} ({n}줄 입력, 공백 구분)")
    matrix = create_matrix(n)
    row = 0
    while row < n:                              # 올바른 줄이 n개 모일 때까지 반복
        line = input(f"  {row + 1}번째 줄: ")
        parts = line.split()                    # 공백 기준으로 자르기: "0 1 0" → ["0", "1", "0"]
        if len(parts) != n:                     # 열(칸) 수 불일치 (빈 줄 포함)
            print(f"  ⚠ 입력 형식 오류: 각 줄에 {n}개의 숫자를 공백으로 구분해 입력하세요. "
                  f"(입력된 개수: {len(parts)})")
            continue                            # 이 줄을 다시 입력받는다
        try:
            values = [float(p) for p in parts]  # 글자 → 실수. "a"처럼 숫자가 아니면 ValueError 발생
        except ValueError:
            print(f"  ⚠ 입력 형식 오류: 숫자가 아닌 값이 있습니다. "
                  f"각 줄에 {n}개의 숫자를 공백으로 구분해 입력하세요.")
            continue
        if not all(math.isfinite(v) for v in values):   # nan, inf 같은 값 막기
            print("  ⚠ 입력 형식 오류: nan, inf는 사용할 수 없습니다. 보통 숫자를 입력하세요.")
            continue
        for col in range(n):
            set_value(matrix, row, col, values[col])
        row += 1                                # 이 줄은 통과 → 다음 줄로
    return matrix


def run_user_input_mode():
    """모드 1 흐름: 필터 A, B 입력 → 저장 확인 → 패턴 입력 → MAC 연산 → 판정 → 성능 분석(3×3)"""
    print_section("[1] 필터 입력")
    filter_a = read_matrix_from_console("필터 A")
    print()
    filter_b = read_matrix_from_console("필터 B")

    print("\n✓ 필터 저장 완료")
    print("필터 A:")
    print_matrix(filter_a)
    print("필터 B:")
    print_matrix(filter_b)

    print_section("[2] 패턴 입력")
    pattern = read_matrix_from_console("패턴")

    print_section("[3] MAC 결과")
    score_a = mac(pattern, filter_a)
    score_b = mac(pattern, filter_b)
    avg_ms = measure_ms(mac, pattern, filter_a)          # 패턴 × 필터 A, MAC 1회의 평균 시간
    print(f"A 점수: {score_a}")
    print(f"B 점수: {score_b}")
    print(f"연산 시간(평균/{REPEAT}회): {avg_ms:.4f} ms")

    result = compare_scores(score_a, score_b)
    if result == "TIE":
        print(f"판정: 판정 불가 (|A-B| < {EPSILON:g})")
    else:
        print(f"판정: {result}")

    print_section(f"[4] 성능 분석 (3×3, 평균/{REPEAT}회)")
    print_performance_table([(3, avg_ms)])


# ============================================================
# 8. 모드 2: data.json 분석
# ============================================================
def load_json(path):
    """JSON 파일을 읽어 (데이터, None)을 돌려준다. 실패하면 (None, 이유)."""
    try:
        with open(path, "r", encoding="utf-8") as f:     # with: 다 읽으면 파일을 자동으로 닫는다
            return json.load(f), None
    except FileNotFoundError:
        return None, f"파일을 찾을 수 없습니다: {path}"
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        return None, f"JSON 형식 오류: {error}"
    except OSError as error:
        return None, f"파일을 읽을 수 없습니다: {error}"


def load_filters(filters_raw):
    """filters 항목을 읽어 {N: {"Cross": 행렬, "X": 행렬}} 사전으로 만든다.
    문제가 있는 크기는 건너뛰고 이유를 출력한다 (프로그램은 멈추지 않는다)."""
    filters = {}
    for key, value in filters_raw.items():
        found = FILTER_KEY_RULE.match(key)
        if found is None:
            print(f"✗ {key}: 키가 size_N 형식이 아니라 건너뜁니다")
            continue
        n = int(found.group(1))                  # "size_13" → 13

        problem = None
        loaded = {}
        if not isinstance(value, dict):
            problem = "cross / x 필터 묶음(사전)이 아닙니다"
        else:
            for label_key, matrix_raw in value.items():
                label = normalize_label(label_key)       # 'cross' → Cross, 'x' → X
                if label is None:
                    problem = f"알 수 없는 필터 라벨 '{label_key}'"
                    break
                size, error = check_matrix(matrix_raw)
                if error:
                    problem = f"{label_key} 필터: {error}"
                    break
                if size != n:
                    problem = f"{label_key} 필터가 {size}×{size}라 키의 크기 {n}×{n}와 다릅니다"
                    break
                loaded[label] = to_matrix(matrix_raw, n)
        if problem is None and (CROSS not in loaded or X not in loaded):
            problem = "Cross와 X 필터가 모두 있어야 합니다"

        if problem:
            print(f"✗ {key:<8} 필터 로드 실패: {problem}")
            continue
        filters[n] = loaded
        print(f"✓ {key:<8} 필터 로드 완료 (Cross, X)")
    return filters


def analyze_pattern(key, item, filters):
    """패턴 1개를 검사 → MAC → 판정 → expected와 비교한다.
    실패 사유 앞에는 원인 종류를 붙인다: [데이터/스키마] / [수치 비교] / [판정 불일치]"""
    result = {"key": key, "cross": None, "x": None, "decision": None,
              "expected": None, "passed": False, "reason": None}

    # (1) 키에서 크기 N 꺼내기: "size_13_2" → 13
    found = PATTERN_KEY_RULE.match(key)
    if found is None:
        result["reason"] = "[데이터/스키마] 키가 size_N_idx 형식이 아닙니다"
        return result
    n = int(found.group(1))

    # (2) 항목에 input과 expected가 있는지
    if not isinstance(item, dict) or "input" not in item or "expected" not in item:
        result["reason"] = "[데이터/스키마] input 또는 expected 항목이 없습니다"
        return result

    # (3) 키의 N에 맞는 필터가 있는지
    if n not in filters:
        result["reason"] = f"[데이터/스키마] size_{n} 필터가 없습니다"
        return result

    # (4) 입력 배열 검사 + 필터와 크기 일치 검증
    size, error = check_matrix(item["input"])
    if error:
        result["reason"] = f"[데이터/스키마] input 오류: {error}"
        return result
    if size != n:
        result["reason"] = f"[데이터/스키마] 크기 불일치: 패턴 {size}×{size} ≠ 필터 {n}×{n}"
        return result

    # (5) MAC 연산: 같은 패턴을 Cross 필터, X 필터와 각각 곱하고 더한다
    pattern = to_matrix(item["input"], n)
    result["cross"] = mac(pattern, filters[n][CROSS])
    result["x"] = mac(pattern, filters[n][X])

    # (6) 판정: 점수가 더 큰 쪽, 차이가 EPSILON 미만이면 UNDECIDED
    comparison = compare_scores(result["cross"], result["x"])
    if comparison == "A":
        result["decision"] = CROSS
    elif comparison == "B":
        result["decision"] = X
    else:
        result["decision"] = UNDECIDED

    # (7) expected 라벨 정규화 후 PASS/FAIL (비교는 반드시 표준 라벨끼리)
    expected = normalize_label(item["expected"])
    result["expected"] = expected
    if expected is None:
        result["reason"] = (f"[데이터/스키마] expected 라벨 {item['expected']!r}을(를) "
                            f"표준 라벨(Cross/X)로 바꿀 수 없습니다")
    elif result["decision"] == UNDECIDED:
        result["reason"] = f"[수치 비교] 두 점수 차이가 {EPSILON:g} 미만이라 동점(UNDECIDED) 처리"
    elif result["decision"] != expected:
        result["reason"] = (f"[판정 불일치] 판정 {result['decision']} ≠ expected {expected} "
                            f"(데이터 라벨 오류인지, 필터·연산 로직 문제인지 점수로 확인)")
    else:
        result["passed"] = True
    return result


def print_pattern_result(result):
    """패턴 1개의 분석 결과를 출력한다."""
    print(f"--- {result['key']} ---")
    if result["decision"] is None:               # MAC까지 가지 못한 경우 (데이터/스키마 문제)
        print(f"FAIL: {result['reason']}")
        return
    print(f"Cross 점수: {result['cross']}")
    print(f"X 점수: {result['x']}")
    expected_text = result["expected"] if result["expected"] else "(알 수 없음)"
    status = "PASS" if result["passed"] else f"FAIL ({result['reason']})"
    print(f"판정: {result['decision']} | expected: {expected_text} | {status}")


def run_json_mode(path):
    """모드 2 흐름: 필터 로드 → 패턴 로드/검증 → MAC/판정/PASS-FAIL → 성능 분석 → 결과 요약"""
    data, error = load_json(path)
    if error:
        print(f"\n⚠ {error}")
        print("  data.json을 main.py와 같은 폴더에 두었는지 확인하세요.")
        return
    if not isinstance(data, dict) or not isinstance(data.get("filters"), dict) \
            or not isinstance(data.get("patterns"), dict):
        print("\n⚠ 스키마 오류: 최상위에 filters(사전)와 patterns(사전)가 있어야 합니다.")
        return

    print_section("[1] 필터 로드")
    filters = load_filters(data["filters"])

    print_section("[2] 패턴 분석 (라벨 정규화 적용)")
    results = []
    for key, item in data["patterns"].items():   # 파일에 적힌 순서대로
        result = analyze_pattern(key, item, filters)
        print_pattern_result(result)
        results.append(result)

    print_section(f"[3] 성능 분석 (평균/{REPEAT}회)")
    print_performance_table(measure_sizes(PERF_SIZES))

    print_section("[4] 결과 요약")
    passed = [r for r in results if r["passed"]]
    failed = [r for r in results if not r["passed"]]
    print(f"총 테스트: {len(results)}개")
    print(f"통과: {len(passed)}개")
    print(f"실패: {len(failed)}개")
    if failed:
        print("\n실패 케이스:")
        for r in failed:
            print(f"- {r['key']}: {r['reason']}")
    print('\n(상세 원인 분석 및 복잡도 설명은 README.md의 "결과 리포트" 섹션에 작성)')


# ============================================================
# 9. 모드 3 (보너스): 패턴 생성기 + 1차원 최적화 비교
# ============================================================
def read_odd_size():
    """3 이상 51 이하의 홀수 N을 입력받는다 (홀수여야 십자가의 정확한 가운데가 있다)."""
    while True:
        text = input("생성할 크기 N (3 이상 51 이하 홀수): ").strip()
        try:
            n = int(text)
        except ValueError:
            print("  ⚠ 정수를 입력하세요.")
            continue
        if n < 3 or n > 51 or n % 2 == 0:
            print("  ⚠ 3 이상 51 이하의 홀수를 입력하세요.")
            continue
        return n


def run_bonus_mode():
    """보너스 1: N을 입력하면 N×N Cross/X 패턴을 자동 생성해 판정해 본다.
    보너스 2: 같은 입력·같은 반복 횟수로 2차원 MAC과 1차원 MAC의 시간을 비교한다."""
    print_section("[1] 패턴 생성기")
    n = read_odd_size()
    cross = generate_cross(n)
    x_pattern = generate_x(n)
    if n <= 13:                                  # 너무 크면 화면이 넘치므로 13×13까지만 그림을 보여준다
        print(f"\n생성된 {n}×{n} Cross:")
        print_matrix(cross)
        print(f"생성된 {n}×{n} X:")
        print_matrix(x_pattern)

    print(f"\n생성 패턴을 생성 필터(Cross, X)로 판정:")
    for name, pattern in (("Cross 패턴", cross), ("X 패턴", x_pattern)):
        cross_score = mac(pattern, cross)
        x_score = mac(pattern, x_pattern)
        comparison = compare_scores(cross_score, x_score)
        decision = {"A": CROSS, "B": X, "TIE": UNDECIDED}[comparison]
        print(f"- {name}: Cross 점수 {cross_score} / X 점수 {x_score} → 판정 {decision}")

    print_section(f"[2] 1차원 배열 최적화 전/후 비교 (같은 입력, 평균/{BONUS_REPEAT}회)")
    sizes = sorted(set(PERF_SIZES + [n]))        # 기본 크기들 + 방금 입력한 N (중복 제거 후 정렬)
    widths = [10, 12, 12, 14]
    print_table_row(["크기(N×N)", "2차원(ms)", "1차원(ms)", "1차원/2차원"], widths)
    print("-" * sum(widths))
    for size in sizes:
        pattern = generate_cross(size)
        filt = generate_cross(size)
        pattern_flat = flatten(pattern)          # 펼치는 시간은 측정에서 뺀다 (연산 구간만 비교)
        filter_flat = flatten(filt)
        time_2d = measure_ms(mac, pattern, filt, BONUS_REPEAT)
        time_1d = measure_ms(mac_flat, pattern_flat, filter_flat, BONUS_REPEAT)
        print_table_row([f"{size}×{size}", f"{time_2d:.4f}", f"{time_1d:.4f}",
                         f"{time_1d / time_2d:.2f}배"], widths)
    print("\n(1차원/2차원 값이 1보다 작으면 1차원이 더 빠르다는 뜻)")


# ============================================================
# 10. 메인 메뉴
# ============================================================
def main():
    data_path = sys.argv[1] if len(sys.argv) > 1 else DATA_FILE   # 인자로 다른 JSON 경로를 줄 수 있다
    print("=== Mini NPU Simulator ===")
    while True:
        print("\n[모드 선택]")
        print("1. 사용자 입력 (3x3)")
        print("2. data.json 분석")
        print("3. 보너스: 패턴 생성기 · 1차원 최적화 비교")
        print("0. 종료")
        choice = input("선택: ").strip()
        if choice == "1":
            run_user_input_mode()
        elif choice == "2":
            run_json_mode(data_path)
        elif choice == "3":
            run_bonus_mode()
        elif choice == "0":
            print("프로그램을 종료합니다.")
            break
        else:
            print("⚠ 0, 1, 2, 3 중에서 선택하세요.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):        # Ctrl+C 또는 입력이 끊겨도 에러 화면 없이 끝낸다
        print("\n입력이 중단되어 프로그램을 종료합니다.")
