import os
import json
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer

# Automatically make the folder if it's missing
if not os.path.exists("my_users"):
    os.makedirs("my_users")

class MyServer(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        BaseHTTPRequestHandler.end_headers(self)

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8'))
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        # Clean the username so people can't use sneaky directory tricks
        safe_username = os.path.basename(username)

        # ---- REGISTRATION FLOW ----
        if self.path == '/register':
            if safe_username and password:
                hashed_password = hashlib.sha256(password.encode()).hexdigest()
                file_path = f"my_users/{safe_username}.txt"
                
                with open(file_path, "w") as file:
                    file.write(f"Password_Hash: {hashed_password}")
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"message": "Success"}).encode())
            else:
                self.send_response(400)
                self.end_headers()

        # ---- LOGIN FLOW ----
        elif self.path == '/login':
            file_path = f"my_users/{safe_username}.txt"
            
            if os.path.exists(file_path):
                with open(file_path, "r") as file:
                    stored_line = file.read()
                
                incoming_hash = hashlib.sha256(password.encode()).hexdigest()
                expected_hash = stored_line.replace("Password_Hash: ", "").strip()

                if incoming_hash == expected_hash:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"message": "Access Granted"}).encode())
                    return

            self.send_response(401)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"message": "Invalid Username or Password"}).encode())

# Dynamic port assignment for cloud platforms (defaults to 8000 for local testing)
port = int(os.environ.get("PORT", 8000))
server = HTTPServer(('0.0.0.0', port), MyServer)
print(f"🚀 Secure Python Server is live on port {port}...")
server.serve_forever()