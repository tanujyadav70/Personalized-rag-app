import os

# FORCE HuggingFace to use PyTorch and ignore TensorFlow/Keras completely
os.environ["USE_TF"] = "0"
os.environ["USE_TORCH"] = "1"

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# 1. Define the path to your PDF
pdf_path = "student_handbook.pdf"

print("Loading PDF...")
loader = PyPDFLoader(pdf_path)
docs = loader.load()

# 2. Split the document into chunks
print("Splitting text into chunks...")
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500, 
    chunk_overlap=50, 
    add_start_index=True
)
chunks = text_splitter.split_documents(docs)
print(f"Total chunks created: {len(chunks)}")

# 3. Create local embeddings using PyTorch and store them in ChromaDB
print("Generating embeddings and creating ChromaDB...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_store = Chroma.from_documents(
    documents=chunks, 
    embedding=embeddings, 
    persist_directory="./chroma_db"
)

print("✅ Database successfully created! A new folder named 'chroma_db' has been generated.")