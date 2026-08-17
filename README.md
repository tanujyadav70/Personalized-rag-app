1. Project Architecture & Explanation
Project Overview
The Student Assistant RAG (Retrieval-Augmented Generation) System is a full-stack, local AI-powered web application built specifically for university students. It bridges the gap between an LLM's general capabilities and confidential, university-specific documents (such as student handbooks, code of conduct, and exam guidelines) by providing accurate, context-grounded answers complete with exact document page references.

Core Components & Architecture
Frontend (templates/index.html):

Built with Tailwind CSS for a responsive, modern dark-mode chat interface.

Utilizes asynchronous JavaScript (fetch API) to communicate smoothly with the backend without refreshing the page, featuring real-time "Thinking..." indicators and rendered source citations.

Backend Server (app.py):

Powered by Flask, handling HTTP routing, template rendering, and API request management.

Retrieval & Ingestion Engine (ingest.py):

Document Parsing: Loads PDF documents using LangChain’s PyPDFLoader.

Text Chunking: Employs RecursiveCharacterTextSplitter to break long documents down into digestible paragraphs (500-character chunks with 50-character overlap) to preserve contextual boundaries.

Embeddings & Vector Database: Uses Hugging Face's lightweight all-MiniLM-L6-v2 embedding model via PyTorch to convert text chunks into mathematical vectors, persisting them locally into ChromaDB.

Generation & Orchestration Engine:

Built on LangChain's expression language (LCEL).

Queries the local ChromaDB vector store using semantic similarity search (k=3) to find the most relevant handbook snippets.

Sends the retrieved context alongside user queries to Groq’s blazing-fast LLM API (running high-performance open models like llama-3.1-8b-instant or openai/gpt-oss-120b) to construct precise, hallucination-free answers.

2. System Workflow Flowchart
Plaintext
 ┌─────────────────────────────────────────────────────────┐
 |                   PHASE 1: INGESTION                    |
 |          (Runs locally once via 'ingest.py')            |
 └────────────────────────────┬────────────────────────────┘
                              │
                              ▼
                 [ student_handbook.pdf ]
                              │
                              ▼
                   [ PyPDFLoader (LangChain) ]
                              │
                              ▼
              [ RecursiveCharacterTextSplitter ]
                              │
                              ▼
              [ HuggingFace Embeddings Model ]
                              │
                              ▼
                 [ ChromaDB Vector Database ] 
                (Stored locally in /chroma_db)
                              │
                              ▼
 ┌─────────────────────────────────────────────────────────┐
 |                    PHASE 2: RUNTIME                     |
 |             (Live interaction via Flask)                |
 └────────────────────────────┬────────────────────────────┘
                              │
                              ▼
               [ User types query in Web UI ]
                              │
                              ▼
               [ Flask Backend Server (/ask) ]
                              │
        ┌─────────────────────┴─────────────────────┐
        ▼                                           ▼
 [ 1. Vector Search ]                       [ 2. Prompt Builder ]
   • ChromaDB searches                        • Combines system rules,
     local database for top                     retrieved text chunks,
     3 relevant chunks.                         and user question.
        │                                           │
        └─────────────────────┬─────────────────────┘
                              │
                              ▼
             [ Groq LLM Inference API (Llama/GPT-OSS) ]
             (Synthesizes human-like context-backed answer)
                              │
                              ▼
             [ Flask Backend Packages JSON Response ]
             (Includes AI Answer + Page Source Numbers)
                              │
                              ▼
             [ Frontend Web UI Renders Final Message ]
3. README File (README.md)
Create a file named README.md in your project root directory and paste the content below into it:

Markdown
# 🎓 University Student Assistant - Local RAG Application

A full-stack Retrieval-Augmented Generation (RAG) web application built to help university students instantly query their official student handbooks. The application runs locally using **Flask**, **LangChain**, **ChromaDB**, **Hugging Face**, and **Groq's high-speed LLM inference API**.

---

## 🚀 Features
* **Semantic Search:** Understands the underlying meaning of student questions (e.g., matching "taking a break" to "Leave of Absence policies") rather than relying on strict keyword matches.
* **Source Citations:** Automatically extracts and displays the exact page numbers from the PDF handbook where answers were found.
* **Blazing Fast Inference:** Powered by Groq LPU hardware for sub-second AI responses.
* **Privacy-First Local Storage:** The vector database is generated and stored locally on your machine.

---

## 🛠️ Tech Stack
* **Backend:** Python, Flask, LangChain
* **Database & Embeddings:** ChromaDB, Hugging Face (`all-MiniLM-L6-v2`), PyTorch
* **LLM Provider:** Groq API (`llama-3.1-8b-instant` / `openai/gpt-oss-120b`)
* **Frontend:** HTML5, Tailwind CSS, JavaScript

---

## 📂 Project Structure
```text
student-assistant-rag/
│
├── chroma_db/             # Local vector database (Generated via ingest.py)
├── templates/
│   └── index.html         # Frontend chat interface
├── .env                   # Secret API keys (Excluded from Git)
├── .gitignore             # Git ignore file
├── ingest.py              # Database ingestion script
├── app.py                 # Flask application server
├── requirements.txt       # Project dependencies
└── student_handbook.pdf   # Source university document
⚙️ Installation & Setup Guide
1. Clone the Repository
Bash
git clone [https://github.com/YOUR-USERNAME/student-assistant-rag.git](https://github.com/YOUR-USERNAME/student-assistant-rag.git)
cd student-assistant-rag
2. Install Dependencies
Bash
pip install -r requirements.txt
3. Set Up Environment Variables
Create a file named .env in the root folder and add your Groq API key:

Code snippet
GROQ_API_KEY=your_actual_groq_api_key_here
4. Add Your Handbook PDF
Place your university PDF document in the root folder and name it student_handbook.pdf.

5. Build the Local Vector Database
Run the ingestion script once to parse the PDF, generate embeddings, and create the local chroma_db folder:

Bash
python ingest.py
6. Run the Web Application
Start your local Flask development server:

Bash
python app.py
Open your browser and navigate to: http://127.0.0.1:5000

🛡️ License
This project is open-source and available under the MIT License.


---

