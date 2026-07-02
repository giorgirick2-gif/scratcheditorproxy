from flask import Flask, Response, request
import requests
import re

app = Flask(__name__)

# The base URL we are proxying
SCRATCH_URL = "https://scratch.mit.edu"

@app.route('/<project_id>', defaults={'path': ''})
@app.route('/<project_id>/<path:path>')
def proxy(project_id, path):
    # Construct the target URL
    if path == '':
        url = f"{SCRATCH_URL}/projects/{project_id}/editor/"
    else:
        url = f"{SCRATCH_URL}/{path}"

    # Fetch content from Scratch
    resp = requests.get(url, params=request.args)

    # 1. Strip security headers that block iframes
    excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection', 'x-frame-options', 'content-security-policy']
    headers = {name: value for (name, value) in resp.headers.items() 
               if name.lower() not in excluded_headers}

    # 2. Rewrite HTML content to point back to our proxy
    content = resp.content
    if 'text/html' in resp.headers.get('Content-Type', ''):
        # Replace absolute paths with our proxy path
        content = content.replace(b'src="/', b'src="https://scratch.mit.edu/')
        content = content.replace(b'href="/', b'href="https://scratch.mit.edu/')
    
    return Response(content, resp.status_code, headers)

if __name__ == '__main__':
    app.run()
