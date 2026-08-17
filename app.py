import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Load API key from .env file
load_dotenv()

app = Flask(__name__)

# 1. Load the existing ChromaDB vector store
print("Loading Database and Models...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_store = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})

# 2. Set up Groq LLM & Prompt
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an AI assistant for university students. Answer the question based *only* on the provided context. If you do not know the answer, say that you do not know.\n\nContext:\n{context}"),
    ("human", "{input}")
])

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# 3. Create RAG Chain
rag_chain = (
    {"context": retriever | format_docs, "input": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

# --- FLASK ROUTES ---

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    query = data.get("query", "")
    
    if not query:
        return jsonify({"error": "No query provided"}), 400
    
    try:
        # Generate Answer
        answer = rag_chain.invoke(query)
        
        # Fetch Sources for the UI
        retrieved_docs = retriever.invoke(query)
        sources = list(set([doc.metadata.get("page", "Unknown") for doc in retrieved_docs]))
        
        return jsonify({"answer": answer, "sources": sources})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("✅ Server is starting! Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=True, port=5000)