from flask import Flask, Response, request
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

@app.route('/<project_id>')
def proxy_editor(project_id):
    # Fetch the actual editor page
    url = f"https://scratch.mit.edu/projects/{project_id}/editor/"
    resp = requests.get(url)
    
    # Parse HTML
    soup = BeautifulSoup(resp.content, 'html.parser')
    
    # REWRITE LINKS: This is the hard part. 
    # You need to find all <link>, <script>, and <img> tags and
    # prefix their src/href attributes with your domain URL.
    for tag in soup.find_all(['script', 'link', 'img']):
        if tag.get('src') and tag.get('src').startswith('/'):
            tag['src'] = f"https://scratch.mit.edu{tag['src']}"
            
    # Strip headers
    headers = {k: v for k, v in resp.headers.items() 
               if k.lower() not in ['x-frame-options', 'content-security-policy']}
    
    return Response(str(soup), headers=headers)
