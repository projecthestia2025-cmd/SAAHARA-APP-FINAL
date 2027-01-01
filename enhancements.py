"""Optional presentation enhancements. No chatbot or assessment logic is changed."""

import streamlit as st

# Keep the existing theme variables: --bg, --card, --text, --accent and --soft.
# The CSS below operates on the existing interface without replacing it.
MOTION_CSS = """
<style>
@keyframes sahaara-enter {
  from { opacity:.72; transform:translateY(9px); }
  to { opacity:1; transform:translateY(0); }
}
@keyframes sahaara-breathe {
  0%,100% { box-shadow:0 0 0 0 rgba(129,118,158,.14); }
  50% { box-shadow:0 0 0 10px rgba(129,118,158,.05); }
}
@keyframes sahaara-dot {
  0%, 70%, 100% { transform:translateY(0); opacity:.55; }
  35% { transform:translateY(-4px); opacity:1; }
}
/* Slow, subtle entry rather than rapid motion or large movements. */
.hero { animation:sahaara-enter .55s ease-out both; }
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"],
.block-container [data-testid="stVerticalBlockBorderWrapper"] {
  transition:box-shadow .24s ease, border-color .24s ease;
}
.block-container [data-testid="stVerticalBlockBorderWrapper"]:hover {
  box-shadow:0 8px 22px rgba(76,62,102,.12);
  border-color:var(--accent);
}
.stButton button, .stFormSubmitButton button {
  transition:transform .2s ease, background-color .2s ease, box-shadow .2s ease;
}
.stButton button:not(:disabled):hover, .stFormSubmitButton button:not(:disabled):hover {
  transform:translateY(-2px);
}
[data-testid="stPopover"] > button {
  animation:sahaara-breathe 5s ease-in-out 2;
}
[data-testid="stChatMessage"], [data-testid="stAlert"], .sahaara-result-intro {
  animation:sahaara-enter .4s ease-out both;
}
[data-testid="stProgress"] [role="progressbar"] > div { transition:width .3s ease-out; }
.sahaara-thinking {
  display:flex; align-items:center; gap:5px; padding:8px 0; color:var(--text);
}
.sahaara-thinking i {
  display:inline-block; width:7px; height:7px; border-radius:50%;
  background:var(--accent); animation:sahaara-dot 1.2s ease-in-out infinite;
}
.sahaara-thinking i:nth-child(2) { animation-delay:.15s; }
.sahaara-thinking i:nth-child(3) { animation-delay:.30s; }
.sahaara-thinking span { margin-left:8px; font-size:.86rem; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration:.001s !important; animation-iteration-count:1 !important;
    transition-duration:.001s !important; scroll-behavior:auto !important;
  }
}
</style>
"""
REDUCED_CSS = """
<style>
*, *::before, *::after {
  animation-duration:.001s !important; animation-iteration-count:1 !important;
  transition-duration:.001s !important; scroll-behavior:auto !important;
}
</style>
"""

# A short, separate HTML component plays the student's chosen local file.
# No local audio file is sent to the server. The browser controls playback.
# This avoids autoplay, external music services, and music downloads.
MUSIC_HTML = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing:border-box; }
body { margin:0; background:transparent; color:inherit; font:13px system-ui,sans-serif; }
.wrap { display:grid; gap:9px; }
label, output, small { color:inherit; }
.file-label { display:block; }
input[type=file] { display:block; width:100%; font:inherit; }
button { background:#66567f; color:white; border:0; border-radius:9px;
  cursor:pointer; padding:9px 12px; font:600 13px system-ui,sans-serif; }
