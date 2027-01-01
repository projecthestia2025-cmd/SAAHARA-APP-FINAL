from pathlib import Path
import streamlit as st

st.set_page_config(page_title="SAHAARA", layout="wide")

try:
    from notebook_adapter import INTERFACE, cell_source
    from integration import render_assessment, render_chatbot

    if not Path(INTERFACE).exists():
        raise FileNotFoundError(f"Missing notebook: {INTERFACE}")

    source = cell_source(INTERFACE, 1)
    assessment_start = '    with st.container(border=True):\n        st.markdown("### Research Assessment")'
    assessment_end = '    with st.container(border=True):\n        st.markdown("### What this space is for")'
    chat_start = '# -------------------- FLOATING CHATBOT CIRCLE (RIGHT, PLACEHOLDER) --------------------'
    chat_placeholder = '        st.caption("Chatbot integration placeholder — wire your backend/API here.")\n        st.info("Ready to connect when you integrate your chatbot.")'
    fallback_placeholder = '            st.caption("Chatbot integration placeholder — wire your backend/API here.")'

    if (
        source.count(assessment_start) == 1
        and source.count(assessment_end) == 1
        and source.count(chat_start) == 1
        and source.count(chat_placeholder) == 1
        and source.count(fallback_placeholder) == 1
    ):
        start = source.index(assessment_start)
        end = source.index(assessment_end, start)
        source = source[:start] + "    render_assessment()\n\n" + source[end:]
        source = source.replace(chat_placeholder, "        render_chatbot()", 1)
        source = source.replace(fallback_placeholder, "            render_chatbot()", 1)
        exec(compile(source, str(INTERFACE), "exec"), globals())
    else:
        raise RuntimeError("Notebook placeholders did not match.")
except Exception as exc:
    st.warning(f"Notebook mode unavailable ({exc}). Showing module fallback UI.")
    try:
        from integration import render_assessment, render_chatbot

        tab1, tab2 = st.tabs(["Research Assessment", "SAHAARA Chat"])
        with tab1:
            render_assessment()
        with tab2:
            render_chatbot()
    except Exception as inner_exc:
        st.error(f"Could not load fallback modules: {inner_exc}")
