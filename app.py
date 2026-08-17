import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Configure upload folder
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Initialize Embeddings & LLM globally
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

# Global variables to hold active vector store and retriever
vector_store = None
retriever = None
current_filename = "None"

# Try loading existing chroma_db if available at startup
if os.path.exists("./chroma_db"):
    try:
        vector_store = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        current_filename = "Default Handbook"
    except Exception as e:
        print("Could not load default vector store:", e)

@app.route("/")
def home():
    return render_template("index.html", current_file=current_filename)

@app.route("/upload", methods=["POST"])
def upload_file():
    global vector_store, retriever, current_filename
    
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
        
    if file and file.filename.endswith(".pdf"):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        
        try:
            # 1. Load the uploaded PDF
            loader = PyPDFLoader(filepath)
            docs = loader.load()
            
            # 2. Split into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500, chunk_overlap=50, add_start_index=True
            )
            chunks = text_splitter.split_documents(docs)
            
            # 3. Create a fresh Vector Store for this document
            vector_store = Chroma.from_documents(
                documents=chunks, 
                embedding=embeddings, 
                persist_directory="./chroma_db"
            )
            retriever = vector_store.as_retriever(search_kwargs={"k": 3})
            current_filename = filename
            
            return jsonify({"success": True, "filename": filename})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
            
    return jsonify({"error": "Only PDF files are supported!"}), 400

@app.route("/ask", methods=["POST"])
def ask_question():
    global retriever
    if retriever is None:
        return jsonify({"answer": "Please upload a PDF document first using the upload panel above!"})
        
    data = request.get_json()
    user_query = data.get("message")
    
    if not user_query:
        return jsonify({"error": "No message provided"}), 400

    try:
        # Retrieve relevant chunks
        retrieved_docs = retriever.invoke(user_query)
        context = "\n\n".join([doc.page_content for doc in retrieved_docs])
        
        # Extract page sources for citation
        sources = set()
        for doc in retrieved_docs:
            page_num = doc.metadata.get("page", 0) + 1
            sources.add(str(page_num))
        source_str = ", ".join(sorted(sources))

        # Build RAG chain prompt
        template = """Answer the question based only on the following context. If you don't know the answer, say you don't know.
        
        Context:
        {context}
        
        Question: {question}
        """
        prompt = ChatPromptTemplate.from_template(template)
        
        chain = (
            {"context": lambda x: context, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        answer = chain.invoke(user_query)
        
        if source_str:
            answer += f"\n\n📎 *Source: Page(s) {source_str}*"
            
        return jsonify({"answer": answer})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("✅ Server is starting! Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=True, port=5000)