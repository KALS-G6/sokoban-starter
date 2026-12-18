"""창고지기(Sokoban) 초기 풀이기 (스타터 버전).

이 파일을 개선해서 5개 스테이지 모두 통과(100점)하는 것이 목표입니다.
초기 버전은 탐색 한도가 매우 낮고, 데드락(막다른 길) 검사도 없어
Level 1~2만 통과(40점)합니다.
"""

from __future__ import annotations

from collections import deque
from typing import Iterable, Optional

DIRS = [
    ("U", -1, 0),
    ("D", 1, 0),
    ("L", 0, -1),
    ("R", 0, 1),
]


def parse_map(grid: Iterable[str]):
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

    return walls, frozenset(goals), frozenset(boxes), player


def solve(grid: Iterable[str], max_states: int = 80) -> Optional[str]:
    """주어진 맵의 이동 경로('U', 'D', 'L', 'R' 문자열)를 반환합니다.

    풀지 못하면 None을 반환합니다.
    """
    walls, goals, boxes, player = parse_map(grid)
    if player is None:
        return None

    start = (player, boxes)
    queue = deque([(player, boxes, "")])
    visited = {start}
    explored = 0

    while queue and explored < max_states:
        pos, cur_boxes, path = queue.popleft()
        explored += 1

        if cur_boxes == goals:
            return path

        for move, dr, dc in DIRS:
            nr, nc = pos[0] + dr, pos[1] + dc
            if (nr, nc) in walls:
                continue

            if (nr, nc) in cur_boxes:
                br, bc = nr + dr, nc + dc
                if (br, bc) in walls or (br, bc) in cur_boxes:
                    continue
                next_boxes = (cur_boxes - {(nr, nc)}) | {(br, bc)}
            else:
                next_boxes = cur_boxes

            state = ((nr, nc), next_boxes)
            if state not in visited:
                visited.add(state)
                queue.append(((nr, nc), next_boxes, path + move))

    return None
