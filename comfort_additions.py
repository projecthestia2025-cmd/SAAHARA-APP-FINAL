"""New visual waves and optional original Comfort Corner activities.

The prior reminder cards, theme options, chatbot, and assessment remain intact.
"""

from urllib.parse import urlparse, parse_qs
import re
import streamlit as st

# Two translucent, slowly moving wave shapes at the bottom of the hero.
# The CSS variables belong to the existing SAHAARA theme; no theme is replaced.
WAVE_CSS = """
<style>
@keyframes sahaara-wave-drift {
  0% { transform:translateX(0); }
  100% { transform:translateX(-50%); }
}
.hero { position:relative; isolation:isolate; overflow:hidden; padding-bottom:42px !important; }
.hero::before, .hero::after {
  content:""; position:absolute; left:0; bottom:0; width:200%; height:80px;
  pointer-events:none; z-index:-1; background-repeat:repeat-x;
  background-size:50% 100%;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 100' preserveAspectRatio='none'%3E%3Cpath d='M0 54 Q75 6 150 54 T300 54 T450 54 T600 54 V100 H0Z' fill='%2381769e'/%3E%3C/svg%3E");
  animation:sahaara-wave-drift 20s linear infinite;
  opacity:.12;
}
.hero::after {
  bottom:-9px; opacity:.18; height:67px; animation-duration:28s;
  animation-direction:reverse;
}
.hero h1, .hero p { position:relative; z-index:1; }
@media (prefers-reduced-motion: reduce) {
 .hero::before,.hero::after { animation:none !important; }
}
</style>
"""
NO_WAVES_MOTION = "<style>.hero::before,.hero::after { animation:none !important; }</style>"


def render_wave_styles():
    """Add waves to the existing homepage banner."""
    st.markdown(WAVE_CSS, unsafe_allow_html=True)
    if st.session_state.get("sahaara_reduce_motion", False):
        st.markdown(NO_WAVES_MOTION, unsafe_allow_html=True)


# This visual panel is an original, silent wave animation, rather than a
# third-party recording. It has a pause button and honours reduced motion.
WAVE_PANEL = r"""
<!doctype html><html lang="en"><head><meta charset="utf-8">
<style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui,sans-serif;color:THEME_TEXT}
.panel{border:1px solid THEME_SOFT;border-radius:18px;overflow:hidden;background:THEME_CARD}
.scene{height:150px;position:relative;overflow:hidden;background:linear-gradient(150deg,THEME_SOFT,THEME_CARD)}
.sun{position:absolute;left:calc(50% - 21px);top:22px;width:42px;height:42px;background:THEME_ACCENT;border-radius:50%;opacity:.42}
.wave{position:absolute;width:200%;height:95px;left:0;bottom:0;animation:flow 11s linear infinite}
.wave.two{bottom:-12px;animation-direction:reverse;animation-duration:16s;opacity:.65}
@keyframes flow{to{transform:translateX(-50%)}}
.paused .wave{animation-play-state:paused}
footer{display:flex;align-items:center;justify-content:space-between;padding:10px 14px;gap:10px}
button{background:THEME_ACCENT;color:#fff;border:0;border-radius:9px;padding:8px 12px;font:600 13px system-ui;cursor:pointer}
button:focus-visible{outline:2px solid THEME_TEXT;outline-offset:2px}
@media(prefers-reduced-motion:reduce){.wave{animation:none}}
.reduce .wave{animation:none}
</style></head>
<body><div class="panel REDUCE_CLASS" id="panel">
<div class="scene" aria-hidden="true"><div class="sun"></div>
<svg class="wave" viewBox="0 0 1200 100" preserveAspectRatio="none">
<path d="M0 40 Q75 5 150 40 T300 40 T450 40 T600 40 T750 40 T900 40 T1050 40 T1200 40V100H0Z" fill="THEME_ACCENT" opacity=".30"/>
</svg><svg class="wave two" viewBox="0 0 1200 100" preserveAspectRatio="none">
<path d="M0 25 Q75 55 150 25 T300 25 T450 25 T600 25 T750 25 T900 25 T1050 25 T1200 25V100H0Z" fill="THEME_ACCENT"/>
</svg></div>
<footer><span>Watch the gentle waves.</span><button id="pause" aria-pressed="false">Pause waves</button></footer>
</div><script>
const panel=document.getElementById('panel'),btn=document.getElementById('pause');
if(panel.classList.contains('reduce')||matchMedia('(prefers-reduced-motion: reduce)').matches){btn.textContent='Reduced motion';btn.disabled=true;}
btn.onclick=()=>{const paused=panel.classList.toggle('paused');btn.setAttribute('aria-pressed',String(paused));btn.textContent=paused?'Resume waves':'Pause waves';};
</script></body></html>
"""

