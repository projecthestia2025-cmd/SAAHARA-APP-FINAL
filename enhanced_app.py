"""An enhanced launcher. The original app and the three notebooks stay unchanged."""

from app import build_interface_source
from notebook_adapter import INTERFACE


def build_enhanced_source():
    source = build_interface_source()
    # Insert the new controls inside the existing sidebar, below navigation.
    # Their position stays constant, so the audio widget can remain mounted
    # during ordinary page reruns. A refresh can still reset the browser player.
    sidebar_anchor = '    st.caption("SAHAARA · Your space to feel supported")'
    if source.count(sidebar_anchor) != 1:
        raise RuntimeError("Sidebar target not found")
    source = source.replace(sidebar_anchor, sidebar_anchor + "\n    render_music_controls()", 1)
    # Add animation CSS before the existing page content.
    anchor = '# -------------------- NAVIGATION HELPER --------------------'
    if source.count(anchor) != 1:
        raise RuntimeError("Navigation target not found")
    source = source.replace(anchor, 'render_motion_styles()\n\n' + anchor, 1)
    # Extend only the embedded Ground Reset stylesheet; keep its existing
    # JavaScript timer, grounding activities and thought disposal behaviour.
    ground_anchor = 'components.html(ground_html, height=1100, scrolling=True)'
    if source.count(ground_anchor) != 1:
        raise RuntimeError("Ground Reset target not found")
    return source.replace(ground_anchor, 'components.html(enhance_ground(ground_html), height=1100, scrolling=True)', 1)


if __name__ == "__main__":
    from enhanced_integration import render_assessment, render_chatbot
    from enhancements import render_music_controls, render_motion_styles, enhance_ground

    exec(compile(build_enhanced_source(), str(INTERFACE), "exec"), globals())
