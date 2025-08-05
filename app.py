import streamlit as st
from affirmations import generate_affirmation
from mood_tracker import analyze_mood
from utils import (
    init_db, store_reflection, get_previous_questions,
    get_reflection_prompt, log_mood
)

st.set_page_config(page_title="MindMate AI", page_icon="💡")
st.title("💡 MindMate – Your AI Lifestyle Motivator")
st.markdown("Boost your day with mood tracking, affirmations, and self-reflection.")

# Initialize database
init_db()

# Ask for username
user = st.text_input("👤 Enter your name to begin")

if user:
    st.success(f"Welcome, {user}!")
    prev_qas = get_previous_questions(user)
    asked_qs = {q for q, _ in prev_qas}

    # 🌈 Mood Check-in
    st.subheader("🌈 Daily Mood Check-in")
    mood_input = st.text_area("How are you feeling today?", key="mood_input")

    if mood_input:
        mood_label, mood_score = analyze_mood(mood_input)
        st.markdown(f"**Detected Mood:** `{mood_label}` with `{round(mood_score * 100)}%` confidence")

        # 💬 Affirmation based on sentiment
        st.subheader("💬 Personalized Affirmation")
        if mood_label == "NEGATIVE":
            aff = generate_affirmation("Give me a comforting affirmation for sadness:")
        else:
            aff = generate_affirmation("Give me a powerful positive affirmation:")
        st.success(aff)

        # Store mood in DB
        log_mood(user, mood_label, mood_score, mood_input)

    # 🪞 Self-Reflection
    st.subheader("🪞 Self-Reflection")
    question, _ = get_reflection_prompt(user, asked_questions=asked_qs)
    st.markdown(f"**Prompt:** _{question}_")
    user_answer = st.text_area("Your Reflection", key="reflection_input")

    if st.button("💾 Save Reflection"):
        if user_answer:
            store_reflection(user, question, user_answer)
            st.success("✅ Reflection saved! See you tomorrow 🧘")
        else:
            st.error("Write something before saving!")

    # 📜 Show previous reflections
    with st.expander("📜 View your past reflections"):
        if prev_qas:
            for q, a in reversed(prev_qas):
                st.markdown(f"**Q:** {q}\n\n➡️ *{a}*\n")
        else:
            st.markdown("No reflections yet. Start writing today!")

else:
    st.warning("Please enter your name to start using MindMate.")
