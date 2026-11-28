
import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
import re
import uuid

from ai_engine import get_ai_response
from database import (
    initialize_database,
    create_chat,
    get_chats,
    save_message,
    get_messages,
    update_chat_title
)
from file_handler import extract_pdf_text


# Configuration
st.set_page_config(
    page_title="Claude AI Clone",
    page_icon="🤖",
    layout="wide"
)


# Custom colour theme
st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #101426,
        #1b1b35,
        #202747
    );
    color: white;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #17172e,
        #25254a
    );
    border-right: 1px solid #494978;
}

/* Main heading */
h1 {
    color: #b9a5ff !important;
    font-weight: 800 !important;
}

/* Subheadings */
h2, h3 {
    color: #8fdcff !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(
        90deg,
        #7655e8,
        #3478e8
    );
    color: white !important;
    border: none;
    border-radius: 12px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(
        90deg,
        #9678ff,
        #48a4ff
    );
    color: white !important;
    border: none;
    transform: scale(1.02);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(90, 90, 150, 0.18);
    border: 1px solid rgba(150, 150, 255, 0.2);
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

/* Chat input */
[data-testid="stChatInput"] {
    background: #252747 !important;
    border: 1px solid #8171df !important;
    border-radius: 15px !important;
}

[data-testid="stChatInput"] > div {
    background: #252747 !important;
    border: none !important;
    border-radius: 15px !important;
}

[data-testid="stChatInput"] textarea {
    background: #252747 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #c5c8e8 !important;
    -webkit-text-fill-color: #c5c8e8 !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(110, 100, 200, 0.12);
    border: 1px dashed #9585ed;
    border-radius: 15px;
    padding: 12px;
}

[data-testid="stFileUploaderDropzone"] {
    background: #252747 !important;
    border: 1px dashed #9585ed !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: #7655e8 !important;
    color: white !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color: white !important;
}

/* Information box */
[data-testid="stAlert"] {
    background: #252747 !important;
    border: 1px solid #8171df !important;
    border-radius: 12px !important;
    color: #ffffff !important;
}

[data-testid="stAlert"] > div {
    background: #252747 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #ffffff !important;
}

/* General text */
p, label {
    color: #e0e4ff;
}

/* AI answers */
.stMarkdown,
.stMarkdown p,
.stMarkdown li,
.stMarkdown span,
.stMarkdown div,
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stAlert"] p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

/* Bullet points */
.stMarkdown ul,
.stMarkdown ol {
    color: #ffffff !important;
}

/* Headings */
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3 {
    color: #8fdcff !important;
    -webkit-text-fill-color: #8fdcff !important;
}

/* Inline code */
.stMarkdown code {
    background-color: #e8e8f0 !important;
    color: #252747 !important;
    -webkit-text-fill-color: #252747 !important;
    border-radius: 5px;
    padding: 2px 5px;
}

/* Code blocks */
.stMarkdown pre {
    background-color: #17172e !important;
    border: 1px solid #494978 !important;
    border-radius: 10px;
}

