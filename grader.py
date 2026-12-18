"""창고지기(Sokoban) 자동 채점기.

실행 방법:
    python grader.py

주의: 실습 규칙상 이 파일(grader.py)은 수정하지 않습니다.
"""

from __future__ import annotations

import time
from typing import Iterable, Tuple

from levels import LEVELS
import solver

DIRS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}


def parse_level(grid: Iterable[str]):
    walls = set()
    goals = set()
    boxes = set()
    player = None

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                walls.add((r, c))
            elif ch == ".":
                goals.add((r, c))
            elif ch == "$":
                boxes.add((r, c))
            elif ch == "*":
                boxes.add((r, c))
                goals.add((r, c))
            elif ch == "@":
                player = (r, c)
            elif ch == "+":
                player = (r, c)
                goals.add((r, c))

    if player is None:
        raise ValueError("플레이어(@)가 맵에 없습니다.")
    return walls, goals, boxes, player


def verify_solution(grid: Iterable[str], moves: str | None) -> Tuple[bool, str]:
    if not moves or not isinstance(moves, str):
        return False, "풀이 경로 없음 (None 또는 빈 문자열)"

    walls, goals, boxes, player = parse_level(grid)

    for step, ch in enumerate(moves, start=1):
        if ch not in DIRS:
            return False, f"{step}번째 이동에 잘못된 문자 '{ch}' 포함 (U/D/L/R만 허용)"
        dr, dc = DIRS[ch]
        nr, nc = player[0] + dr, player[1] + dc

        if (nr, nc) in walls:
            return False, f"{step}번째 이동({ch})에서 벽 충돌"

        if (nr, nc) in boxes:
            br, bc = nr + dr, nc + dc
            if (br, bc) in walls or (br, bc) in boxes:
                return False, f"{step}번째 이동({ch})에서 상자를 밀 수 없음"
            boxes.remove((nr, nc))
            boxes.add((br, bc))

        player = (nr, nc)

    if boxes == goals:
        return True, f"성공 ({len(moves)}수)"
    return False, f"목표 미달성 (남은 목표 {len(goals - boxes)}개)"


def main() -> None:
    import sys
    import play

    passed = 0
    total = len(LEVELS)
    total_moves = 0
    results = []

    print("=" * 60)
    print("창고지기(Sokoban) 풀이기 자동 채점 결과")
    print("=" * 60)

    for lvl in LEVELS:
        start = time.perf_counter()
        try:
            moves = solver.solve(lvl["map"])
        except Exception as exc:
            elapsed = time.perf_counter() - start
            err_msg = f"예외 발생: {exc}"
            print(f"[FAIL] {lvl['name']:<26} | {err_msg} ({elapsed:.3f}s)")
            results.append({
                "id": lvl["id"],
                "name": lvl["name"],
                "map": lvl["map"],
                "moves": "",
                "passed": False,
                "message": err_msg,
            })
            continue
        elapsed = time.perf_counter() - start

        ok, msg = verify_solution(lvl["map"], moves)
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
            total_moves += len(moves)
        print(f"[{status}] {lvl['name']:<26} | {msg:<24} ({elapsed:.3f}s)")
        results.append({
            "id": lvl["id"],
            "name": lvl["name"],
            "map": lvl["map"],
            "moves": moves if ok else "",
            "passed": ok,
            "message": msg,
        })

    score = int(round((passed / total) * 100))
    print("-" * 60)
    print(f"총점: {score} / 100점  (통과: {passed}/{total}, 누적 이동 수: {total_moves})")
    print("=" * 60)

    if "--no-visual" not in sys.argv:
        out_path = play.launch_visualizer(results, score, passed)
        print(f"시각화 플레이 실행: {out_path}")


if __name__ == "__main__":
    main()
