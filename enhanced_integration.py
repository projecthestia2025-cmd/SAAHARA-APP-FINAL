"""Streamlit adapters for the original SAHAARA chatbot and assessment."""

from threading import Lock

import streamlit as st

from notebook_adapter import (
    assess, chat_session, load_chatbot, load_reflection_model,
    process_reflection, stress_namespace,
)


@st.cache_resource(show_spinner=False)
def _shared_model():
    # The original Qwen model is loaded lazily, only on the first chat.
    # A lock prevents multiple browser sessions generating simultaneously
    # on the same model/GPU.
    return load_chatbot(), Lock()


def _reset_assessment():
    # Widget callbacks execute before Streamlit rebuilds the page.
    # Reset only this session's assessment, not the user's source data.
    for key in list(st.session_state.keys()):
        if key.startswith("sahaara_assessment_answer_"):
            del st.session_state[key]
    st.session_state.pop("sahaara_assessment_result", None)
    st.session_state.pop("sahaara_reflection_result", None)
    st.session_state["sahaara_assessment_generation"] = (
        st.session_state.get("sahaara_assessment_generation", 0) + 1
    )


def render_assessment():
    """Render the final 33-question notebook assessment in the existing theme."""
    ns = stress_namespace()
    generation = st.session_state.get("sahaara_assessment_generation", 0)
    answers = {}
    st.caption("Reflect on your recent experiences. Answer all 33 questions to generate your results.")

    # Live widgets rerun the page on selection, making progress accurate
    # before submission. The actual 33 answers and scoring are unchanged.
    progress_slot = st.empty()

    def invalidate_results():
        # Avoid displaying an old assessment result after an answer changes.
        st.session_state.pop("sahaara_assessment_result", None)
        st.session_state.pop("sahaara_reflection_result", None)

    with st.expander("Section A: ADOSS research questions (20)", expanded=True):
        for i, question in enumerate(ns["adoss_questions"], start=1):
            field = f"adoss_q{i:02d}"
            answers[field] = st.selectbox(
                f"Q{i}. {question}",
                list(ns["adoss_encoding"]),
                index=None,
                placeholder="Select an answer",
                key=f"sahaara_assessment_answer_{generation}_{field}",
                on_change=invalidate_results,
            )

    with st.expander("Section B: Lifestyle and current experiences (13)", expanded=True):
        for i, (field, question) in enumerate(ns["supplementary_questions"].items(), start=21):
            answers[field] = st.selectbox(
                f"Q{i}. {question}",
                list(ns["option_encodings"][field]),
                index=None,
                placeholder="Select an answer",
                key=f"sahaara_assessment_answer_{generation}_{field}",
                on_change=invalidate_results,
            )

    completed = sum(answer is not None for answer in answers.values())
    progress_slot.progress(completed / 33, text=f"Assessment progress: {completed}/33 answered")
    submitted = st.button("Generate results", key="sahaara_generate_animated", use_container_width=True)

    st.button("Reset all answers", key="sahaara_reset_assessment", on_click=_reset_assessment)
    if submitted:
        st.session_state.pop("sahaara_reflection_result", None)
        missing = sum(answer is None for answer in answers.values())
        if missing:
            st.session_state.pop("sahaara_assessment_result", None)
            st.warning(f"Please answer the remaining {missing} question(s).")
        else:
            # The original notebook code receives the original response text.
            st.session_state["sahaara_assessment_result"] = assess(answers)

    # Keep results in the current browser session across Streamlit reruns.
    result = st.session_state.get("sahaara_assessment_result")
    if result:
        with st.container(border=True):
            st.markdown('<div class="sahaara-result-intro"><h3>Your assessment results</h3></div>', unsafe_allow_html=True)
            st.caption("Assessment completed: 20/20 ADOSS and 13/13 supplementary questions.")
            st.metric("ADOSS score", f"{result['score']} / 60")
            st.write("Higher scores indicate more frequently reported concerns.")
            st.caption("This is not a diagnosis. No severity category is assigned.")

            # The supplementary indicator is the notebook's existing research
            # calculation. Keep its original experimental qualification visible.
            st.metric("Supplementary indicator", f"{result['indicator']:.2f} / 100")
            st.caption("Experimental research indicator. Not clinically validated.")

            st.markdown("#### Areas worth paying attention to")
            for item in result["observations"]:
                st.write(f"• {item}")
            st.markdown("#### Suggested next steps")
            for item in result["suggestions"]:
                st.write(f"• {item}")
            st.info("If concerns continue or affect everyday life, consider speaking with a trusted adult or qualified professional.")
        _render_reflection(result["responses"])


