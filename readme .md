# Claude AI Clone

## About the Project

Claude AI Clone is an AI-powered chatbot application inspired by Anthropic's Claude AI. It allows users to interact with an AI assistant, ask questions, upload files, and receive AI-generated responses.

The application uses Google's Gemini API to generate intelligent responses.

## Features

- AI-powered chatbot
- Real-time AI responses
- Chat history management
- Create and manage multiple conversations
- PDF file upload and text extraction
- Image file upload (JPG and PNG)
- SQLite database for storing chat history
- Simple and user-friendly interface
- Dark-themed user interface

## Technologies Used

**Frontend**
- Streamlit
- HTML
- CSS

**Backend**
- Python
- Google Gemini API

**Database**
- SQLite

**Libraries**
- Google GenAI
- Streamlit
- PyPDF
- Python-dotenv

## Project Structure

```text
claude_ai_clone/
│
├── app.py
├── ai_engine.py
├── database.py
├── file_handler.py
├── auth.py
├── requirements.txt
├── .env
└── chat_history.db
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd claude_ai_clone
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Create a `.env` file and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from Google AI Studio:

https://aistudio.google.com/

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Database

The project uses SQLite to store chat conversations and messages.

The `database.py` file handles:
- Database initialization
- Creating new chats
- Saving messages
- Retrieving chat history
- Updating chat titles

## Main Python Files

| File | Purpose |
|---|---|
| `app.py` | Main Streamlit application |
| `ai_engine.py` | Handles Gemini API communication |
| `database.py` | Manages SQLite database |
| `file_handler.py` | Extracts text from PDF files |
| `auth.py` | Authentication-related code (currently unused) |

## AI Integration

The application integrates Google's Gemini API to process user prompts and generate responses.

The API key is stored securely in the `.env` file rather than directly in the Python source code.

## Future Enhancements

- Improve image understanding
- Add voice interaction
- Improve conversation management
- Add more file format support
- Deploy the application online

## Author

Developed as an AI-powered chatbot project.

:::