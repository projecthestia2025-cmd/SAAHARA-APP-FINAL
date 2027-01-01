"""Run the original interface with only its two placeholders connected."""

from notebook_adapter import INTERFACE, cell_source


def build_interface_source():
    """Assemble an integrated interface without editing the source notebook."""
    # The uploaded website notebook remains unchanged. At runtime, the adapter
    # replaces only its two unfinished placeholder regions in a derived string.
    # All other original Python, HTML, CSS and JavaScript remain verbatim.
    source = cell_source(INTERFACE, 1)

    assessment_start = '    with st.container(border=True):\n        st.markdown("### Research Assessment")'
    assessment_end = '    with st.container(border=True):\n        st.markdown("### What this space is for")'
    chat_start = '# -------------------- FLOATING CHATBOT CIRCLE (RIGHT, PLACEHOLDER) --------------------'

    if source.count(assessment_start) != 1 or source.count(assessment_end) != 1 or source.count(chat_start) != 1:
        raise RuntimeError("The original interface placeholders do not match the expected notebook.")

    # Insert the assessment at exactly the location reserved by the original UI.
    start = source.index(assessment_start)
    end = source.index(assessment_end, start)
    source = source[:start] + "    render_assessment()\n\n" + source[end:]

    # Connect both original floating-chat display paths. Retain the popover,
    # fallback button and all existing styling; change only the placeholder body.
    chat_placeholder = '        st.caption("Chatbot integration placeholder — wire your backend/API here.")\n        st.info("Ready to connect when you integrate your chatbot.")'
    fallback_placeholder = '            st.caption("Chatbot integration placeholder — wire your backend/API here.")'
    if source.count(chat_placeholder) != 1:
        raise RuntimeError("Unexpected chatbot placeholder.")
    source = source.replace(chat_placeholder, "        render_chatbot()", 1)
    if source.count(fallback_placeholder) != 1:
        raise RuntimeError("Unexpected fallback chatbot placeholder.")
    return source.replace(fallback_placeholder, "            render_chatbot()", 1)


if __name__ == "__main__":
    # The original interface calls st.set_page_config before drawing UI.
    # Importing the new functions does not render anything or load model weights.
    from integration import render_assessment, render_chatbot

    # Execute the derived interface as a normal Streamlit script. The original
    # notebook is never rewritten and its non-placeholder source stays intact.
    exec(compile(build_interface_source(), str(INTERFACE), "exec"), globals())
