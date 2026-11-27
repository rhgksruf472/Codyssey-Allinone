"""
실패 원인 검증 스크립트 (README "결과 리포트"의 근거)

data.json의 각 패턴에 대해 세 가지를 나란히 계산한다.
1) float 점수: main.py의 mac()이 계산한 실제 점수 (컴퓨터의 실수 계산, 오차 있음)
2) 정확한 점수: 같은 숫자를 분수(Fraction)로 바꿔 계산한 값 (오차 없음, 0.1은 정확히 1/10)
3) epsilon 없이 '>'로만 비교했다면 어떤 판정이 나왔을지

실행: python tests/tie_analysis.py   (미션 폴더에서)
표준 라이브러리(fractions, json, os, sys)만 사용한다.
"""

import json
import os
import sys
from fractions import Fraction

# 한 단계 위 폴더(main.py가 있는 곳)를 import 경로에 넣어 main.py의 함수를 그대로 재사용한다
MISSION_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MISSION_DIR)
import main  # noqa: E402  (main.py는 if __name__ == "__main__" 덕분에 import만으로는 실행되지 않는다)


def exact_mac(pattern, filt):
    """분수로 계산한 MAC. str(0.1) = '0.1' → Fraction('0.1') = 1/10 이라 반올림 오차가 없다."""
    total = Fraction(0)
    for r in range(len(pattern)):
        for c in range(len(pattern)):
            total += Fraction(str(pattern[r][c])) * Fraction(str(filt[r][c]))
    return total


def main_report(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    filters = {}
    for key, value in data["filters"].items():
        n = int(key.split("_")[1])
        filters[n] = {main.normalize_label(k): m for k, m in value.items()}

    for key, item in data["patterns"].items():
        n = int(key.split("_")[1])
        pattern = item["input"]
        cross_f = filters[n][main.CROSS]
        x_f = filters[n][main.X]

        float_cross = main.mac(pattern, cross_f)
        float_x = main.mac(pattern, x_f)
        exact_cross = exact_mac(pattern, cross_f)
        exact_x = exact_mac(pattern, x_f)

        no_epsilon = main.CROSS if float_cross > float_x else main.X   # epsilon 없이 크기만 비교
        with_epsilon = {"A": main.CROSS, "B": main.X, "TIE": main.UNDECIDED}[
            main.compare_scores(float_cross, float_x)]
        expected = main.normalize_label(item["expected"])

        print(f"--- {key} (expected {expected}) ---")
        print(f"  float 점수   : Cross {float_cross!r} / X {float_x!r} / 차이 {abs(float_cross - float_x):.3e}")
        print(f"  정확한 점수  : Cross {exact_cross} / X {exact_x} / "
              f"{'수학적으로 동점' if exact_cross == exact_x else '동점 아님'}")
        print(f"  epsilon 없이 : {no_epsilon} ({'PASS' if no_epsilon == expected else 'FAIL'})")
        print(f"  epsilon 적용 : {with_epsilon} ({'PASS' if with_epsilon == expected else 'FAIL'})")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MISSION_DIR, "data.json")
    main_report(target)