# Two newly authored, self-contained games for the prototype. Neither requires
# a player account, score leaderboard, timer, or any external content/assets.
GAMES_HTML = r"""
<!doctype html><html lang="en"><head><meta charset="utf-8">
<style>
*{box-sizing:border-box}
body{margin:0;font:14px system-ui,sans-serif;color:THEME_TEXT}
.wrap{border-radius:16px;padding:12px;background:THEME_CARD;border:1px solid THEME_SOFT}
.tabs{display:flex;gap:7px;margin-bottom:12px}
button{font:inherit;cursor:pointer;border:1px solid THEME_ACCENT;border-radius:10px;padding:8px 12px;background:THEME_CARD;color:THEME_TEXT}
button[aria-pressed=true],.primary{background:THEME_ACCENT;color:#fff}
button:focus-visible{outline:2px solid THEME_ACCENT;outline-offset:2px}
header{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:8px 0}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;padding:10px 0}
.bubble{aspect-ratio:1;border:2px solid THEME_ACCENT;border-radius:50%;background:radial-gradient(circle at 30% 25%,THEME_CARD,THEME_SOFT);font-size:21px;transition:transform .2s,opacity .2s}
.bubble.popped{transform:scale(.8);opacity:.22;border-style:dashed;background:THEME_CARD}
.tile{min-height:65px;font-size:24px;background:THEME_SOFT;transition:transform .18s}
.tile.matched{background:THEME_CARD;border-style:dashed}
.tile:not(:disabled):hover,.bubble:not(:disabled):hover{transform:translateY(-2px)}
.message{min-height:22px;margin:7px 0;color:THEME_TEXT}
[hidden]{display:none!important}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
.reduce *{transition:none!important;animation:none!important}
</style></head><body>
<div class="wrap REDUCE_CLASS"><div class="tabs" aria-label="Mini games">
<button id="bubbleTab" aria-pressed="true">Bubble Pop</button><button id="memoryTab" aria-pressed="false">Memory Match</button>
</div>
<section id="bubbleGame">
  <header><span>Pop the bubbles at your own pace.</span><button id="resetBubbles">Reset</button></header>
  <div class="grid" id="bubbles"></div><div class="message" id="bubbleStatus" role="status">No timer. No rush.</div>
</section>
<section id="memoryGame" hidden>
  <header><span>Find the matching pairs.</span><button id="resetMemory">Reset</button></header>
  <div class="grid" id="tiles"></div><div class="message" id="memoryStatus" role="status">Take your time.</div>
</section></div>
<script>
const byId=id=>document.getElementById(id);
function tab(which){
  const bubble=which==='bubble';
  byId('bubbleGame').hidden=!bubble;byId('memoryGame').hidden=bubble;
  byId('bubbleTab').setAttribute('aria-pressed',String(bubble));byId('memoryTab').setAttribute('aria-pressed',String(!bubble));
}
byId('bubbleTab').onclick=()=>tab('bubble');byId('memoryTab').onclick=()=>tab('memory');
function resetBubbles(){
  const grid=byId('bubbles');grid.replaceChildren();let count=0;
  byId('bubbleStatus').textContent='No timer. No rush.';
  for(let i=0;i<12;i++){
    const b=document.createElement('button');b.className='bubble';b.textContent='✦';b.setAttribute('aria-label','Pop bubble '+(i+1));
    b.onclick=()=>{if(b.disabled)return;b.disabled=true;b.classList.add('popped');b.textContent='';count++;byId('bubbleStatus').textContent=count===12?'A quiet little break. All bubbles popped.':count+' of 12 bubbles popped.';};
    grid.appendChild(b);
  }
}
byId('resetBubbles').onclick=resetBubbles;resetBubbles();
let gameId=0;
function resetMemory(){
  const current=++gameId;const grid=byId('tiles');grid.replaceChildren();
  const symbols=['🌿','☁️','🌸','🌙','🌿','☁️','🌸','🌙'];
  // Shuffle the original tile symbols, without a competitive timer.
  for(let i=symbols.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[symbols[i],symbols[j]]=[symbols[j],symbols[i]];}
  let open=[],matched=0,waiting=false;byId('memoryStatus').textContent='Take your time.';
  symbols.forEach((symbol,index)=>{
    const b=document.createElement('button');b.className='tile';b.textContent='?';b.setAttribute('aria-label','Hidden card '+(index+1));
    b.onclick=()=>{
      if(waiting||b.disabled||open.some(x=>x.element===b))return;
      b.textContent=symbol;b.setAttribute('aria-label',symbol);open.push({element:b,symbol});
      if(open.length===2){
        const [a,c]=open;
        if(a.symbol===c.symbol){
          a.element.disabled=true;c.element.disabled=true;a.element.classList.add('matched');c.element.classList.add('matched');matched++;
          open=[];byId('memoryStatus').textContent=matched===4?'All four pairs found. Nice work.':matched+' of 4 pairs found.';
        }else{
          waiting=true;
          setTimeout(()=>{if(current!==gameId)return;for(const t of open){t.element.textContent='?';t.element.setAttribute('aria-label','Hidden card');}open=[];waiting=false;},650);
        }
      }
    };grid.appendChild(b);
  });
}
byId('resetMemory').onclick=resetMemory;resetMemory();
</script></body></html>
"""


