from django.shortcuts import render
from .pipeline import process_pdf, get_answer

vectorstore = None

def home(request):
    global vectorstore

    # Initialize session chat history
    if "chat_history" not in request.session:
        request.session["chat_history"] = []

    chat_history = request.session["chat_history"]

    if request.method == "POST":

        action = request.POST.get("action")

        # 🔹 Upload PDF
        if action == "upload":
            pdf_file = request.FILES.get("pdf")

            if pdf_file:
                with open("temp.pdf", "wb") as f:
                    for chunk in pdf_file.chunks():
                        f.write(chunk)

                vectorstore = process_pdf("temp.pdf")

        # 🔹 Ask Question
        elif action == "ask":
            question = request.POST.get("question")

            if question and vectorstore:
                answer = get_answer(vectorstore, question)

                chat_history.append({
                    "role": "user",
                    "content": question
                })

                chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

                request.session["chat_history"] = chat_history

    return render(request, "index.html", {
        "chat_history": chat_history
    })