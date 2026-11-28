#!/usr/bin/env python3
"""Local server for the BJYM Pandabeswar Mandal 4 pages.

Serves this folder (members.html, complaint.html, add-member.html, members.csv)
and lets the pages save members.csv and complaints.csv in the same folder.

Run:   python3 server.py [port]
Open:  http://localhost:8000/members.html     (opens automatically)
Stop:  Ctrl+C
"""
import http.server
import os
import shutil
import sys
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
WRITABLE = {"/members.csv", "/complaints.csv"}  # the only files the pages may write
MAX_BYTES = 5 * 1024 * 1024


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_PUT(self):
        path = self.path.split("?")[0]
        if path not in WRITABLE:
            self.send_error(403, "Only members.csv and complaints.csv can be written")
            return
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BYTES:
            self.send_error(413, "File too large")
            return
        data = self.rfile.read(length)
        target = os.path.join(ROOT, path.lstrip("/"))
        tmp = target + ".tmp"
        try:
            if os.path.exists(target):  # keep one backup of the previous version
                shutil.copyfile(target, target + ".bak")
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, target)
        except OSError as e:  # e.g. file open in Excel on Windows
            self.send_error(500, str(e))
            return
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    url = f"http://localhost:{PORT}/members.html"
    print("Serving", ROOT)
    print("Open   ", url)
    print("Press Ctrl+C to stop.")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
