import html
import streamlit as st


def render_card(card, index, total, show_answer):
    """Draw one flashcard as a large, centred card."""
    # Escape the text so special characters can't break the HTML
    question = html.escape(card["question"])
    answer = html.escape(card["answer"])

    if show_answer:
        label, text, background = "ANSWER", answer, "#E8E6FF"
    else:
        label, text, background = "QUESTION", question, "#F3F2FF"

    st.markdown(
        f"""
        <div style="background:{background}; border-radius:16px; padding:48px 32px;
                    min-height:220px; text-align:center; display:flex;
                    flex-direction:column; justify-content:center;">
            <div style="font-size:0.8rem; letter-spacing:0.1em; opacity:0.6;">
                {label} · {index + 1} of {total}
            </div>
            <div style="font-size:1.6rem; font-weight:600; margin-top:12px;">
                {text}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )