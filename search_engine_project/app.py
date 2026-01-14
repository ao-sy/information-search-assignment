import streamlit as st
import pandas as pd
import re
from data_loader import DataLoader
from search_engine import SearchEngine

# Page Config
st.set_page_config(page_title="Personalized Search Engine", layout="wide")
st.markdown("<style>mark{background:#fff3a1;padding:0 2px;border-radius:2px}</style>", unsafe_allow_html=True)

# Initialize Data and Engine (Cached to avoid reloading on every interaction)
@st.cache_resource
def load_resources():
    loader = DataLoader()
    docs_df, logs_df = loader.generate_data()
    engine = SearchEngine(docs_df, logs_df)
    return loader, docs_df, logs_df, engine

loader, docs_df, logs_df, engine = load_resources()

# Sidebar: User Selection
st.sidebar.header("User Simulation")
user_options = ["User A", "User B", "User C"]
selected_user = st.sidebar.selectbox("Select Current User", user_options)

# User Profiles Description
user_profiles = {
    "User A": "Interested in **Technology** only.",
    "User B": "Interested in **Sports** only.",
    "User C": "Interested in **Mixed** topics."
}
st.sidebar.markdown(f"**Profile:** {user_profiles[selected_user]}")
top_k = len(docs_df)

# Show recent history for selected user
st.sidebar.subheader("History (Last 5 Clicks)")
# Fetch the latest logs directly from the engine, as it might have been updated
current_logs = engine.user_logs
user_history = current_logs[current_logs['user_id'] == selected_user].tail(5).iloc[::-1]

if not user_history.empty:
    for _, row in user_history.iterrows():
        doc_matches = docs_df[docs_df['doc_id'] == row['doc_id']]
        if not doc_matches.empty:
            doc_title = doc_matches['title'].values[0]
            st.sidebar.text(f"- {doc_title}")
else:
    st.sidebar.text("No history available.")

# Main Interface
st.title("🔍 Personalized Search Engine")
st.markdown("Search for documents and see how results are re-ranked based on your profile.")

# Search Box
query = st.text_input("Enter search query...", "new trends")

if query:
    tokens = [t for t in re.findall(r"\w+", query) if t]
    def highlight_text(text):
        s = text
        for t in tokens:
            s = re.sub(r"(?i)(" + re.escape(t) + ")", r"<mark>\1</mark>", s)
        return s

    initial_results = engine.search(query, top_k=top_k)
    tabs = st.tabs(["Personalized Ranking", "Raw Retrieval"])

    with tabs[0]:
        reranked_results = engine.personalized_rerank(selected_user, initial_results)
        st.subheader(f"Results: {query}")
        for i, res in enumerate(reranked_results):
            col1, col2 = st.columns([3, 1])
            with col1:
                prefix = ""
                if res['interest_score'] > 0.05:
                    prefix = "⭐ Recommended "
                st.markdown(f"### {i+1}. {prefix}" + highlight_text(res['title']), unsafe_allow_html=True)
                with st.expander("View Content"):
                    st.markdown(highlight_text(res['content']), unsafe_allow_html=True)
                st.caption(f"Category: {res['category']}")
                if st.button("Read Document", key=f"btn_{res['doc_id']}"):
                    engine.add_log(selected_user, res['doc_id'])
                    st.rerun()
            with col2:
                st.markdown("**Scores**")
                st.markdown(f"Relevance: `{res['relevance_score']:.4f}`")
                st.markdown(f"Interest: `{res['interest_score']:.4f}`")
                st.markdown(f"**Final: `{res['final_score']:.4f}`**")
                if 'debug_relevance_weight' in res:
                    st.caption(f"Weights: Rel {res['debug_relevance_weight']:.2f} | Int {res['debug_interest_weight']:.2f}")
            st.divider()

    with tabs[1]:
        st.subheader("Raw Retrieval")
        for i, res in enumerate(initial_results):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"### {i+1}. " + highlight_text(res['title']), unsafe_allow_html=True)
                with st.expander("View Content"):
                    st.markdown(highlight_text(res['content']), unsafe_allow_html=True)
                st.caption(f"Category: {res['category']}")
                if st.button("Read Document", key=f"raw_{res['doc_id']}"):
                    engine.add_log(selected_user, res['doc_id'])
                    st.rerun()
            with col2:
                st.markdown("**Scores**")
                st.markdown(f"Relevance: `{res['relevance_score']:.4f}`")
                st.markdown(f"**Final: `{res['final_score']:.4f}`**")
            st.divider()

else:
    st.warning("Please enter a query")