.stMarkdown pre code {
    background-color: transparent !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

/* Divider */
hr {
    border-color: #494978 !important;
}

</style>
""", unsafe_allow_html=True)


# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()


# Gemini client
client = genai.Client(
    api_key=api_key,
    http_options=genai.types.HttpOptions(
        timeout=60000
    )
)


# Initialize database
initialize_database()


# Function to display saved messages and generated images
def display_message(content):

    match = re.search(
        r"\[\[GENERATED_IMAGE:(.*?)\]\]",
        content
    )

    if match:

        text_content = content[:match.start()].strip()
        image_path = match.group(1)

        if text_content:
            st.markdown(text_content)

        if os.path.exists(image_path):
            st.image(
                image_path,
                caption="Generated Image",
                use_container_width=True
            )
        else:
            st.caption("Generated image file is unavailable.")

    else:
        st.markdown(content)


# Session management
if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if st.session_state.active_chat_id is None:
    st.session_state.active_chat_id = create_chat()


# Sidebar
with st.sidebar:

    st.title("🤖 Claude AI")

    st.caption("Your Personal AI Assistant")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.active_chat_id = create_chat()
        st.rerun()

    st.divider()

    st.subheader("💬 Chat History")

    chats = get_chats()

    for chat_id, title in chats:

        if st.button(
            f"💬 {title}",
            key=f"chat_{chat_id}",
            use_container_width=True
        ):
            st.session_state.active_chat_id = chat_id
            st.rerun()

    st.divider()

    st.markdown("### ✨ Features")
    st.caption("🤖 AI Chat")
    st.caption("📷 Image Understanding")
    st.caption("🎨 AI Image Generation")
    st.caption("📄 PDF Question Answering")
    st.caption("💾 Saved Chat History")

    st.divider()

    st.caption("Powered by Google Gemini")


# Main interface
st.title("Claude AI Clone 🤖")

st.markdown(
    "Your intelligent assistant for learning, coding and everyday questions."
)

st.write("")


active_chat_id = st.session_state.active_chat_id


# File upload section
st.subheader("📎 Upload Your Files")

col1, col2 = st.columns(2)

with col1:

    uploaded_image = st.file_uploader(
        "📷 Upload Image",
        type=["jpg", "jpeg", "png"],
        key=f"image_{active_chat_id}"
    )

with col2:

    uploaded_pdf = st.file_uploader(
        "📄 Upload PDF",
        type=["pdf"],
        key=f"pdf_{active_chat_id}"
    )


# Display uploaded image
if uploaded_image:

    st.image(
        uploaded_image,
        caption="Uploaded Image",
        width=250
    )


# Extract PDF text
pdf_text = ""

if uploaded_pdf:

    try:

        pdf_text = extract_pdf_text(uploaded_pdf)

        if pdf_text.strip():
            st.success("✅ PDF uploaded successfully!")
        else:
            st.warning("No readable text found in this PDF.")

    except Exception as e:

        st.error(f"PDF error: {e}")


st.divider()


# Display chat messages
messages = get_messages(active_chat_id)

if not messages:

    st.info("👋 Start a new conversation! Ask me anything.")

for message in messages:

    with st.chat_message(message["role"]):
        display_message(message["content"])


# Chat input
question = st.chat_input("Message Claude AI...")


if question:

    # Save user question
    save_message(
        active_chat_id,
        "user",
        question
    )

    # Set chat title
    if len(messages) == 0:

        update_chat_title(
            active_chat_id,
            question
        )

    with st.chat_message("user"):
        st.markdown(question)

    try:

        with st.chat_message("assistant"):

            with st.spinner("🤖 AI is thinking..."):

                updated_messages = get_messages(active_chat_id)

                answer, generated_image, image_mime_type = get_ai_response(
                    client,
                    updated_messages,
                    image=uploaded_image,
                    pdf_text=pdf_text
                )

                st.markdown(answer)

                saved_answer = answer

                # Display and save generated image
                if generated_image:

                    os.makedirs(
                        "generated_images",
                        exist_ok=True
                    )

                    if image_mime_type == "image/png":
                        extension = "png"
                    else:
                        extension = "jpg"

                    image_path = os.path.join(
                        "generated_images",
                        f"{uuid.uuid4().hex}.{extension}"
                    )

                    with open(image_path, "wb") as image_file:
                        image_file.write(generated_image)

                    st.image(
                        generated_image,
                        caption="Generated Image",
                        use_container_width=True
                    )

                    # Save image location in chat history
                    saved_answer += (
                        f"\n\n[[GENERATED_IMAGE:{image_path}]]"
                    )

        # Save AI response
        save_message(
            active_chat_id,
            "assistant",
            saved_answer
        )

        st.rerun()

    except Exception as e:

        st.error(f"Something went wrong: {e}")
