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
st.caption("Haz clic dentro del tablero y usa las flechas del teclado para moverte.")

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
  <style>
    body {{
      margin: 0;
      padding: 8px 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      font-family: system-ui, -apple-system, sans-serif;
      background: #0e1117;
      color: #fafafa;
    }}
    #hud {{
      width: {board_px}px;
      margin-bottom: 10px;
      font-size: 15px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .hud-group {{
      display: flex;
      gap: 14px;
      align-items: center;
    }}
    canvas {{
      background: #161b22;
      border: 2px solid #30363d;
      border-radius: 8px;
      outline: none;
    }}
    button {{
      padding: 6px 12px;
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
  </style>
</head>
<body>
  <div id="hud">
    <div class="hud-group">
      <span>Puntuación: <strong id="score">0</strong></span>
      <span>Mejor local: <strong id="best">0</strong></span>
      <span id="status">Jugando</span>
    </div>
    <button id="restart" type="button">Reiniciar</button>
  </div>
  <canvas id="board" width="{board_px}" height="{board_px}" tabindex="0"></canvas>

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

    let snake, dir, nextDir, food, score, bestScore = 0, gameOver, timer;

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
      nextDir = {{ x: 1, y: 0 }};
      score = 0;
      gameOver = false;
      scoreEl.textContent = score;
      statusEl.textContent = "Jugando";
      food = randomFood();
      clearInterval(timer);
      timer = setInterval(tick, stepMs);
      draw();
      canvas.focus();
    }}

    function tick() {{
      if (gameOver) return;
      dir = nextDir;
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

      // Comida
      ctx.fillStyle = "#ff4b4b";
      ctx.fillRect(food.x * grid + 2, food.y * grid + 2, grid - 4, grid - 4);

      // Serpiente
      snake.forEach((seg, i) => {{
        ctx.fillStyle = i === 0 ? "#2ecc71" : "#27ae60";
        ctx.fillRect(seg.x * grid + 1, seg.y * grid + 1, grid - 2, grid - 2);
      }});
    }}

    window.addEventListener("keydown", (e) => {{
      if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) {{
        e.preventDefault();
      }}
      if (e.key === "ArrowUp" && dir.y !== 1) nextDir = {{ x: 0, y: -1 }};
      if (e.key === "ArrowDown" && dir.y !== -1) nextDir = {{ x: 0, y: 1 }};
      if (e.key === "ArrowLeft" && dir.x !== 1) nextDir = {{ x: -1, y: 0 }};
      if (e.key === "ArrowRight" && dir.x !== -1) nextDir = {{ x: 1, y: 0 }};
    }});

    restartBtn.addEventListener("click", resetGame);
    resetGame();
  </script>
</body>
</html>
"""

components.html(snake_html, height=board_px + 75, scrolling=False)