button[disabled] { opacity:.55; cursor:default; }
button:focus-visible, input:focus-visible { outline:2px solid #a99bd5; outline-offset:2px; }
.controls { display:flex; gap:8px; align-items:center; }
#volume { width:100%; accent-color:#81769e; }
#status { min-height:34px; overflow-wrap:anywhere; }
</style>
</head>
<body>
<div class="wrap">
  <label class="file-label">Choose your MP3 or WAV
    <input id="musicFile" type="file" accept="audio/mpeg,audio/wav,audio/x-wav,audio/ogg,audio/mp4,.mp3,.wav,.ogg,.m4a">
  </label>
  <div class="controls">
    <button id="play" type="button" disabled>Play music</button>
    <button id="clear" type="button" disabled>Remove</button>
  </div>
  <label>Volume <output id="volumeText">20%</output>
    <input id="volume" type="range" aria-label="Music volume" min="0" max="100" value="20">
  </label>
  <label><input type="checkbox" id="loop" checked> Repeat music</label>
  <small id="status" role="status">Music is off. Choose a local audio file.</small>
  <audio id="audio" preload="metadata" loop></audio>
</div>
<script>
const audio = document.getElementById('audio');
const file = document.getElementById('musicFile');
const play = document.getElementById('play');
const clear = document.getElementById('clear');
const status = document.getElementById('status');
const volume = document.getElementById('volume');
let fileUrl = null;
// Playback starts quietly, only after the student actively chooses Play.
audio.volume = .2;
function releaseFile() {
  audio.pause();
  audio.removeAttribute('src');
  audio.load();
  if (fileUrl) URL.revokeObjectURL(fileUrl);
  fileUrl = null;
}
file.addEventListener('change', () => {
  releaseFile();
  const chosen = file.files && file.files[0];
  if (!chosen) { play.disabled = true; clear.disabled = true; status.textContent = 'Music is off.'; return; }
  if (chosen.size > 50 * 1024 * 1024) {
    file.value = ''; play.disabled = true; clear.disabled = true;
    status.textContent = 'Please choose an audio file under 50 MB.'; return;
  }
  fileUrl = URL.createObjectURL(chosen);
  audio.src = fileUrl;
  play.disabled = false;
  clear.disabled = false;
  status.textContent = chosen.name + ' is ready.';
});
play.addEventListener('click', async () => {
  if (!audio.paused) { audio.pause(); return; }
  try { await audio.play(); } catch (error) {
    status.textContent = 'This audio could not be played. Try an MP3 or WAV.';
  }
});
audio.addEventListener('play', () => { play.textContent = 'Pause music'; status.textContent = 'Background music is playing.'; });
audio.addEventListener('pause', () => { play.textContent = 'Play music'; if (fileUrl) status.textContent = 'Music paused.'; });
audio.addEventListener('ended', () => { status.textContent = 'Music ended.'; });
clear.addEventListener('click', () => {
  releaseFile(); file.value = ''; play.disabled = true; clear.disabled = true;
  play.textContent = 'Play music'; status.textContent = 'Music is off.';
});
volume.addEventListener('input', () => {
  audio.volume = Number(volume.value)/100;
  document.getElementById('volumeText').value = volume.value + '%';
});
document.getElementById('loop').addEventListener('change', event => { audio.loop = event.target.checked; });
// Follow the selected/OS theme without storing or sending the audio.
document.body.style.color = 'SAHAARA_PLAYER_TEXT';
</script>
</body>
</html>
"""


def render_music_controls():
    """Keep the iframe in a fixed sidebar position across page navigation."""
    st.divider()
    st.markdown("### Background music")
    st.caption("Optional. Choose music from your device and press Play.")
    # Explicit user control is always required. The chosen file is local to
    # the embedded browser component, not the chatbot or website server.
    player_text = "#eae6f2" if st.session_state.get("mode") == "Dark" else "#34304f"
    st.components.v1.html(MUSIC_HTML.replace("SAHAARA_PLAYER_TEXT", player_text), height=240, scrolling=False)
    st.toggle("Reduce animations", key="sahaara_reduce_motion", value=False)


def render_motion_styles():
    """Add theme-compatible motion after the original theme stylesheet."""
    st.markdown(MOTION_CSS, unsafe_allow_html=True)
    if st.session_state.get("sahaara_reduce_motion", False):
        st.markdown(REDUCED_CSS, unsafe_allow_html=True)


GROUND_EXTRA = """
.breath-circle { box-shadow:0 0 0 13px rgba(129,118,158,.12),0 0 0 24px rgba(129,118,158,.07); }
.sense { transition:transform .2s ease,background .2s ease; border:1px solid transparent; }
.sense:hover, .sense:focus-visible { transform:translateY(-3px); background:#ddd3ec; border-color:#81769e; }
@media (max-width:500px) { .ground-grid { grid-template-columns:repeat(3,1fr); } }
@media (prefers-reduced-motion:reduce) {
  *, *::before, *::after { animation-duration:.001s!important;animation-iteration-count:1!important;transition-duration:.001s!important; }
}
"""
GROUND_REDUCED = """
*, *::before, *::after { animation-duration:.001s!important;animation-iteration-count:1!important;transition-duration:.001s!important; }
"""


def enhance_ground(ground_html):
    """Extend the original embedded grounding screen without altering its timer."""
    extra = GROUND_EXTRA
    if st.session_state.get("sahaara_reduce_motion", False):
        extra += GROUND_REDUCED
    return ground_html.replace("</style>", extra + "</style>", 1)
