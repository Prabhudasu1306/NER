from flask import Flask, request, render_template
import spacy
from spacy import displacy
from docx import Document
import PyPDF2
import io

nlp = spacy.load("en_core_web_sm")

app = Flask(__name__)

def extract_text(file, filename):
    text = ""
    if filename.endswith(".txt"):
        text = file.read().decode("utf-8", errors="ignore")
    elif filename.endswith(".docx"):
        doc = Document(file)
        text = "\n".join([para.text for para in doc.paragraphs])
    elif filename.endswith(".pdf"):
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
    return text

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/entity', methods=['POST', 'GET'])
def entity():
    if request.method == 'POST':
        file = request.files['file']
        if file:
            filename = file.filename.lower()
            text = extract_text(file, filename)

            if text.strip() == "":
                return render_template("index.html", html="<p>No readable text found in the file.</p>")

            doc = nlp(text)
            html = displacy.render(doc, style="ent", jupyter=False)
            return render_template("index.html", html=html, text=text)

    # handle GET request
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
