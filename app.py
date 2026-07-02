from flask import Flask, Response, request
import requests

app = Flask(__name__)

# The official Scratch base URL
SCRATCH_BASE = "https://scratch.mit.edu"

@app.route('/<project_id>', defaults={'path': ''})
@app.route('/<project_id>/<path:path>')
def proxy_handler(project_id, path):
    # Determine the target URL
    if path == '':
        target_url = f"{SCRATCH_BASE}/projects/{project_id}/editor/"
    else:
        target_url = f"{SCRATCH_BASE}/{path}"

    # Impersonate a real browser to bypass 404/Blocking
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Host": "scratch.mit.edu",
        "Referer": "https://scratch.mit.edu/"
    }

    # Fetch content from Scratch
    resp = requests.get(target_url, headers=headers, params=request.args)

    # Filter out security headers that block iframes
    excluded_headers = [
        'content-encoding', 'content-length', 'transfer-encoding', 
        'connection', 'x-frame-options', 'content-security-policy'
    ]
    
    headers = {name: value for (name, value) in resp.headers.items() 
               if name.lower() not in excluded_headers}

    # Return the proxied response
    return Response(resp.content, resp.status_code, headers)

if __name__ == '__main__':
    app.run()
