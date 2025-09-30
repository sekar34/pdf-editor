from flask import Flask, render_template, request, send_file
import os
from PyPDF2 import PdfReader, PdfWriter
import zipfile
import io

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/edit", methods=["POST"])
def edit_pdf():
    if "pdf" in request.files:
        pdf_file = request.files["pdf"]
        filepath = os.path.join(UPLOAD_FOLDER, pdf_file.filename)
        pdf_file.save(filepath)

        reader = PdfReader(filepath)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)

        edited_path = os.path.join(UPLOAD_FOLDER, "edited.pdf")
        with open(edited_path, "wb") as f:
            writer.write(f)

        return send_file(edited_path, as_attachment=True)

    elif "pdfs" in request.files:
        pdf_files = request.files.getlist("pdfs")
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, "w") as zipf:
            for pdf_file in pdf_files:
                filepath = os.path.join(UPLOAD_FOLDER, pdf_file.filename)
                pdf_file.save(filepath)

                reader = PdfReader(filepath)
                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)

                edited_path = filepath.replace(".pdf", "_edited.pdf")
                with open(edited_path, "wb") as f:
                    writer.write(f)

                zipf.write(edited_path, os.path.basename(edited_path))

        zip_buffer.seek(0)
        return send_file(zip_buffer, as_attachment=True, download_name="edited_pdfs.zip")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
