# 창고지기(Sokoban) 실습 스타터 프로젝트

Claude Code 101 (8강 CLAUDE.md / 6강 컨텍스트 관리 / 7강 코드 리뷰) 2시간 3인 공동 실습용 프로젝트입니다.

## 5단계 스테이지 미리보기

![창고지기 5단계 스테이지](assets/stages.png)

## 파일 구성
- `levels.py`: 5단계 창고지기 퍼즐 맵 (**수정 금지**)
- `grader.py`: 자동 채점기 (**수정 금지**)
- `solver.py`: 풀이기 코드 (**실습에서 개선할 대상**)
- `play.py`: 현재 `solver.py`의 풀이 결과를 게임 그래픽으로 재생 (`python play.py`, **수정 금지** — `grader.py`가 import함)
- `PROGRESS.md`: 회차별 점수·변경사항 기록 파일

## 3명 시작 전 3분 세팅
각자 이 폴더(`sokoban-starter`)를 본인 PC(또는 개인 폴더)에 복사한 뒤 아래 명령을 실행합니다.

```bash
git init
git add .
git commit -m "chore: initial sokoban starter (40 pts)"
python grader.py
```

출력에 `총점: 40 / 100점 (통과: 2/5, 누적 이동 수: 9)`가 나오면 준비 완료입니다.

채점이 끝나면 결과 재생 화면이 브라우저 탭으로 자동으로 열립니다. 반복 채점 중 탭이 쌓이는 것을 피하려면 `python grader.py --no-visual`로 실행하세요.
