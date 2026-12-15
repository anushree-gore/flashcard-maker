import streamlit as st
import llm
import storage

# Must be the first Streamlit command
st.set_page_config(page_title="Flashcard Maker", page_icon="📚", layout="centered")

# Memory that survives re-runs (only set the first time the app runs)
if "cards" not in st.session_state:
    st.session_state.cards = []
if "deck_topic" not in st.session_state:
    st.session_state.deck_topic = ""
if "card_index" not in st.session_state:
    st.session_state.card_index = 0
if "show_answer" not in st.session_state:
    st.session_state.show_answer = False
if "unsaved" not in st.session_state:
    st.session_state.unsaved = False


# ---------- Button actions for study mode ----------
def next_card():
    if st.session_state.card_index < len(st.session_state.cards) - 1:
        st.session_state.card_index += 1
        st.session_state.show_answer = False


def previous_card():
    if st.session_state.card_index > 0:
        st.session_state.card_index -= 1
        st.session_state.show_answer = False


def flip_card():
    st.session_state.show_answer = not st.session_state.show_answer


st.title("📚 Flashcard Maker")

# Show a "saved" message left over from before the re-run
if "save_message" in st.session_state:
    st.success(st.session_state.save_message)
    del st.session_state.save_message

# ---------- Sidebar: load a saved deck ----------
st.sidebar.header("Saved decks")
saved_files = storage.list_decks()

if saved_files:
    chosen = st.sidebar.selectbox(
        "Pick a deck",
        saved_files,
        format_func=lambda f: f.replace(".json", ""),
    )
    if st.sidebar.button("Load deck"):
        st.session_state.cards = storage.load_deck(chosen)
        st.session_state.deck_topic = chosen.replace(".json", "")
        st.session_state.card_index = 0
        st.session_state.show_answer = False
        st.session_state.unsaved = False
        st.session_state.topic_input = ""
else:
    st.sidebar.write("No saved decks yet.")

# ---------- Main page: make new flashcards ----------
with st.form("topic_form"):
    topic = st.text_input(
        "What topic do you want to study?",
        key="topic_input",
        placeholder="e.g. Photosynthesis, Python lists, World War II",
    )
    col_a, col_b = st.columns(2)
    num_cards = col_a.slider("Number of cards", 3, 15, 5)
    difficulty = col_b.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"])
    submitted = st.form_submit_button("Make flashcards")

if submitted:
    if topic.strip() == "":
        st.warning("Please type a topic first.")
    else:
        with st.spinner("Thinking..."):
            try:
                cards = llm.generate_flashcards(topic, num_cards, difficulty)
            except llm.FlashcardError as e:
                st.error(str(e))
                st.stop()

        st.session_state.cards = cards
        st.session_state.deck_topic = f"{topic} - {difficulty}"
        st.session_state.card_index = 0
        st.session_state.show_answer = False
        st.session_state.unsaved = True

# ---------- Show the cards in two tabs ----------
tab_study, tab_all = st.tabs(["Study", "All cards"])

with tab_study:
    if not st.session_state.cards:
        st.info("Make or load a deck to start studying.")
    else:
        total = len(st.session_state.cards)
        index = st.session_state.card_index
        card = st.session_state.cards[index]

        st.progress((index + 1) / total)

        with st.container(border=True):
            st.caption(f"Card {index + 1} of {total}")
            st.subheader(card["question"])

            if st.session_state.show_answer:
                st.info(card["answer"])
            else:
                st.write("*Click Flip to reveal the answer.*")

        col1, col2, col3 = st.columns(3)
        col1.button("⬅️ Previous", on_click=previous_card, disabled=(index == 0))
        col2.button("🔄 Flip card", on_click=flip_card, type="primary")
        col3.button("Next ➡️", on_click=next_card, disabled=(index == total - 1))

with tab_all:
    for number, card in enumerate(st.session_state.cards, start=1):
        with st.expander(f"Card {number}: {card['question']}"):
            st.write(card["answer"])

# Only show the save button for new, unsaved decks
if st.session_state.cards and st.session_state.unsaved:
    if st.button("Save this deck"):
        path = storage.save_deck(st.session_state.deck_topic, st.session_state.cards)
        st.session_state.unsaved = False
        st.session_state.save_message = f"Saved to {path}"
        st.rerun()