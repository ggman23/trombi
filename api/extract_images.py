
from flask import Flask, request, jsonify
import base64, io
import fitz  # PyMuPDF

app = Flask(__name__)

@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return resp

@app.route("/api/extract_images", methods=["GET"])
def ok():
    return jsonify({"ok": True})

@app.route("/api/extract_images", methods=["OPTIONS"])
def options():
    return ("", 204)

@app.route("/api/extract_images", methods=["POST"])
def extract_images():
    if "pdf" not in request.files:
        return jsonify({"error": "missing file field 'pdf'"}), 400
    f = request.files["pdf"]
    data = f.read()
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception as e:
        return jsonify({"error": f"cannot open pdf: {e}"}), 400

    pages = []
    for page_index in range(len(doc)):
        page = doc[page_index]
        images = []
        for im in page.get_images(full=True):
            xref = im[0]
            try:
                pix = fitz.Pixmap(doc, xref)
                if pix.n >= 4 and pix.alpha == 0:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                buf = io.BytesIO()
                pix.save(buf, format="png")
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                images.append("data:image/png;base64," + b64)
            except Exception:
                pass
        pages.append({"page": page_index + 1, "images": images})

    return jsonify({"pages": pages})
