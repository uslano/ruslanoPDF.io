from flask import Flask, request, jsonify, send_from_directory, render_template_string
import os
import json
from PyPDF2 import PdfMerger
from pdf2image import convert_from_path
import pytesseract
import pdfplumber
from reportlab.pdfgen import canvas
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from pdfrw import PdfReader, PdfWriter

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
ANNOT_DIR = os.path.join(BASE_DIR, "annotations")
OCR_DIR = os.path.join(BASE_DIR, "ocr")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(ANNOT_DIR, exist_ok=True)
os.makedirs(OCR_DIR, exist_ok=True)

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>PDF Editor</title>
<style>
body{margin:0;font-family:Segoe UI,Arial}
header{background:#2d2d2d;color:#fff;padding:10px;display:flex;gap:10px}
button{background:#444;color:#fff;border:none;padding:8px 14px;cursor:pointer}
button:hover{background:#666}
main{padding:20px}
#log{white-space:pre-wrap;background:#f0f0f0;padding:10px;margin-top:10px}
</style>
</head>
<body>

<header>
<button onclick="document.getElementById('file').click()">Открыть</button>
<button onclick="ocr()">OCR</button>
<button onclick="window.print()">Печать</button>
</header>

<main>
<input type="file" id="file" accept="application/pdf" hidden>
<div id="log"></div>
</main>

<script>
let currentFile=null;
document.getElementById('file').onchange=async e=>{
 const f=e.target.files[0];
 currentFile=f.name;
 const fd=new FormData();
 fd.append("file",f);
 const r=await fetch("/upload",{method:"POST",body:fd});
 document.getElementById("log").textContent=await r.text();
}
async function ocr(){
 if(!currentFile)return;
 const r=await fetch("/ocr",{method:"POST",headers:{'Content-Type':'application/json'},body:JSON.stringify({file:currentFile})});
 document.getElementById("log").textContent=(await r.json()).text;
}
</script>

</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    path = os.path.join(UPLOAD_DIR, f.filename)
    f.save(path)
    return {"uploaded": f.filename}

@app.route("/ocr", methods=["POST"])
def ocr():
    name = request.json.get("file")
    pages = convert_from_path(os.path.join(UPLOAD_DIR, name), dpi=300)
    text = "\n".join(pytesseract.image_to_string(p, lang="rus+eng") for p in pages)
    with open(os.path.join(OCR_DIR, f"{name}.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    return {"text": text}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
