import streamlit as st
from urllib.parse import urlparse

from crawler.crawler import crawl_website
from rag.chunker import create_chunks
from rag.embedder import create_vector_store
from rag.retriever import retrieve_context
from rag.qa import ask_question

st.set_page_config(
    page_title="WebInsight AI",
    page_icon="🌐",
    layout="wide"
)

# =====================
# Custom Holographic CSS
# =====================

st.markdown("""
<style>

.stApp {
    background:
    radial-gradient(circle at top,
    #0f172a 0%,
    #020617 50%,
    #000000 100%);
}

/* Hide Streamlit Branding */
#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
header {visibility:hidden;}

/* Holographic Title */
.holo-title{
    text-align:center;
    font-size:4rem;
    font-weight:800;
    margin-top:10px;
    margin-bottom:10px;

    background: linear-gradient(
        90deg,
        #00ffff,
        #7c3aed,
        #00ffff
    );

    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;

    text-shadow:
        0 0 10px #00ffff,
        0 0 25px #00ffff,
        0 0 50px #7c3aed;

    animation: glow 2s infinite alternate;
}

@keyframes glow{
    from{
        filter:brightness(1);
    }
    to{
        filter:brightness(1.5);
    }
}

/* Subtitle */
.subtitle{
    text-align:center;
    color:white;
    font-size:18px;
    margin-bottom:25px;
}

/* Glass Container */
.glass{
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(10px);

    border:1px solid rgba(255,255,255,0.1);

    border-radius:20px;

    padding:25px;

    box-shadow:
        0 0 20px rgba(0,255,255,.15),
        0 0 40px rgba(124,58,237,.15);
}

/* Input Fields */
.stTextInput input{

    background: rgba(255,255,255,0.05) !important;

    color:black !important;

    border-radius:15px !important;

    border:1px solid cyan !important;
}

/* Button */
.stButton button{

    width:100%;

    background: linear-gradient(
        135deg,
        #00ffff,
        #7c3aed
    );

    color:black;

    border:none;

    border-radius:15px;

    font-size:16px;

    font-weight:bold;

    transition:0.3s;
}

.stButton button:hover{

    transform:scale(1.03);

    box-shadow:
        0 0 20px cyan,
        0 0 40px cyan;
}

/* Answer Card */
.answer-card{

    background: rgba(0,255,255,0.05);

    border-left:4px solid cyan;

    padding:20px;

    border-radius:15px;

    color:white;

    margin-top:10px;

    box-shadow:
        0 0 20px rgba(0,255,255,.15);
}

/* Sources Card */
.source-card{

    background: rgba(124,58,237,0.08);

    padding:12px;

    border-radius:12px;

    margin-top:8px;

    color:#e2e8f0;

    border:1px solid rgba(124,58,237,.3);
}

/* Floating AI Status */
.ai-popup{

    position:fixed;

    top:20px;

    right:20px;

    z-index:9999;

    background: rgba(0,255,255,0.08);

    border:1px solid cyan;

    backdrop-filter: blur(15px);

    padding:12px 20px;

    border-radius:15px;

    color:white;

    box-shadow:
        0 0 15px cyan;

    animation: floaty 2s infinite alternate;
}

@keyframes floaty{
    from{
        transform:translateY(0);
    }
    to{
        transform:translateY(-6px);
    }
}

</style>
""", unsafe_allow_html=True)

# =====================
# Floating AI Indicator
# =====================

st.markdown("""
<div class="ai-popup">
🤖 AI Knowledge Engine Active
</div>
""", unsafe_allow_html=True)

# =====================
# Header
# =====================

st.markdown("""
<div class="holo-title">
WEBINSIGHT AI
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="subtitle">
Next-Generation Website Intelligence & Knowledge Discovery Platform
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="glass">
Analyze any website, build a searchable knowledge base,
and ask questions powered by Retrieval-Augmented Generation (RAG).
</div>
""", unsafe_allow_html=True)

st.write("")

# =====================
# Session State
# =====================

if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None

if "website_loaded" not in st.session_state:
    st.session_state.website_loaded = False

# =====================
# URL Input
# =====================

url = st.text_input(
    "🌐 Website URL",
    placeholder="https://example.com"
)

# =====================
# Analyze Website
# =====================

if st.button("🚀 Analyze Website"):

    if not url.strip():
        st.warning("Please enter a website URL.")
        st.stop()

    normalized_url = url.strip()

    if not urlparse(normalized_url).scheme:
        normalized_url = f"https://{normalized_url}"

    try:

        with st.spinner("🔍 Exploring website..."):

            pages = crawl_website(
                normalized_url,
                max_pages=5
            )

        st.success(f"Pages Indexed: {len(pages)}")

        if len(pages) == 0:
            st.error("No content could be extracted.")
            st.stop()

        with st.spinner("📚 Organizing knowledge..."):

            chunks = create_chunks(
                pages
            )

        st.success(f"Knowledge Chunks: {len(chunks)}")

        if len(chunks) == 0:
            st.error("No usable content found.")
            st.stop()

        with st.spinner("🧠 Building AI Knowledge Base..."):

            vectorstore = create_vector_store(
                chunks
            )

        st.session_state.vectorstore = vectorstore
        st.session_state.website_loaded = True

        st.success("✅ Knowledge Base Ready")

    except Exception as e:

        st.error(
            f"Analysis failed: {str(e)}"
        )

st.divider()

# =====================
# Ask Questions
# =====================

question = st.text_input(
    "💬 Ask a Question",
    placeholder="What does this website do?"
)

if question:

    if not st.session_state.website_loaded:

        st.warning(
            "Please analyze a website first."
        )

    else:

        try:

            with st.spinner("⚡ Thinking..."):

                context, sources = retrieve_context(
                    question,
                    st.session_state.vectorstore
                )

                answer = ask_question(
                    question,
                    context
                )

            st.subheader("🤖 AI Response")

            st.markdown(
                f"""
                <div class="answer-card">
                {answer}
                </div>
                """,
                unsafe_allow_html=True
            )

            if sources:

                st.subheader("📌 Sources")

                for source in sources:

                    st.markdown(
                        f"""
                        <div class="source-card">
                        {source}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        except Exception as e:

            st.error(
                f"Question processing failed: {str(e)}"
            )