from flask import Flask, render_template, request, send_file
import os, tempfile, zipfile
from PyPDF2 import PdfReader, PdfWriter

app = Flask(__name__)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/edit', methods=['POST'])
def edit_pdf():
    if 'pdfs' not in request.files:
        return "PDF yüklenmedi", 400

    uploaded_files = request.files.getlist("pdfs")
    temp_dir = tempfile.mkdtemp()
    output_files = []

    for file in uploaded_files:
        if file.filename.endswith('.pdf'):
            input_pdf = PdfReader(file)
            output_pdf = PdfWriter()

            # PDF kısıtlama kaldırma / tüm sayfaları ekleme
            for page in input_pdf.pages:
                output_pdf.add_page(page)

            output_path = os.path.join(temp_dir, f"edited_{file.filename}")
            with open(output_path, "wb") as f_out:
                output_pdf.write(f_out)
            output_files.append(output_path)

    # Hepsini ZIP'e koy
    zip_path = os.path.join(temp_dir, "edited_pdfs.zip")
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for f in output_files:
            zipf.write(f, os.path.basename(f))

    return send_file(zip_path, as_attachment=True, download_name="edited_pdfs.zip")

if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5000)
