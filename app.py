import os
import sys
import json
import base64
import tempfile
import threading
import functools
import http.server
import socketserver

import webview

from diagrams import render as render_diagram_spec
from docx_export import export_to_docx


def base_path():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def start_local_server():
    directory = base_path()
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=directory
    )
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return port, httpd


class Api:
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="pembuat_soal_")

    def ping(self):
        return {"ok": True, "temp": self.temp_dir}

    def render_diagram(self, spec):
        try:
            if isinstance(spec, str):
                spec = json.loads(spec)
            path = os.path.join(
                self.temp_dir, f"gambar_{os.urandom(4).hex()}.png"
            )
            render_diagram_spec(spec, path)
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            return {
                "ok": True,
                "image": "data:image/png;base64," + b64,
                "path": path,
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def export_docx(self, payload):
        try:
            window = webview.windows[0]
            save_path = window.create_file_dialog(
                webview.SAVE_DIALOG,
                save_filename="Soal_Matematika_SMP9.docx",
                file_types=("Word Document (*.docx)", "All files (*.*)"),
            )
            if not save_path:
                return {"ok": False, "error": "Dibatalkan"}
            if isinstance(save_path, (list, tuple)):
                save_path = save_path[0]
            if not save_path.lower().endswith(".docx"):
                save_path += ".docx"

            export_to_docx(payload, save_path, self.temp_dir)
            return {"ok": True, "path": save_path}
        except Exception as e:
            return {"ok": False, "error": str(e)}


def main():
    port, httpd = start_local_server()
    api = Api()

    webview.create_window(
        "Pembuat Soal Matematika SMP Kelas 9",
        url=f"http://127.0.0.1:{port}/index.html",
        js_api=api,
        width=1150,
        height=900,
        min_size=(820, 620),
        resizable=True,
    )
    webview.start(debug=False)


if __name__ == "__main__":
    main()
