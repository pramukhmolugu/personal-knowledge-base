# 🧠 Personal Knowledge Base - RAG Application

A modern web application that lets you upload documents (PDFs, DOCX, TXT) and ask questions about them using AI-powered Retrieval-Augmented Generation (RAG).

![Personal Knowledge Base](https://img.shields.io/badge/RAG-Powered-blueviolet) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green)

## ✨ Features

- 📄 **Multi-Format Support**: Upload PDF, DOCX, and TXT files
- 🤖 **AI-Powered Q&A**: Ask questions and get answers based on your documents
- 🎨 **Modern UI**: Beautiful glassmorphism design with smooth animations
- 📚 **Document Management**: View, track, and delete uploaded documents
- 🔍 **Source Citations**: See which documents were used to answer your questions
- 💾 **Local Storage**: All embeddings stored locally using ChromaDB
- 🚀 **Fast & Free**: Uses free sentence-transformers for embeddings

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │
│  (HTML/CSS/JS)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI Server │
│   (app.py)      │
└────────┬────────┘
         │
    ┌────┴────┬────────────┬─────────────┐
    ▼         ▼            ▼             ▼
┌────────┐ ┌──────┐ ┌──────────┐ ┌────────────┐
│Document│ │Vector│ │Embeddings│ │RAG Engine  │
│Processor│ │Store │ │Generator │ │(OpenRouter)│
└────────┘ └──────┘ └──────────┘ └────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenRouter API key ([Get one free here](https://openrouter.ai/keys))

### Installation

1. **Clone the repository**
   ```bash
   cd c:\Users\pramu\OneDrive\Documents\GitHub
   git clone https://github.com/yourusername/personal-knowledge-base.git
   cd personal-knowledge-base
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   copy .env.example .env
   ```
   
   Edit `.env` and add your OpenRouter API key:
   ```
   OPENROUTER_API_KEY=your_api_key_here
   ```

5. **Run the application**
   ```bash
   cd backend
   python app.py
   ```

6. **Open your browser**
   
   Navigate to: `http://localhost:8000`

## 📖 Usage

### Upload Documents

1. Click the upload area or drag and drop files
2. Supported formats: PDF, DOCX, TXT
3. Documents are automatically processed and indexed

### Ask Questions

1. Enter your OpenRouter API key in the settings (saved in browser)
2. Type your question in the chat input
3. Get AI-powered answers with source citations

### Manage Documents

- View all uploaded documents in the left sidebar
- See statistics (document count, chunk count)
- Delete documents you no longer need

## 🔑 Getting Your OpenRouter API Key

1. Visit [OpenRouter](https://openrouter.ai/keys)
2. Sign up for a free account
3. Create a new API key
4. Copy and paste it into the application settings

**Free Model Used**: `meta-llama/llama-3.3-70b-instruct`

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern web framework for building APIs
- **ChromaDB**: Vector database for storing embeddings
- **sentence-transformers**: Free, local embedding generation
- **PyPDF2**: PDF text extraction
- **python-docx**: DOCX text extraction

### Frontend
- **Vanilla JavaScript**: No framework overhead
- **Modern CSS**: Glassmorphism, gradients, animations
- **Responsive Design**: Works on desktop and mobile

### AI
- **OpenRouter**: LLM API gateway
- **Llama 3.3 70B**: Free, powerful language model

## 📁 Project Structure

```
personal-knowledge-base/
├── backend/
│   ├── app.py                 # FastAPI server
│   ├── document_processor.py  # Document text extraction
│   ├── embeddings.py          # Embedding generation
│   ├── vector_store.py        # ChromaDB integration
│   └── rag_engine.py          # RAG query processing
├── frontend/
│   ├── index.html            # Main UI
│   ├── styles.css            # Styling
│   └── app.js                # Frontend logic
├── uploads/                  # Temporary file storage
├── chroma_db/               # Vector database (auto-created)
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## 🔒 Privacy & Security

- **Local Processing**: Embeddings are generated locally on your machine
- **Local Storage**: Documents and vectors stored in local ChromaDB
- **API Key**: Stored securely in browser localStorage (never sent to our server)
- **No Cloud Dependencies**: Only the LLM calls use OpenRouter API

## 🎯 Use Cases

- 📚 **Research**: Upload academic papers and query findings
- 💼 **Work**: Index company documents and policies
- 📖 **Learning**: Upload textbooks and study materials
- 📝 **Notes**: Create a searchable personal knowledge base
- 🔍 **Analysis**: Ask questions across multiple documents

## 🚧 Future Enhancements

- [ ] Support for more file formats (MD, HTML, etc.)
- [ ] Conversation history persistence
- [ ] Multiple knowledge bases (workspaces)
- [ ] Advanced filters and search
- [ ] Export chat history
- [ ] Dark/Light theme toggle
- [ ] Document preview

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [ChromaDB](https://www.trychroma.com/)
- Embeddings by [sentence-transformers](https://www.sbert.net/)
- LLM from [OpenRouter](https://openrouter.ai/)

---

**Made with ❤️ for knowledge seekers**
