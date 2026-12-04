"""Demo del asistente Klaren's para Valledupar (RAG + Ollama)."""
import json
import os
import re
from pathlib import Path
from html import escape as xml_escape
from urllib.request import Request, urlopen

from dotenv import load_dotenv

import streamlit as st
import streamlit.components.v1 as components

from rag_chain import get_rag_chain


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY", "").strip()
AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION", "").strip()
AZURE_SPEECH_VOICE = "es-CO-SalomeNeural"
AZURE_SPEECH_READY = bool(AZURE_SPEECH_KEY and AZURE_SPEECH_REGION)
DEMO_ASSETS = BASE_DIR / "assets" / "demo"
LOGO_PATH = DEMO_ASSETS / "klarens_logo.png"
COW_PATH = DEMO_ASSETS / "vaca_helado.png"
VIDEO_PATH = DEMO_ASSETS / "vaca_360.mp4"

# Colores RGB declarados en el manual; se usa Arial por el acuerdo de la reunion.
BRAND_BLUE = "#002579"
BRAND_GREEN = "#009E35"

st.set_page_config(
    page_title="Klaren's | Guía de Valledupar",
    page_icon="🤖",
    layout="wide",
)

st.markdown(
    f"""
    <style>
    html, body, [class*="css"] {{
        font-family: Arial, Helvetica, sans-serif;
    }}
    .stApp {{
        background: #F5F7FC;
        color: #1D2740;
    }}
    [data-testid="stHeader"] {{
        background: rgba(245, 247, 252, 0.92);
    }}
    .block-container {{
        max-width: 1380px;
        padding-top: 1.1rem;
        padding-bottom: 2.3rem;
    }}
    h1, h2, h3 {{
        color: {BRAND_BLUE};
    }}
    .brand-kicker {{
        color: {BRAND_GREEN};
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin: 0.45rem 0 0.15rem;
    }}
    .brand-title {{
        color: {BRAND_BLUE};
        font-size: clamp(1.6rem, 3vw, 2.3rem);
        font-weight: 700;
        line-height: 1.1;
        margin: 0;
    }}
    .brand-subtitle {{
        color: #5E6880;
        font-size: 1rem;
        margin-top: 0.45rem;
    }}
    .brand-pill {{
        display: inline-block;
        background: #E8F3EC;
        color: {BRAND_BLUE};
        border: 1px solid #D3E7D9;
        border-radius: 999px;
        padding: 0.45rem 0.8rem;
        font-size: 0.88rem;
        font-weight: 600;
        margin: 0.35rem 0;
    }}
    .brand-line {{
        height: 5px;
        background: linear-gradient(90deg, {BRAND_BLUE} 0 78%, {BRAND_GREEN} 78% 100%);
        border-radius: 999px;
        margin: 1rem 0 1.5rem;
    }}
    .panel-kicker {{
        color: {BRAND_GREEN};
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }}
    .hint-chip {{
        display: inline-block;
        background: #FFFFFF;
        border: 1px solid #E0E6F0;
        border-radius: 999px;
        color: #46536D;
        font-size: 0.78rem;
        margin: 0.15rem 0.25rem 0.7rem 0;
        padding: 0.35rem 0.65rem;
    }}
    .character-title {{
        color: {BRAND_BLUE};
        font-size: 1.1rem;
        font-weight: 700;
        margin: 0.2rem 0 0;
    }}
    .character-note {{
        color: #5E6880;
        font-size: 0.88rem;
        line-height: 1.45;
        margin: 0.25rem 0 0.8rem;
    }}
    div[data-testid="stChatMessage"] {{
        background: #FFFFFF;
        border: 1px solid #E3E8F1;
        border-radius: 18px;
        padding: 0.95rem 1rem;
        margin-bottom: 0.65rem;
    }}
    div[data-testid="stChatInput"] {{
        background: #FFFFFF;
        border: 1px solid #D9E1EE;
        border-radius: 14px;
    }}
    div[data-testid="stImage"] img {{
        object-fit: contain;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

logo_col, title_col, badge_col = st.columns([0.75, 3.8, 1.5])
with logo_col:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=106)
with title_col:
    st.markdown("<div class='brand-kicker'>Asistente virtual · Valledupar</div>", unsafe_allow_html=True)
    st.markdown("<div class='brand-title'>Guía turística Klaren’s</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='brand-subtitle'>Historia, cultura vallenata, turismo y productos Klaren’s</div>",
        unsafe_allow_html=True,
    )
with badge_col:
    st.markdown(
        "<div class='brand-pill'>🤖 Asistente virtual de Klaren’s</div><br>"
        "<div class='brand-pill'>🪗 Cultura vallenata · 🍦</div>",
        unsafe_allow_html=True,
    )

st.markdown("<div class='brand-line'></div>", unsafe_allow_html=True)


@st.cache_resource
def load_chain():
    return get_rag_chain()


def clean_spoken_text(text: str) -> str:
    """Quita formato Markdown básico antes de generar el audio."""
    text = re.sub(r"(?s)\x60{3}.*?\x60{3}", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"(?m)^\s*[-•]\s*", "", text)
    return re.sub(r"[*_#>]", "", text).replace(chr(96), "").strip()


def synthesize_azure_salome(text: str) -> bytes:
    """Genera un MP3 con la voz colombiana Salomé de Azure Speech."""
    if not AZURE_SPEECH_READY:
        raise RuntimeError("Falta configurar Azure Speech.")

    spoken_text = xml_escape(clean_spoken_text(text))
    ssml = (
        '<speak version="1.0" xml:lang="es-CO">'
        f'<voice name="{AZURE_SPEECH_VOICE}">'
        f'<prosody rate="0.98">{spoken_text}</prosody>'
        '</voice></speak>'
    )
    endpoint = (
        f"https://{AZURE_SPEECH_REGION}.tts.speech.microsoft.com/"
        "cognitiveservices/v1"
    )
    request = Request(
        endpoint,
        data=ssml.encode("utf-8"),
        headers={
            "Ocp-Apim-Subscription-Key": AZURE_SPEECH_KEY,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            "User-Agent": "klarens-rag-demo",
        },
        method="POST",
    )
    with urlopen(request, timeout=25) as response:
        audio = response.read()
    if not audio:
        raise RuntimeError("Azure Speech devolvió audio vacío.")
    return audio


def render_voice_selector() -> None:
    """Lista y permite probar las voces en español disponibles en el navegador."""
    html = """
    <div style="display:flex;align-items:center;gap:8px;font:13px Arial,sans-serif;color:#46536D;">
      <label for="klarens-voice-select">Voz:</label>
      <select id="klarens-voice-select"
        style="max-width:230px;border:1px solid #D9E1EE;border-radius:8px;padding:6px;background:white;color:#002579;">
        <option>Cargando voces en español…</option>
      </select>
      <button id="klarens-voice-preview" type="button"
        style="border:1px solid #D9E1EE;border-radius:999px;padding:6px 10px;background:white;color:#002579;cursor:pointer;"
        disabled>Probar</button>
    </div>
    <script>
      const host = window.parent;
      const speech = host.speechSynthesis || window.speechSynthesis;
      const select = document.getElementById("klarens-voice-select");
      const preview = document.getElementById("klarens-voice-preview");
      const storageKey = "klarens_tts_voice_uri";
      let spanishVoices = [];
      function loadVoices() {
        spanishVoices = speech.getVoices()
          .filter((voice) => voice.lang.toLowerCase().startsWith("es"))
          .sort((a, b) => {
            const ac = a.lang.toLowerCase().startsWith("es-co") ? 0 : 1;
            const bc = b.lang.toLowerCase().startsWith("es-co") ? 0 : 1;
            return ac - bc || a.name.localeCompare(b.name);
          });
        select.replaceChildren();
        if (!spanishVoices.length) {
          const option = document.createElement("option");
          option.textContent = "No hay voces españolas disponibles";
          select.appendChild(option);
          preview.disabled = true;
          return;
        }
        spanishVoices.forEach((voice) => {
          const option = document.createElement("option");
          option.value = voice.voiceURI;
          option.textContent = voice.name + " (" + voice.lang + ")";
          select.appendChild(option);
        });
        const saved = host.localStorage.getItem(storageKey);
        const preferred = spanishVoices.find((voice) => voice.voiceURI === saved)
          || spanishVoices.find((voice) => voice.lang.toLowerCase().startsWith("es-co"))
          || spanishVoices[0];
        select.value = preferred.voiceURI;
        host.localStorage.setItem(storageKey, preferred.voiceURI);
        preview.disabled = false;
      }
      select.addEventListener("change", () => host.localStorage.setItem(storageKey, select.value));
      preview.addEventListener("click", () => {
        const voice = spanishVoices.find((item) => item.voiceURI === select.value);
        const utterance = new host.SpeechSynthesisUtterance(
          "Hola, soy el asistente virtual de Klaren’s. Te acompaño a descubrir Valledupar."
        );
        utterance.lang = voice ? voice.lang : "es-CO";
        utterance.rate = 0.98;
        if (voice) utterance.voice = voice;
        speech.cancel();
        speech.speak(utterance);
      });
      loadVoices();
      speech.onvoiceschanged = loadVoices;
      setTimeout(loadVoices, 500);
    </script>
    """
    components.html(html, height=52, scrolling=False)


def render_tts_action(enabled: bool, text: str | None = None) -> None:
    """Controla la lectura automática en la ventana principal del navegador."""
    if not enabled:
        action = "cancel"
    elif text is not None:
        action = "speak"
    else:
        action = "idle"

    spoken_text = text or ""
    spoken_text = spoken_text.translate(str.maketrans("", "", "*_#>")).replace(chr(96), "")
    safe_text = json.dumps(spoken_text, ensure_ascii=False).replace("</", "<\\/")
    html = """
    <script>
      const action = "__ACTION__";
      const textToRead = __TEXT__;
      try {
        const host = window.parent;
        const speech = host.speechSynthesis || window.speechSynthesis;
        const Utterance = host.SpeechSynthesisUtterance || window.SpeechSynthesisUtterance;
        if (speech && action === "cancel") {
          speech.cancel();
        } else if (speech && action === "speak" && Utterance) {
          speech.cancel();
          const utterance = new Utterance(textToRead);
          utterance.lang = "es-CO";
          utterance.rate = 0.98;
          const voices = speech.getVoices();
          const selectedUri = host.localStorage.getItem("klarens_tts_voice_uri");
          const selected = voices.find((voice) => voice.voiceURI === selectedUri);
          const colombian = voices.find((voice) => voice.lang.toLowerCase().startsWith("es-co"));
          const spanish = voices.find((voice) => voice.lang.toLowerCase().startsWith("es"));
          const voice = selected || colombian || spanish;
          if (voice) {
            utterance.voice = voice;
            utterance.lang = voice.lang;
          }
          speech.speak(utterance);
        }
      } catch (error) {
        console.warn("No fue posible controlar la voz del asistente.", error);
      }
    </script>
    """
    html = html.replace("__ACTION__", action).replace("__TEXT__", safe_text)
    components.html(html, height=1, scrolling=False)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "¡Hola! Soy el asistente virtual de Klaren’s y guía de Valledupar. "
                "Puedo ayudarte con la historia, la cultura vallenata, el turismo y "
                "la información de Klaren’s disponible en mi base de conocimiento. "
                "¿Qué te gustaría descubrir?"
            ),
        }
    ]

chat_col, character_col = st.columns([1.75, 0.85], gap="large")

with chat_col:
    st.markdown("<div class='panel-kicker'>🤖 Conversación</div>", unsafe_allow_html=True)
    st.subheader("¿Qué quieres descubrir?")
    st.caption("Activa Texto a Voz para que el asistente lea automáticamente cada respuesta nueva.")
    tts_enabled = st.toggle(
        "Texto a Voz",
        value=False,
        key="tts_enabled",
        help="Mientras esté activado, el navegador leerá las respuestas nuevas en voz alta.",
    )
    if AZURE_SPEECH_READY:
        st.caption("Voz activa: Salomé de Azure · español de Colombia.")
    else:
        st.caption(
            "Voz de respaldo: navegador. Configura AZURE_SPEECH_KEY y "
            "AZURE_SPEECH_REGION en .env para activar Salomé de Azure."
        )
        render_voice_selector()
    render_tts_action(tts_enabled)
    st.markdown(
        "<span class='hint-chip'>Historia de Valledupar</span>"
        "<span class='hint-chip'>Cultura vallenata</span>"
        "<span class='hint-chip'>Turismo y gastronomía</span>"
        "<span class='hint-chip'>Productos Klaren’s</span>",
        unsafe_allow_html=True,
    )

    for index, message in enumerate(st.session_state.messages):
        avatar = "🤖" if message["role"] == "assistant" else "👤"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if tts_enabled and message.get("audio"):
                st.audio(
                    message["audio"],
                    format="audio/mp3",
                    autoplay=False,
                )

    prompt = st.chat_input("Escribe tu pregunta sobre Klaren’s o Valledupar…")
    if prompt and prompt.strip():
        question = prompt.strip()
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user", avatar="👤"):
            st.markdown(question)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Consultando la guía…"):
                try:
                    response = load_chain().invoke(question)
                except Exception:
                    response = (
                        "No pude consultar la base de conocimiento en este momento. "
                        "Verifica que Ollama esté activo y que los modelos del proyecto "
                        "estén disponibles; luego vuelve a intentarlo."
                    )
            st.markdown(response)
            response_audio = None
            if tts_enabled:
                if AZURE_SPEECH_READY:
                    try:
                        with st.spinner("Generando voz de Salomé…"):
                            response_audio = synthesize_azure_salome(response)
                        render_tts_action(False)
                        st.audio(
                            response_audio,
                            format="audio/mp3",
                            autoplay=True,
                        )
                    except Exception:
                        st.warning(
                            "No se pudo generar la voz de Salomé en Azure. "
                            "Usaré una voz española disponible en el navegador para esta respuesta."
                        )
                        render_tts_action(True, response)
                else:
                    render_tts_action(True, response)

        assistant_message = {"role": "assistant", "content": response}
        if response_audio is not None:
            assistant_message["audio"] = response_audio
        st.session_state.messages.append(assistant_message)

with character_col:
    st.markdown("<div class='panel-kicker'>🍦 Personaje Klaren’s</div>", unsafe_allow_html=True)
    st.markdown("<div class='character-title'>¡Hola, soy tu guía!</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='character-note'>Conoce Valledupar, su música, sus lugares y los sabores de Klaren’s.</div>",
        unsafe_allow_html=True,
    )
    if COW_PATH.exists():
        st.image(str(COW_PATH), width=340, caption="Personaje de Klaren’s")
    if VIDEO_PATH.exists():
        with st.expander("▶ Ver al personaje en movimiento"):
            st.video(str(VIDEO_PATH))
    st.caption("🤖 Guía de Valledupar · Cultura vallenata 🪗")