@st.cache_resource(show_spinner=False)
def _reflection_model():
    return load_reflection_model(), Lock()


def _render_reflection(responses):
    """Expose the notebook's optional hybrid feature extraction as a prototype."""
    with st.expander("Optional: Tell us what's on your mind"):
        st.caption("You can skip this. Avoid sharing identifying information. This research prototype extracts text features and does not predict a stress category.")
        with st.form("sahaara_reflection_form", clear_on_submit=True):
            reflection = st.text_area("Your thoughts", max_chars=2000, height=120)
            submitted = st.form_submit_button("Process reflection")

        if submitted:
            st.session_state.pop("sahaara_reflection_result", None)
            if not reflection.strip():
                st.info("No reflection provided. This section is optional.")
            else:
                try:
                    with st.spinner("Processing reflection..."):
                        model, lock = _reflection_model()
                        with lock:
                            result = process_reflection(model, responses, reflection)
                    st.session_state["sahaara_reflection_result"] = result
                except Exception:
                    st.error("The text feature extractor is unavailable. Check your runtime and model download access.")

        result = st.session_state.get("sahaara_reflection_result")
        if result:
            st.success("Reflection processed successfully.")
            st.write(f"Text embedding: {result['embedding_shape']}")
            st.write(f"Hybrid representation: {result['hybrid_shape']}")
            st.write(f"All values finite: {result['finite']}")


def _clear_chat():
    # Deleting the namespace clears the original conversation_history list.
    # It does not unload the shared model, so subsequent chats remain fast.
    st.session_state.pop("sahaara_chat_session", None)


def render_chatbot():
    """Connect the existing floating popover to the unchanged chatbot function."""
    st.caption("Student-support companion. Not a therapist or emergency service. If you are in immediate danger, contact local emergency services or a trusted adult.")
    st.caption("Please avoid sharing identifying details. Messages are kept in this website session.")
    st.button("Clear conversation", key="sahaara_clear_chat", on_click=_clear_chat)

    session = st.session_state.get("sahaara_chat_session")
    history = session["conversation_history"] if session else []
    # Display the chatbot's actual original history, rather than maintaining
    # a duplicate conversation list that could become inconsistent.
    with st.container(height=300):
        if not history:
            st.write("What would you like to talk about today?")
        for message in history:
            with st.chat_message(message["role"]):
                st.write(message["content"])

    with st.form("sahaara_chat_form", clear_on_submit=True):
        message = st.text_area("Your message", placeholder="Type your message to SAHAARA...", height=90, max_chars=4000)
        send = st.form_submit_button("Send", use_container_width=True)

    if send and message.strip():
        # Keep a snapshot so an interrupted model request does not leave
        # only the user message inside the original conversation history.
        snapshot = list(history)
        thinking = st.empty()
        thinking.markdown(
            '<div class="sahaara-thinking" role="status"><i></i><i></i><i></i><span>SAHAARA is thinking...</span></div>',
            unsafe_allow_html=True,
        )
        try:
            with st.spinner("First use may require loading the model."):
                if session is None:
                    model, _ = _shared_model()
                    session = chat_session(model)
                    st.session_state["sahaara_chat_session"] = session
                _, lock = _shared_model()
                with lock:
                    # Calls the user's exact function. The prompt, parameters,
                    # response generation and 12-message context are unchanged.
                    session["sahaara_chat"](message.strip())
        except Exception:
            thinking.empty()
            if session:
                session["conversation_history"][:] = snapshot
            st.error("The chatbot could not respond. Check that the Qwen model is available, your GPU/runtime has enough memory, then try again.")
        else:
            thinking.empty()
            st.rerun()
