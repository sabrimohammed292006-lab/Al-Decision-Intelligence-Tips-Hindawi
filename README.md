# 🧠 AI Decision Intelligence

### AI-Powered Decision Support System

An AI-powered decision support platform designed to help students make smarter academic and career decisions through structured analysis, alternative comparison, risk assessment, and actionable recommendations.

---

## 📌 Overview

**AI Decision Intelligence** is a local AI-powered platform that helps students evaluate different choices and make informed decisions.

Instead of simply generating an answer, the system analyzes a decision, compares available alternatives, evaluates decision criteria, identifies potential risks, highlights missing information, and generates a practical action plan.

The platform also integrates a **Retrieval-Augmented Generation (RAG)** pipeline, allowing users to upload documents and use their content as additional context during analysis.

---

## ✨ Features

- 🤖 **AI-Powered Decision Analysis:** Analyze decisions and generate structured recommendations.
- ⚖️ **Alternative Comparison:** Compare multiple options based on relevant criteria.
- 📊 **Criteria Evaluation:** Evaluate alternatives using different decision-making factors.
- ⚠️ **Risk Assessment:** Identify potential risks and challenges.
- 🔍 **Missing Information Detection:** Highlight information needed before making a decision.
- 📝 **Action Plan Generation:** Generate practical steps based on the analysis.
- 📚 **Knowledge Base:** Upload PDF, TXT, and Markdown documents.
- 🧠 **RAG Integration:** Retrieve relevant information from uploaded documents using semantic search.
- 💻 **Local AI Execution:** Run language models locally through Ollama.
- 🗂️ **Decision History:** Store and manage previous decisions using SQLite.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend API |
| Ollama | Local AI model execution |
| Qwen | Decision analysis and text generation |
| Nomic Embed Text | Text embeddings |
| LangChain | RAG pipeline integration |
| FAISS | Vector storage and similarity search |
| SQLite | Database |
| HTML | Frontend structure |
| CSS | User interface styling |
| JavaScript | Frontend interactions |

---

## 🏗️ System Architecture

The application follows a local AI-powered architecture:

1. The user submits a decision and available alternatives.
2. FastAPI receives and processes the request.
3. The decision engine prepares the analysis.
4. Ollama runs the local language model.
5. FAISS retrieves relevant information from the knowledge base when available.
6. The AI model generates a structured decision report.
7. The results are displayed through the web interface.

---

## 🔍 Retrieval-Augmented Generation (RAG)

The project integrates RAG to provide additional context from user-uploaded documents.

### RAG Workflow

1. Upload a PDF, TXT, or Markdown document.
2. Extract text content from the document.
3. Split the extracted text into smaller chunks.
4. Generate embeddings using Nomic Embed Text through Ollama.
5. Store and index the embeddings using FAISS.
6. Retrieve relevant chunks based on the user's question.
7. Provide retrieved context to the AI model during analysis.

This approach helps the system use information from uploaded documents instead of relying only on the language model's generated knowledge.

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.14 or a compatible Python version.
- Ollama installed and running.
- Git.
- Required local AI models.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Al-Decision-Intelligence
