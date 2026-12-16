import os
import uuid
import zipfile

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename

from PIL import Image
import fitz
from pdf2docx import Converter
from docx2pdf import convert as docx_to_pdf

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

UPLOAD_FOLDER = "uploads"
CONVERTED_FOLDER = "converted"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {
        "status": "success",
        "message": "FileMaster backend is running!"
    }


@app.route("/convert", methods=["POST"])
def convert_file():

    if "file" not in request.files:
        return jsonify({"error": "Please select a file."}), 400

    file = request.files["file"]
    tool = request.form.get("tool")

    if not file.filename:
        return jsonify({"error": "No file selected."}), 400

    original_name = secure_filename(file.filename)
    extension = os.path.splitext(original_name)[1].lower()
    unique_id = uuid.uuid4().hex

    input_path = os.path.join(UPLOAD_FOLDER, unique_id + extension)
    file.save(input_path)

    try:

        if tool == "PDF to Word":

            if extension != ".pdf":
                raise ValueError("Please upload a PDF file.")

            output_name = unique_id + ".docx"
            output_path = os.path.join(CONVERTED_FOLDER, output_name)

            converter = Converter(input_path)
            try:
                converter.convert(output_path)
            finally:
                converter.close()

        elif tool == "Word to PDF":

            if extension != ".docx":
                raise ValueError("Please upload a DOCX file.")

            output_name = unique_id + ".pdf"
            output_path = os.path.join(CONVERTED_FOLDER, output_name)

            docx_to_pdf(input_path, output_path)

            if not os.path.exists(output_path):
                raise ValueError("Conversion failed. Microsoft Word may be required.")

        elif tool == "Image to PDF":

            if extension not in [".jpg", ".jpeg", ".png"]:
                raise ValueError("Please upload a JPG or PNG image.")

            output_name = unique_id + ".pdf"
            output_path = os.path.join(CONVERTED_FOLDER, output_name)

            with Image.open(input_path) as image:
                image.convert("RGB").save(output_path, "PDF")

        elif tool == "PDF to Images":

            if extension != ".pdf":
                raise ValueError("Please upload a PDF file.")

            pdf = fitz.open(input_path)
            image_folder = os.path.join(CONVERTED_FOLDER, unique_id)
            os.makedirs(image_folder, exist_ok=True)

            try:
                for page_number, page in enumerate(pdf):
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    pix.save(os.path.join(
                        image_folder, f"page_{page_number + 1}.png"
                    ))
            finally:
                pdf.close()

            output_name = unique_id + ".zip"
            output_path = os.path.join(CONVERTED_FOLDER, output_name)

            with zipfile.ZipFile(output_path, "w") as zip_file:
                for image_file in os.listdir(image_folder):
                    full_path = os.path.join(image_folder, image_file)
                    zip_file.write(full_path, image_file)

        elif tool == "JPG to PNG":

            if extension not in [".jpg", ".jpeg"]:
                raise ValueError("Please upload a JPG image.")

            output_name = unique_id + ".png"
            output_path = os.path.join(CONVERTED_FOLDER, output_name)

            with Image.open(input_path) as image:
                image.save(output_path, "PNG")

        elif tool == "PNG to JPG":

            if extension != ".png":
                raise ValueError("Please upload a PNG image.")

            output_name = unique_id + ".jpg"
            output_path = os.path.join(CONVERTED_FOLDER, output_name)

            with Image.open(input_path) as image:
                image.convert("RGB").save(output_path, "JPEG", quality=95)

        else:
            raise ValueError("Invalid conversion tool.")

        return jsonify({
            "success": True,
            "message": "File converted successfully!",
            "download_url": f"/download/{output_name}"
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 400

    finally:
        if os.path.exists(input_path):
            os.remove(input_path)


@app.route("/download/<filename>")
def download_file(filename):

    safe_name = secure_filename(filename)
    file_path = os.path.join(CONVERTED_FOLDER, safe_name)

    if not os.path.isfile(file_path):
        return "File not found.", 404

    return send_file(file_path, as_attachment=True)


if __name__ == "__main__":
    print("Starting FileMaster Website...")
    app.run(host="0.0.0.0", port=5000, debug=True)