def _themed(html, text, accent, soft, card):
    """Use the original theme palette and optional reduced-motion setting."""
    values = {"THEME_TEXT": text, "THEME_ACCENT": accent, "THEME_SOFT": soft, "THEME_CARD": card,
              "REDUCE_CLASS": "reduce" if st.session_state.get("sahaara_reduce_motion", False) else ""}
    for key, value in values.items():
        html = html.replace(key, value)
    return html


def youtube_video_id(url):
    """Accept only standard YouTube video URLs, not arbitrary HTML/scripts."""
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https":
            return None
        if host in ("youtu.be", "www.youtu.be"):
            vid = parsed.path.strip("/").split("/")[0]
        elif host in ("youtube.com", "www.youtube.com", "m.youtube.com"):
            if parsed.path == "/watch":
                vid = parse_qs(parsed.query).get("v", [""])[0]
            elif parsed.path.startswith(("/embed/", "/shorts/")):
                vid = parsed.path.strip("/").split("/")[1]
            else:
                return None
        else:
            return None
        return vid if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None
    except (ValueError, IndexError):
        return None


def render_comfort_items(text, accent, soft, card):
    """Append new activities below the original SAHAARA reminder card."""
    st.markdown("### Calm waves")
    st.components.v1.html(_themed(WAVE_PANEL, text, accent, soft, card), height=206, scrolling=False)

    st.markdown("### Mini games")
    st.caption("Two gentle activities with no timer.")
    st.components.v1.html(_themed(GAMES_HTML, text, accent, soft, card), height=380, scrolling=True)

    # The source notebook contains no original video IDs. Let the student
    # enter the intended video links rather than inventing or fetching them.
    st.markdown("### Comfort videos")
    st.caption("Add your own YouTube links. Playback starts only when you choose it.")
    st.session_state.setdefault("sahaara_comfort_videos", [])
    with st.form("sahaara_video_add", clear_on_submit=True):
        link = st.text_input("YouTube video URL")
        title = st.text_input("Video title (optional)")
        added = st.form_submit_button("Add video")
    if added:
        vid = youtube_video_id(link)
        if not vid:
            st.warning("Enter a valid HTTPS YouTube video link.")
        elif any(item["id"] == vid for item in st.session_state["sahaara_comfort_videos"]):
            st.info("This video is already in your list.")
        else:
            st.session_state["sahaara_comfort_videos"].append({"id":vid, "title":title.strip() or "Video"})
    for video in st.session_state["sahaara_comfort_videos"]:
        with st.container(border=True):
            st.write(video["title"])
            st.video("https://www.youtube.com/watch?v=" + video["id"])
            if st.button("Remove video", key="sahaara_remove_" + video["id"]):
                st.session_state["sahaara_comfort_videos"] = [v for v in st.session_state["sahaara_comfort_videos"] if v["id"] != video["id"]]
                st.rerun()
