"""창고지기(Sokoban) 풀이 결과 시각화 실행기.

현재 solver.py의 solve() 결과를 브라우저 기반 게임 그래픽으로 재생합니다.
정답이 하드코딩되어 있지 않으므로, 학생이 solver.py를 개선할 때마다
통과한 스테이지의 플레이 애니메이션을 바로 확인할 수 있습니다.

실행 방법:
    python play.py
"""

from __future__ import annotations

import json
import os
import tempfile
import webbrowser

from levels import LEVELS
import grader
import solver

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>Sokoban Solver Visualizer</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 24px;
      background: #0f1117;
      color: #f1f5f9;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .card {
      background: #181a20;
      border: 1px solid #2e3340;
      border-radius: 14px;
      padding: 18px 20px;
      max-width: 700px;
      margin: 0 auto;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 12px;
    }
    .title { font-size: 16px; font-weight: 700; }
    .score {
      font-size: 13px;
      font-weight: 700;
      padding: 4px 12px;
      border-radius: 999px;
      background: rgba(59, 130, 246, 0.18);
      color: #60a5fa;
      border: 1px solid rgba(96, 165, 250, 0.35);
    }
    .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    button {
      cursor: pointer;
      font-family: inherit;
      border-radius: 8px;
      border: 1px solid #334155;
      background: #262a34;
      color: #e2e8f0;
      padding: 6px 12px;
      font-size: 12px;
      font-weight: 600;
      transition: transform 0.08s ease, opacity 0.15s ease;
    }
    button:hover:not(:disabled) { opacity: 0.9; }
    button:active:not(:disabled) { transform: scale(0.96); }
    button:disabled { opacity: 0.4; cursor: default; }
    button.active { background: #3b82f6; color: #ffffff; border-color: #3b82f6; }
    .tab-pass { border-color: rgba(52, 211, 153, 0.45); }
    .tab-fail { border-color: rgba(248, 113, 113, 0.45); }
    .meta {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
      font-size: 13px;
      color: #94a3b8;
    }
    .badge {
      font-size: 11px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
    }
    .badge.pass { background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.35); }
    .badge.clear { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.45); }
    .badge.fail { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(248, 113, 113, 0.35); }
    .stage-wrap {
      background: #1e1b18;
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 14px;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 260px;
    }
    canvas { display: block; border-radius: 4px; }
    .pills { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 10px; }
    .pill {
      padding: 3px 7px;
      font-size: 11px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      border-radius: 5px;
    }
    .pill.done { background: rgba(16, 185, 129, 0.18); color: #34d399; border-color: rgba(52, 211, 153, 0.35); }
    .controls {
      margin-top: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .btn-group { display: flex; gap: 6px; flex-wrap: wrap; }
    .hint { font-size: 12px; color: #94a3b8; }
  </style>
</head>
<body>
  <div class="card">
    <div class="header">
      <div class="title">창고지기 (Sokoban) 풀이기 시각화</div>
      <div id="total-score" class="score"></div>
    </div>

    <div class="tabs" id="tabs"></div>

    <div class="meta">
      <span id="level-name"></span>
      <div style="display:flex; align-items:center; gap:8px;">
        <span id="step-label"></span>
        <span id="status-badge" class="badge"></span>
      </div>
    </div>

    <div class="stage-wrap">
      <canvas id="gameCanvas" width="480" height="260"></canvas>
    </div>

    <div id="move-pills" class="pills"></div>

    <div class="controls">
      <div class="btn-group">
        <button id="btn-reset" onclick="resetLevel()">⏮ 처음</button>
        <button id="btn-prev" onclick="stepPrev()">◀ 이전</button>
        <button id="btn-play" class="active" onclick="togglePlay()">▶ 자동 재생</button>
        <button id="btn-next" onclick="stepNext()">다음 ▶</button>
      </div>
      <span class="hint">방향키(↑↓←→)로 직접 움직여볼 수도 있습니다</span>
    </div>
  </div>

  <script>
    const DATA = __DATA_JSON__;
    const LEVELS = DATA.levels;
    const DIRS = { U: [-1, 0], D: [1, 0], L: [0, -1], R: [0, 1] };

    let currentLevelIdx = 0;
    let levelData = null;
    let currentStep = 0;
    let isPlaying = false;
    let playTimer = null;
    let particles = [];
    let manualState = null;

    let anim = {
      active: false,
      startTime: 0,
      duration: 180,
      fromPlayer: [0, 0],
      toPlayer: [0, 0],
      movedBoxFrom: null,
      movedBoxTo: null,
    };

    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");

    document.getElementById("total-score").textContent =
      "현재 점수: " + DATA.score + " / 100점 (" + DATA.passed + "/" + LEVELS.length + " 통과)";

    (function initTabs() {
      const tabsEl = document.getElementById("tabs");
      LEVELS.forEach(function (lvl, idx) {
        const btn = document.createElement("button");
        btn.id = "tab-" + idx;
        btn.textContent = (lvl.passed ? "✓ " : "✗ ") + "Lv." + lvl.id;
        btn.onclick = function () { selectLevel(idx); };
        tabsEl.appendChild(btn);
      });
    })();

    function buildStates(lvl) {
      const grid = lvl.map;
      const rows = grid.length;
      const cols = Math.max.apply(null, grid.map(function (r) { return r.length; }));
      const walls = new Set();
      const goals = new Set();
      const boxes = new Set();
      let player = [0, 0];

      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < grid[r].length; c++) {
          const ch = grid[r][c];
          const key = r + "," + c;
          if (ch === "#") walls.add(key);
          else if (ch === ".") goals.add(key);
          else if (ch === "$") boxes.add(key);
          else if (ch === "*") { boxes.add(key); goals.add(key); }
          else if (ch === "@") player = [r, c];
          else if (ch === "+") { player = [r, c]; goals.add(key); }
        }
      }

      const list = [{
        player: [player[0], player[1]],
        boxes: new Set(boxes),
        dir: "D",
        pushed: null,
      }];

      if (lvl.passed && lvl.moves) {
        let curPlayer = [player[0], player[1]];
        const curBoxes = new Set(boxes);
        for (let i = 0; i < lvl.moves.length; i++) {
          const m = lvl.moves[i];
          const d = DIRS[m];
          const nr = curPlayer[0] + d[0];
          const nc = curPlayer[1] + d[1];
          const nKey = nr + "," + nc;
          let pushed = null;
          if (curBoxes.has(nKey)) {
            const br = nr + d[0];
            const bc = nc + d[1];
            curBoxes.delete(nKey);
            curBoxes.add(br + "," + bc);
            pushed = { from: [nr, nc], to: [br, bc] };
          }
          curPlayer = [nr, nc];
          list.push({
            player: [curPlayer[0], curPlayer[1]],
            boxes: new Set(curBoxes),
            dir: m,
            pushed: pushed,
          });
        }
      }

      return { rows, cols, walls, goals, list };
    }

    function selectLevel(idx) {
      stopPlay();
      manualState = null;
      currentLevelIdx = idx;
      levelData = buildStates(LEVELS[idx]);
      currentStep = 0;
      anim.active = false;
      particles = [];
      updateUI();
      drawFrame(performance.now());
      if (LEVELS[idx].passed) {
        isPlaying = true;
        updatePlayButton();
        scheduleNextTick(350);
      }
    }

    function scheduleNextTick(delay) {
      clearTimeout(playTimer);
      if (!isPlaying) return;
      playTimer = setTimeout(function () {
        if (!isPlaying) return;
        if (currentStep < levelData.list.length - 1) {
          goToStep(currentStep + 1, true);
          scheduleNextTick(260);
        } else {
          isPlaying = false;
          updatePlayButton();
        }
      }, delay);
    }

    function stopPlay() {
      isPlaying = false;
      clearTimeout(playTimer);
      updatePlayButton();
    }

    function togglePlay() {
      if (!LEVELS[currentLevelIdx].passed) return;
      manualState = null;
      if (isPlaying) {
        stopPlay();
      } else {
        if (currentStep >= levelData.list.length - 1) {
          currentStep = 0;
          updateUI();
        }
        isPlaying = true;
        updatePlayButton();
        scheduleNextTick(120);
      }
    }

    function resetLevel() {
      stopPlay();
      manualState = null;
      goToStep(0, false);
    }

    function stepPrev() {
      stopPlay();
      manualState = null;
      if (currentStep > 0) goToStep(currentStep - 1, false);
    }

    function stepNext() {
      stopPlay();
      manualState = null;
      if (currentStep < levelData.list.length - 1) goToStep(currentStep + 1, true);
    }

    function goToStep(targetStep, animateForward) {
      const prev = levelData.list[currentStep];
      const next = levelData.list[targetStep];
      const wasPrev = currentStep;
      currentStep = targetStep;
      if (animateForward && targetStep === wasPrev + 1) {
        anim = {
          active: true,
          startTime: performance.now(),
          duration: 180,
          fromPlayer: prev.player,
          toPlayer: next.player,
          movedBoxFrom: next.pushed ? next.pushed.from : null,
          movedBoxTo: next.pushed ? next.pushed.to : null,
        };
        if (next.pushed) spawnDust(next.pushed.to[0], next.pushed.to[1]);
      } else {
        anim.active = false;
      }
      updateUI();
    }

    function spawnDust(r, c) {
      for (let i = 0; i < 8; i++) {
        const angle = (Math.PI * 2 * i) / 8 + Math.random() * 0.4;
        particles.push({ r: r + 0.5, c: c + 0.5, vr: Math.sin(angle) * 0.04, vc: Math.cos(angle) * 0.04, life: 1.0 });
      }
    }

    function updatePlayButton() {
      const btn = document.getElementById("btn-play");
      if (!levelData) return;
      btn.disabled = !LEVELS[currentLevelIdx].passed;
      btn.textContent = isPlaying
        ? "⏸ 일시정지"
        : (currentStep >= levelData.list.length - 1 && LEVELS[currentLevelIdx].passed ? "↻ 다시 재생" : "▶ 자동 재생");
    }

    function updateUI() {
      for (let idx = 0; idx < LEVELS.length; idx++) {
        const cls = (idx === currentLevelIdx ? "active " : "") + (LEVELS[idx].passed ? "tab-pass" : "tab-fail");
        document.getElementById("tab-" + idx).className = cls;
      }
      const lvl = LEVELS[currentLevelIdx];
      const total = levelData.list.length - 1;
      document.getElementById("level-name").textContent = lvl.name + " — " + lvl.message;
      document.getElementById("step-label").textContent = lvl.passed ? ("Step " + currentStep + " / " + total) : "미해결";

      const badge = document.getElementById("status-badge");
      if (!lvl.passed) {
        badge.textContent = "FAIL";
        badge.className = "badge fail";
      } else if (currentStep === total) {
        badge.textContent = "★ STAGE CLEAR!";
        badge.className = "badge clear";
      } else {
        badge.textContent = "PASS (" + total + "수)";
        badge.className = "badge pass";
      }

      const pills = document.getElementById("move-pills");
      pills.innerHTML = "";
      const moves = lvl.moves || "";
      const arrowMap = { U: "↑", D: "↓", L: "←", R: "→" };
      for (let i = 0; i < moves.length; i++) {
        const stepNum = i + 1;
        const btn = document.createElement("button");
        btn.textContent = stepNum + "." + arrowMap[moves[i]];
        btn.className = "pill" + (stepNum === currentStep ? " active" : (stepNum < currentStep ? " done" : ""));
        btn.onclick = (function (s) {
          return function () { stopPlay(); manualState = null; goToStep(s, s === currentStep + 1); };
        })(stepNum);
        pills.appendChild(btn);
      }

      document.getElementById("btn-prev").disabled = !lvl.passed || currentStep === 0;
      document.getElementById("btn-next").disabled = !lvl.passed || currentStep === total;
      updatePlayButton();
    }

    // Manual keyboard play
    window.addEventListener("keydown", function (e) {
      const keyMap = { ArrowUp: "U", ArrowDown: "D", ArrowLeft: "L", ArrowRight: "R" };
      const m = keyMap[e.key];
      if (!m || !levelData) return;
      e.preventDefault();
      stopPlay();
      if (!manualState) {
        const base = levelData.list[currentStep];
        manualState = { player: [base.player[0], base.player[1]], boxes: new Set(base.boxes), dir: m };
      }
      const d = DIRS[m];
      const nr = manualState.player[0] + d[0];
      const nc = manualState.player[1] + d[1];
      const nKey = nr + "," + nc;
      if (levelData.walls.has(nKey)) return;
      if (manualState.boxes.has(nKey)) {
        const br = nr + d[0];
        const bc = nc + d[1];
        const bKey = br + "," + bc;
        if (levelData.walls.has(bKey) || manualState.boxes.has(bKey)) return;
        manualState.boxes.delete(nKey);
        manualState.boxes.add(bKey);
        spawnDust(br, bc);
      }
      manualState.player = [nr, nc];
      manualState.dir = m;
    });

    function drawRoundedRect(x, y, w, h, r) {
      ctx.beginPath();
      ctx.moveTo(x + r, y);
      ctx.lineTo(x + w - r, y);
      ctx.quadraticCurveTo(x + w, y, x + w, y + r);
      ctx.lineTo(x + w, y + h - r);
      ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      ctx.lineTo(x + r, y + h);
      ctx.quadraticCurveTo(x, y + h, x, y + h - r);
      ctx.lineTo(x, y + r);
      ctx.quadraticCurveTo(x, y, x + r, y);
      ctx.closePath();
    }

    function drawFloor(x, y, s, r, c) {
      ctx.fillStyle = (r + c) % 2 === 0 ? "#2c2621" : "#27221d";
      ctx.fillRect(x, y, s, s);
      ctx.strokeStyle = "rgba(255,255,255,0.04)";
      ctx.lineWidth = 1;
      ctx.strokeRect(x + 0.5, y + 0.5, s - 1, s - 1);
    }

    function drawWall(x, y, s) {
      ctx.fillStyle = "#5c4b43";
      ctx.fillRect(x, y, s, s);
      ctx.fillStyle = "#7a655b";
      ctx.fillRect(x + 2, y + 2, s - 4, s * 0.16);
      ctx.fillStyle = "#3a2e29";
      ctx.fillRect(x, y + s - 4, s, 4);
      ctx.strokeStyle = "#3a2e29";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(x, y + s * 0.5); ctx.lineTo(x + s, y + s * 0.5);
      ctx.moveTo(x + s * 0.5, y); ctx.lineTo(x + s * 0.5, y + s * 0.5);
      ctx.moveTo(x + s * 0.25, y + s * 0.5); ctx.lineTo(x + s * 0.25, y + s);
      ctx.moveTo(x + s * 0.75, y + s * 0.5); ctx.lineTo(x + s * 0.75, y + s);
      ctx.stroke();
    }

    function drawGoal(x, y, s, time) {
      const cx = x + s / 2, cy = y + s / 2;
      const pulse = 0.85 + 0.15 * Math.sin(time * 0.005);
      const grad = ctx.createRadialGradient(cx, cy, 2, cx, cy, s * 0.42);
      grad.addColorStop(0, "rgba(251, 191, 36, 0.35)");
      grad.addColorStop(1, "rgba(251, 191, 36, 0)");
      ctx.fillStyle = grad;
      ctx.fillRect(x, y, s, s);
      const r = s * 0.22 * pulse;
      ctx.fillStyle = "#f59e0b";
      ctx.strokeStyle = "#fde68a";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx, cy - r); ctx.lineTo(cx + r, cy);
      ctx.lineTo(cx, cy + r); ctx.lineTo(cx - r, cy);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }

    function drawBox(x, y, s, onGoal) {
      const pad = s * 0.1, bx = x + pad, by = y + pad, bs = s - pad * 2, rad = Math.max(3, s * 0.1);
      ctx.fillStyle = "rgba(0,0,0,0.4)";
      drawRoundedRect(bx + 2, by + 3, bs, bs, rad); ctx.fill();
      ctx.fillStyle = onGoal ? "#eab308" : "#b4692e";
      drawRoundedRect(bx, by, bs, bs, rad); ctx.fill();
      ctx.fillStyle = onGoal ? "#facc15" : "#d18141";
      drawRoundedRect(bx + 2, by + 2, bs - 4, bs - 4, Math.max(2, rad - 2)); ctx.fill();
      ctx.strokeStyle = onGoal ? "#a16207" : "#7c4218";
      ctx.lineWidth = Math.max(1.5, s * 0.06);
      ctx.beginPath();
      ctx.moveTo(bx + 4, by + 4); ctx.lineTo(bx + bs - 4, by + bs - 4);
      ctx.moveTo(bx + bs - 4, by + 4); ctx.lineTo(bx + 4, by + bs - 4);
      ctx.stroke();
      ctx.strokeStyle = onGoal ? "#fef08a" : "#5e3010";
      ctx.lineWidth = 1.5;
      drawRoundedRect(bx, by, bs, bs, rad); ctx.stroke();
      if (onGoal) {
        ctx.fillStyle = "#ffffff";
        ctx.font = "bold " + Math.round(s * 0.3) + "px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("✓", x + s / 2, y + s / 2 + 1);
      }
    }

    function drawPlayer(x, y, s, dir) {
      const cx = x + s / 2, cy = y + s / 2;
      ctx.fillStyle = "rgba(0,0,0,0.42)";
      ctx.beginPath(); ctx.ellipse(cx, y + s * 0.84, s * 0.28, s * 0.1, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#2563eb";
      drawRoundedRect(cx - s * 0.22, cy - s * 0.02, s * 0.44, s * 0.34, Math.max(3, s * 0.1)); ctx.fill();
      ctx.fillStyle = "#fed7aa";
      ctx.beginPath(); ctx.arc(cx, cy - s * 0.1, s * 0.21, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#facc15";
      ctx.beginPath(); ctx.arc(cx, cy - s * 0.16, s * 0.22, Math.PI, 0); ctx.fill();
      ctx.fillRect(cx - s * 0.25, cy - s * 0.18, s * 0.5, s * 0.06);
      let ex = 0, ey = 0;
      if (dir === "L") ex = -s * 0.06;
      if (dir === "R") ex = s * 0.06;
      if (dir === "U") ey = -s * 0.04;
      if (dir === "D") ey = s * 0.04;
      ctx.fillStyle = "#1e293b";
      ctx.beginPath();
      ctx.arc(cx - s * 0.07 + ex, cy - s * 0.07 + ey, Math.max(1.5, s * 0.032), 0, Math.PI * 2);
      ctx.arc(cx + s * 0.07 + ex, cy - s * 0.07 + ey, Math.max(1.5, s * 0.032), 0, Math.PI * 2);
      ctx.fill();
    }

    function drawFrame(now) {
      if (!levelData) return;
      const rows = levelData.rows, cols = levelData.cols;
      const walls = levelData.walls, goals = levelData.goals, list = levelData.list;
      const state = manualState || list[currentStep];

      const tileSize = Math.floor(Math.min(520 / cols, 280 / rows));
      const boardW = tileSize * cols, boardH = tileSize * rows;
      if (canvas.width !== boardW || canvas.height !== boardH) {
        canvas.width = boardW;
        canvas.height = boardH;
      }
      ctx.clearRect(0, 0, boardW, boardH);

      let t = 1;
      if (!manualState && anim.active) {
        t = Math.min(1, (now - anim.startTime) / anim.duration);
        t = 1 - Math.pow(1 - t, 3);
        if (t >= 1) anim.active = false;
      }

      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const x = c * tileSize, y = r * tileSize, key = r + "," + c;
          if (walls.has(key)) drawWall(x, y, tileSize);
          else {
            drawFloor(x, y, tileSize, r, c);
            if (goals.has(key)) drawGoal(x, y, tileSize, now);
          }
        }
      }

      state.boxes.forEach(function (bKey) {
        const parts = bKey.split(",");
        const br = Number(parts[0]), bc = Number(parts[1]);
        let drawR = br, drawC = bc;
        if (!manualState && anim.active && anim.movedBoxTo && anim.movedBoxTo[0] === br && anim.movedBoxTo[1] === bc) {
          drawR = anim.movedBoxFrom[0] + (anim.movedBoxTo[0] - anim.movedBoxFrom[0]) * t;
          drawC = anim.movedBoxFrom[1] + (anim.movedBoxTo[1] - anim.movedBoxFrom[1]) * t;
        }
        drawBox(drawC * tileSize, drawR * tileSize, tileSize, goals.has(bKey));
      });

      let pr = state.player[0], pc = state.player[1];
      if (!manualState && anim.active) {
        pr = anim.fromPlayer[0] + (anim.toPlayer[0] - anim.fromPlayer[0]) * t;
        pc = anim.fromPlayer[1] + (anim.toPlayer[1] - anim.fromPlayer[1]) * t;
      }
      drawPlayer(pc * tileSize, pr * tileSize, tileSize, state.dir);

      for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.r += p.vr; p.c += p.vc; p.life -= 0.05;
        if (p.life <= 0) { particles.splice(i, 1); continue; }
        ctx.fillStyle = "rgba(253, 224, 71, " + (p.life * 0.7) + ")";
        ctx.beginPath(); ctx.arc(p.c * tileSize, p.r * tileSize, tileSize * 0.07 * p.life, 0, Math.PI * 2); ctx.fill();
      }
    }

    function loop(now) {
      drawFrame(now);
      requestAnimationFrame(loop);
    }

    selectLevel(0);
    requestAnimationFrame(loop);
  </script>
