import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="T001_Snake | Streamlit",
    page_icon="🐍",
    layout="centered",
)

if "best_score" not in st.session_state:
    st.session_state.best_score = 0

st.title("🐍 Snake Attak: Maria & Bel.la Charles ")
st.caption("Usa el teclado, desliza sobre el tablero o pulsa los cursores en pantalla.")

with st.sidebar:
    st.header("Controles")
    speed = st.slider(
        "Velocidad (ms por paso)",
        min_value=60,
        max_value=240,
        value=120,
        step=10,
    )
    grid_size = st.selectbox("Tamaño de celda (px)", options=[16, 20, 24], index=1)
    board_px = 420

    st.metric("Récord de sesión", st.session_state.best_score)

    manual_best = st.number_input(
        "Registrar puntuación máxima",
        min_value=0,
        step=1,
        value=st.session_state.best_score,
    )
    if st.button("Actualizar récord"):
        st.session_state.best_score = max(st.session_state.best_score, int(manual_best))
        st.rerun()

snake_html = f"""
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <style>
    * {{
      box-sizing: border-box;
    }}
    body {{
      margin: 0;
      padding: 8px 4px 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
      font-family: system-ui, -apple-system, sans-serif;
      background: #0e1117;
      color: #fafafa;
      user-select: none;
      -webkit-user-select: none;
    }}
    .game-wrap {{
      width: 100%;
      max-width: {board_px}px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}
    #hud {{
      width: 100%;
      margin-bottom: 10px;
      font-size: 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .hud-group {{
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
    }}
    canvas {{
      width: 100%;
      max-width: {board_px}px;
      aspect-ratio: 1 / 1;
      height: auto;
      background: #161b22;
      border: 2px solid #30363d;
      border-radius: 8px;
      outline: none;
      touch-action: none;
    }}
    button {{
      padding: 7px 12px;
      border: none;
      border-radius: 6px;
      background: #ff4b4b;
      color: #ffffff;
      cursor: pointer;
      font-weight: 600;
    }}
    button:hover {{
      background: #ff6464;
    }}

    /* Cruceta de cursores en pantalla */
    #dpad {{
      margin-top: 14px;
      display: grid;
      grid-template-columns: repeat(3, 60px);
      grid-template-rows: repeat(2, 60px);
      gap: 8px;
      justify-content: center;
      align-items: center;
    }}
    .ctrl-btn {{
      width: 60px;
      height: 60px;
      padding: 0;
      font-size: 22px;
      border-radius: 12px;
      background: #21262d;
      border: 2px solid #30363d;
      color: #fafafa;
      display: flex;
      align-items: center;
      justify-content: center;
      touch-action: manipulation;
    }}
    .ctrl-btn:hover {{
      background: #30363d;
    }}
    .ctrl-btn:active,
    .ctrl-btn.is-active {{
      background: #2ecc71;
      border-color: #2ecc71;
      color: #0e1117;
      transform: scale(0.95);
    }}
    #btn-up    {{ grid-column: 2; grid-row: 1; }}
    #btn-left  {{ grid-column: 1; grid-row: 2; }}
    #btn-down  {{ grid-column: 2; grid-row: 2; }}
    #btn-right {{ grid-column: 3; grid-row: 2; }}

    @media (max-width: 520px) {{
      #hud {{
        font-size: 13px;
      }}
      #dpad {{
        grid-template-columns: repeat(3, 72px);
        grid-template-rows: repeat(2, 68px);
        gap: 10px;
      }}
      .ctrl-btn {{
        width: 72px;
        height: 68px;
        font-size: 26px;
      }}
    }}
  </style>
</head>
<body>
  <div class="game-wrap">
    <div id="hud">
      <div class="hud-group">
        <span>Puntos: <strong id="score">0</strong></span>
        <span>Mejor: <strong id="best">0</strong></span>
        <span id="status">Jugando</span>
      </div>
      <button id="restart" type="button">Reiniciar</button>
    </div>

    <canvas id="board" width="{board_px}" height="{board_px}" tabindex="0"></canvas>

    <div id="dpad">
      <button id="btn-up" class="ctrl-btn" type="button" aria-label="Arriba">▲</button>
      <button id="btn-left" class="ctrl-btn" type="button" aria-label="Izquierda">◀</button>
      <button id="btn-down" class="ctrl-btn" type="button" aria-label="Abajo">▼</button>
      <button id="btn-right" class="ctrl-btn" type="button" aria-label="Derecha">▶</button>
    </div>
  </div>

  <script>
    const canvas = document.getElementById("board");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const bestEl = document.getElementById("best");
    const statusEl = document.getElementById("status");
    const restartBtn = document.getElementById("restart");

    const grid = {grid_size};
    const cells = Math.floor(canvas.width / grid);
    const stepMs = {speed};

    let snake, dir, dirQueue, food, score, bestScore = 0, gameOver, timer;

    function randomFood() {{
      let pos;
      do {{
        pos = {{
          x: Math.floor(Math.random() * cells),
          y: Math.floor(Math.random() * cells),
        }};
      }} while (snake.some(s => s.x === pos.x && s.y === pos.y));
      return pos;
    }}

    function resetGame() {{
      const startX = Math.floor(cells / 2);
      const startY = Math.floor(cells / 2);
      snake = [
        {{ x: startX, y: startY }},
        {{ x: startX - 1, y: startY }},
        {{ x: startX - 2, y: startY }},
      ];
      dir = {{ x: 1, y: 0 }};
      dirQueue = [];
      score = 0;
      gameOver = false;
      scoreEl.textContent = score;
      statusEl.textContent = "Jugando";
      food = randomFood();
      clearInterval(timer);
      timer = setInterval(tick, stepMs);
      draw();
    }}

    function enqueueDirection(dx, dy) {{
      if (gameOver) return;
      const lastDir = dirQueue.length ? dirQueue[dirQueue.length - 1] : dir;
      if (dx === -lastDir.x && dy === -lastDir.y) return;
      if (dx === lastDir.x && dy === lastDir.y) return;
      if (dirQueue.length < 2) {{
        dirQueue.push({{ x: dx, y: dy }});
      }}
    }}

    function tick() {{
      if (gameOver) return;
      if (dirQueue.length > 0) {{
        dir = dirQueue.shift();
      }}
      const head = {{ x: snake[0].x + dir.x, y: snake[0].y + dir.y }};

      const hitWall = head.x < 0 || head.x >= cells || head.y < 0 || head.y >= cells;
      const hitSelf = snake.some(s => s.x === head.x && s.y === head.y);

      if (hitWall || hitSelf) {{
        gameOver = true;
        statusEl.textContent = "Fin de partida";
        clearInterval(timer);
        draw();
        return;
      }}

      snake.unshift(head);
      if (head.x === food.x && head.y === food.y) {{
        score += 1;
        if (score > bestScore) {{
          bestScore = score;
          bestEl.textContent = bestScore;
        }}
        scoreEl.textContent = score;
        food = randomFood();
      }} else {{
        snake.pop();
      }}
      draw();
    }}

    function draw() {{
      ctx.fillStyle = "#161b22";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.fillStyle = "#ff4b4b";
      ctx.fillRect(food.x * grid + 2, food.y * grid + 2, grid - 4, grid - 4);

      snake.forEach((seg, i) => {{
        ctx.fillStyle = i === 0 ? "#2ecc71" : "#27ae60";
        ctx.fillRect(seg.x * grid + 1, seg.y * grid + 1, grid - 2, grid - 2);
      }});
    }}

    // Teclado
    window.addEventListener("keydown", (e) => {{
      if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) {{
        e.preventDefault();
      }}
      if (e.key === "ArrowUp") enqueueDirection(0, -1);
      if (e.key === "ArrowDown") enqueueDirection(0, 1);
      if (e.key === "ArrowLeft") enqueueDirection(-1, 0);
      if (e.key === "ArrowRight") enqueueDirection(1, 0);
    }});

    // Botones táctiles / clic (pointerdown evita doble disparo o retraso en móvil)
    function bindDirButton(id, dx, dy) {{
      const btn = document.getElementById(id);
      const trigger = (e) => {{
        e.preventDefault();
        enqueueDirection(dx, dy);
        btn.classList.add("is-active");
        setTimeout(() => btn.classList.remove("is-active"), 110);
      }};
      btn.addEventListener("pointerdown", trigger);
    }}

    bindDirButton("btn-up", 0, -1);
    bindDirButton("btn-down", 0, 1);
    bindDirButton("btn-left", -1, 0);
    bindDirButton("btn-right", 1, 0);

    // Gestos swipe sobre el tablero
    let touchStartX = 0;
    let touchStartY = 0;
    const swipeThreshold = 24;

    canvas.addEventListener("touchstart", (e) => {{
      if (e.touches.length === 1) {{
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
      }}
    }}, {{ passive: true }});

    canvas.addEventListener("touchmove", (e) => {{
      e.preventDefault();
    }}, {{ passive: false }});

    canvas.addEventListener("touchend", (e) => {{
      if (!e.changedTouches.length) return;
      const dx = e.changedTouches[0].clientX - touchStartX;
      const dy = e.changedTouches[0].clientY - touchStartY;
      if (Math.abs(dx) < swipeThreshold && Math.abs(dy) < swipeThreshold) return;

      if (Math.abs(dx) > Math.abs(dy)) {{
        enqueueDirection(dx > 0 ? 1 : -1, 0);
      }} else {{
        enqueueDirection(0, dy > 0 ? 1 : -1);
      }}
    }}, {{ passive: true }});

    restartBtn.addEventListener("click", resetGame);
    resetGame();
  </script>
</body>
</html>
"""

components.html(snake_html, height=board_px + 255, scrolling=False)
