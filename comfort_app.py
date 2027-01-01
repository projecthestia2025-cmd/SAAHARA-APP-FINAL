"""Add waves and Comfort Corner features to the previous animated launcher."""

from enhanced_app import build_enhanced_source
from notebook_adapter import INTERFACE


def build_comfort_source():
    source = build_enhanced_source()
    # Add wave CSS after the previously added motion styles.
    anchor = "render_motion_styles()"
    assert source.count(anchor) == 1
    source = source.replace(anchor, anchor + "\nrender_wave_styles()", 1)
    # Append, not replace, the original Gentle Reminder contents.
    anchor = "# -------------------- FLOATING CHATBOT CIRCLE (RIGHT, PLACEHOLDER) --------------------"
    assert source.count(anchor) == 1
    source = source.replace(anchor, "    render_comfort_items(text, accent, soft, card)\n\n" + anchor, 1)
    return source


if __name__ == "__main__":
    from enhanced_integration import render_assessment, render_chatbot
    from enhancements import render_music_controls, render_motion_styles, enhance_ground
    from comfort_additions import render_wave_styles, render_comfort_items
    exec(compile(build_comfort_source(), str(INTERFACE), "exec"), globals())
