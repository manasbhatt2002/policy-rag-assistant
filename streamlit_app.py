import streamlit as st

from app.answer import answer

st.set_page_config(page_title="Policy RAG Assistant", page_icon="📄")
st.title("📄 Policy RAG Assistant")
st.caption(
    "Ask questions about the RBI KYC Master Direction (2016, updated 2018). "
    "Answers include page citations; if the document doesn't cover it, the assistant says so."
)

q = st.text_input(
    "Your question",
    placeholder="How often should KYC be updated for high risk customers?",
)

if q.strip():
    try:
        with st.spinner("Searching the document..."):
            result = answer(q.strip())
    except Exception as e:
        st.error("The language model is busy right now. Please try again in a few seconds.")
        st.stop()
    st.subheader("Answer")
    st.write(result["answer"])
    if "could not find" not in result["answer"].lower():
        st.subheader("Sources")
        for c in result["sources"]:
            with st.expander(f"Page {c['page']}"):
                st.write(c["text"])


