import os 
from dotenv import load_dotenv
load_dotenv()
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

def process_pdf(file_path):
    loader = PyPDFLoader(file_path)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 500,
        chunk_overlap = 50
    )

    chunks = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings()

    vectorstore = Chroma.from_documents(chunks,embeddings)

    return vectorstore

def get_answer(vectorstore,question):

    retriever = vectorstore.as_retriever()

    docs = retriever.invoke(question)

    context = "\n\n".join([doc.page_content for doc in docs])

    model = ChatOpenAI(
        model="openai/gpt-oss-120b",
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    )

    prompt = f"""
        You are a course assistant ai.

        Answer strictly based on the context.
        It the answer is not in context then say,"not mentioned in pdf".

        Context:{context}
        Question:{question}
"""
    
    response = model.invoke(prompt)
    return response.content