import os
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


def export_to_docx(payload, output_path, temp_dir):
    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2)

    judul = payload.get("judul", "Latihan Soal Matematika SMP Kelas 9")
    h = doc.add_heading(judul, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER

    meta = payload.get("meta", {}) or {}
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(
        f"Mata Pelajaran: {meta.get('mapel', 'Matematika')}   |   "
        f"Kelas: {meta.get('kelas', 'IX')}   |   "
        f"Tingkat: {meta.get('level', '-')}"
    )
    run.font.size = Pt(10)

    doc.add_paragraph()

    for i, q in enumerate(payload.get("soal", []), 1):
        par = doc.add_paragraph()
        r = par.add_run(f"{i}. ")
        r.bold = True
        par.add_run(q.get("pertanyaan", ""))

        gpath = q.get("gambar_path")
        if gpath and os.path.exists(gpath):
            doc.add_picture(gpath, width=Cm(8))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        tipe = q.get("tipe", "pg")

        if tipe == "pg" and q.get("opsi"):
            for k in ["A", "B", "C", "D"]:
                val = q["opsi"].get(k)
                if val:
                    op = doc.add_paragraph()
                    op.paragraph_format.left_indent = Cm(0.8)
                    op.add_run(f"{k}. {val}")

        elif tipe == "bs":
            op = doc.add_paragraph()
            op.paragraph_format.left_indent = Cm(0.8)
            op.add_run("Benar / Salah")

        elif tipe == "esai":
            for _ in range(3):
                doc.add_paragraph("")

        doc.add_paragraph()

    doc.add_page_break()
    doc.add_heading("KUNCI JAWABAN DAN PEMBAHASAN", level=1)

    for i, q in enumerate(payload.get("soal", []), 1):
        par = doc.add_paragraph()
        r = par.add_run(f"{i}. ")
        r.bold = True
        par.add_run(f"Jawaban: {q.get('jawaban', '-')}")

        if q.get("pembahasan"):
            pp = doc.add_paragraph()
            pp.paragraph_format.left_indent = Cm(0.8)
            label = pp.add_run("Pembahasan: ")
            label.italic = True
            pp.add_run(q["pembahasan"])

        doc.add_paragraph()

    doc.save(output_path)
    return output_path
