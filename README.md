1. Project Architecture & Explanation
Project Overview
The Personalized Assistant RAG (Retrieval-Augmented Generation) System is a full-stack, local AI-powered web application built specifically for personalized output on specific document. It bridges the gap between an LLM's general capabilities and confidential, confidential documents by providing accurate, context-grounded answers complete with exact document page references.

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
┌────────────────────────────────────────────────────────────────────────┐
 |                      1. APPLICATION INITIALIZATION                     |
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
                  [ Load Environment Variables (.env) ]
                                     │
                                     ▼
           [ Initialize Hugging Face Embeddings ('all-MiniLM-L6-v2') ]
                                     │
                                     ▼
                [ Initialize Groq LLM ('openai/gpt-oss-120b') ]
                                     │
                                     ▼
                [ Start Flask Web Server on Port 5000 ]


 ┌────────────────────────────────────────────────────────────────────────┐
 |                      2. DYNAMIC PDF UPLOAD WORKFLOW                    |
 |                               (POST /upload)                           |
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
                 [ User uploads PDF file via Web UI ]
                                     │
                                     ▼
               [ Save file locally to /uploads folder ]
                                     │
                                     ▼
                  [ LangChain PyPDFLoader extracts text ]
                                     │
                                     ▼
            [ RecursiveCharacterTextSplitter (Chunks: 500 chars) ]
                                     │
                                     ▼
           [ ChromaDB Vector Store created & saved to /chroma_db ]
                                     │
                                     ▼
              [ Initialize Retriever (k=3 semantic matches) ]


 ┌────────────────────────────────────────────────────────────────────────┐
 |                    3. RUNTIME QUERY & RAG WORKFLOW                     |
 |                                (POST /ask)                             |
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
                [ User types question in Web UI chat box ]
                                     │
                                     ▼
                [ Flask backend receives query payload ]
                                     │
                                     ▼
         [ Vector Similarity Search: Retriever queries ChromaDB ]
                                     │
                                     ▼
       [ Extract Top-3 Text Chunks & Get Source Page Metadata ]
                                     │
                                     ▼
           [ Prompt Construction: Combine System Rules + Context + Query ]
                                     │
                                     ▼
         [ Groq LLM Inference API generates context-grounded response ]
                                     │
                                     ▼
           [ Append Page Source Citations to Response String ]
                                     │
                                     ▼
         [ JSON Response sent back to Frontend & Rendered in Chat UI ]
3. README File (README.md)
Create a file named README.md in your project root directory and paste the content below into it:

Markdown
# 🎓 Personalized Assistant - Local RAG Application

A full-stack Retrieval-Augmented Generation (RAG) web application built to help people instantly query their official handbooks/documnets. The application runs locally using **Flask**, **LangChain**, **ChromaDB**, **Hugging Face**, and **Groq's high-speed LLM inference API**.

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

