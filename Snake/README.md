# T001_Snake

Juego clásico de **Snake** embebido en **Streamlit** mediante `streamlit.components.v1.html` (HTML5 Canvas + JavaScript), pensado como práctica de componentes interactivos y flujo de trabajo con Git/VS Code.

## Características
- Tablero interactivo con control por flechas del teclado y botón de reinicio.
- Barra lateral en Streamlit para ajustar velocidad (ms/paso) y tamaño de celda (px).
- Seguimiento de puntuación y récord de sesión en `st.session_state`.

## Requisitos
- Python 3.10+
- `streamlit`

## Ejecución en local
```bash
python -m streamlit run app.py

## Ejecucion remoto 
https://share.streamlit.io/
https://bpkpgqdtpfnmbvuujv77ys.streamlit.app/