</body>
</html>
"""


def launch_visualizer(results: list[dict], score: int, passed: int) -> str:
    """채점 결과를 HTML 게임 그래픽 뷰어로 생성하고 브라우저에서 엽니다."""
    payload = {
        "score": score,
        "passed": passed,
        "levels": results,
    }
    html = HTML_TEMPLATE.replace("__DATA_JSON__", json.dumps(payload, ensure_ascii=False))
    out_path = os.path.join(tempfile.gettempdir(), "sokoban_play_preview.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    webbrowser.open(f"file:///{out_path.replace(os.sep, '/')}")
    return out_path


def main() -> None:
    results = []
    passed = 0

    for lvl in LEVELS:
        moves = solver.solve(lvl["map"])
        ok, msg = grader.verify_solution(lvl["map"], moves)
        if ok:
            passed += 1
        results.append({
            "id": lvl["id"],
            "name": lvl["name"],
            "map": lvl["map"],
            "moves": moves if ok else "",
            "passed": ok,
            "message": msg,
        })

    score = int(round(100 * passed / len(LEVELS)))
    out_path = launch_visualizer(results, score, passed)
    print(f"시각화 파일 생성 완료: {out_path}")
    print(f"현재 점수: {score} / 100점 ({passed}/{len(LEVELS)} 통과)")


if __name__ == "__main__":
    main()
