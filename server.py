#!/usr/bin/env python3
import json, os, uuid, base64, urllib.parse, urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler
from datetime import datetime

DATA_DIR = 'data'
UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
OUT_DIR = os.path.join(DATA_DIR, 'generated_sites')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
DB_FILE = os.path.join(DATA_DIR, 'quotes.json')

if not os.path.exists(DB_FILE):
    with open(DB_FILE, 'w') as f: json.dump([], f)

def load_quotes():
    with open(DB_FILE) as f: return json.load(f)

def save_quotes(q):
    with open(DB_FILE, 'w') as f: json.dump(q, f, indent=2)

class Handler(SimpleHTTPRequestHandler):
    def _json(self, code, payload):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode())

    def do_GET(self):
        if self.path == '/api/quotes':
            return self._json(200, load_quotes())
        return super().do_GET()

    def do_POST(self):
        if self.path == '/api/quotes':
            length = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(length) or b'{}')
            quotes = load_quotes()
            qid = str(uuid.uuid4())
            saved_images = []
            for i, img in enumerate(data.get('images', [])):
                if ',' in img:
                    b64 = img.split(',',1)[1]
                    raw = base64.b64decode(b64)
                    path = os.path.join(UPLOAD_DIR, f'{qid}_{i}.png')
                    with open(path,'wb') as f: f.write(raw)
                    saved_images.append(path)
            record = {**data, 'id': qid, 'createdAt': datetime.utcnow().isoformat()+'Z', 'images': saved_images, 'status': 'new'}
            quotes.append(record)
            save_quotes(quotes)
            return self._json(201, {'ok': True, 'id': qid})
        if self.path.startswith('/api/generate/'):
            qid = self.path.split('/')[-1]
            quotes = load_quotes()
            q = next((x for x in quotes if x['id']==qid), None)
            if not q: return self._json(404, {'error':'not found'})
            folder = os.path.join(OUT_DIR, qid)
            os.makedirs(folder, exist_ok=True)
            html = f"""<!doctype html><html><head><meta charset='utf-8'><title>{q.get('businessName','Client Site')}</title></head><body><h1>{q.get('businessName','Client Site')}</h1><p>{q.get('businessDescription','')}</p><p>Color direction: {q.get('colorVibe','')}</p><p>Pages: {q.get('pages','')}</p></body></html>"""
            with open(os.path.join(folder, 'index.html'),'w') as f: f.write(html)
            q['status'] = 'generated'
            q['generatedPath'] = folder
            save_quotes(quotes)
            return self._json(200, {'ok': True, 'path': folder})
        return self._json(404, {'error':'unknown route'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8000'))
    print(f'Serving on http://localhost:{port}')
    HTTPServer(('', port), Handler).serve_forever()
