from flask import Flask, render_template, request, jsonify
import requests
from dotenv import load_dotenv
import os
from flask import send_file
import io




# ==============================
# LOAD ENV
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("OPENAI_API_KEY")
API_URL = "https://api.openai.com/v1/chat/completions"

app = Flask(__name__)

# ==============================
# LANDING PAGE
# ==============================
@app.route("/", methods=["GET"])
def landing():
    return render_template("landing.html")
# ==============================
# HALAMAN ANALISIS (GET)
# ==============================
@app.route("/analisis", methods=["GET"])
def halaman_analisis():
    return render_template("index.html")

# ==============================
# PROSES ANALISIS AI (POST)
# ==============================
@app.route("/cari", methods=["POST"])
def cari_sejarah():
    try:
        data = request.get_json()
        tanggal = data.get("tanggal")
        bulan = data.get("bulan")
        tahun = data.get("tahun")

        if not tanggal or not bulan or not tahun:
            return jsonify({
                "hasil": "Tanggal, bulan, dan tahun wajib diisi."
            })

        prompt = f"""
Kamu adalah sejarawan Indonesia profesional.

Cari peristiwa sejarah Indonesia
yang terjadi pada:
Tanggal : {tanggal}
Bulan   : {bulan}
Tahun   : {tahun}

Aturan:
- Fokus hanya pada sejarah Indonesia
- Jangan mengarang fakta
- Jika tidak ada peristiwa penting, jawab:
  "Tidak ditemukan peristiwa sejarah Indonesia yang signifikan."

Jika ada, jelaskan secara terstruktur:
Judul Peristiwa:
Deskripsi Singkat:
Latar Belakang:
Dampak Jangka Pendek:
Dampak Jangka Panjang:
Makna Sejarah:
"""

        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "Kamu adalah pakar sejarah Indonesia."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2
            },
            timeout=30
        )

        if response.status_code != 200:
            return jsonify({
                "hasil": f"Error API ({response.status_code}): {response.text}"
            })

        hasil = response.json()["choices"][0]["message"]["content"]
        return jsonify({"hasil": hasil})

    except Exception as e:
        return jsonify({
            "hasil": f"Terjadi error backend: {str(e)}"
        })
@app.route("/download-pdf", methods=["POST"])
def download_pdf():
    data = request.get_json()
    isi = data.get("hasil")
    tanggal = data.get("tanggal")
    bulan = data.get("bulan")
    tahun = data.get("tahun")

    if not isi:
        return jsonify({"error": "Tidak ada data untuk diunduh"}), 400

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Analisis Sejarah Indonesia")
    y -= 20

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, f"Tanggal Analisis: {tanggal} {bulan} {tahun}")
    y -= 30

    pdf.setFont("Helvetica", 10)

    for line in isi.split("\n"):
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = height - 50
        pdf.drawString(50, y, line)
        y -= 14

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="analisis_sejarah_indonesia.pdf",
        mimetype="application/pdf"
        
    )
@app.route("/pdf", methods=["POST"])
def pdf_view():
    data = request.get_json()
    return render_template(
        "pdf.html",
        hasil=data.get("hasil"),
        tanggal=data.get("tanggal"),
        bulan=data.get("bulan"),
        tahun=data.get("tahun")
    )

@app.route("/riwayat")
def riwayat():
    return render_template("history.html")

# ==============================
# RUN SERVER
# ==============================
if __name__ == "__main__":
    app.run(debug=True)
