"""
Simple HTTP server to serve the yearbook dashboard and images.
Run: python server.py
Open: http://localhost:8080
"""
import http.server
import socketserver
import json
import os
import urllib.parse
import mimetypes

PORT = 8080
ROOT = os.path.dirname(os.path.abspath(__file__))

class YearbookHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)
    
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        
        if parsed.path == '/' or parsed.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            with open(os.path.join(ROOT, 'dashboard.html'), 'rb') as f:
                self.wfile.write(f.read())
            return
        
        if parsed.path == '/api/students' or parsed.path == '/api/images':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            json_path = os.path.join(ROOT, 'images.json')
            with open(json_path, 'rb') as f:
                self.wfile.write(f.read())
            return
        
        # Serve images and other static files
        return super().do_GET()
    
    def log_message(self, format, *args):
        pass  # Suppress logs for cleanliness

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), YearbookHandler) as httpd:
        print(f"Yearbook Dashboard running at http://localhost:{PORT}")
        print("Press Ctrl+C to stop.")
        httpd.serve_forever()
