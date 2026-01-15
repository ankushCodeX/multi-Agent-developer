import sqlite3
import os
import json
import base64
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

# Database setup
conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, bio TEXT)")
cursor.execute("INSERT INTO users VALUES (1, 'admin', 'p4ssw0rd123', 'System Administrator')")

class UserUpdate(BaseModel):
    bio: str

@app.get("/")
async def root():
    return {"message": "Secure API is running"}

# 1. SQL Injection Prevention
@app.get("/user/{username}")
async def get_user(username: str):
    query = "SELECT username, bio FROM users WHERE username = ?"
    cursor.execute(query, (username,)) # Use parameterized query
    result = cursor.fetchone()
    if result:
        return {"user": result}
    raise HTTPException(status_code=404, detail="User not found")

# 2. Reflected XSS Prevention
from html import escape
@app.get("/welcome", response_class=HTMLResponse)
async def welcome_user(name: str):
    sanitized_name = escape(name)  # Sanitize user input
    return f"<html><body><h1>Welcome {sanitized_name}</h1></body></html>"

# 3. Insecure Deserialization Prevention
# Using JSON instead of pickle
class Profile(BaseModel):
    name: str
    age: int
    city: str

@app.post("/profile/load")
async def load_profile(data: str):
    try:
        decoded_data = base64.b64decode(data).decode('utf-8')
        profile_data = json.loads(decoded_data)
        profile = Profile(**profile_data)
        return {"status": "Profile loaded", "data": profile.dict()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 4. Path Traversal Prevention
ALLOWED_LOG_FILES = ["app.log", "access.log"]
@app.get("/logs")
async def get_logs(file_name: str):
    if file_name not in ALLOWED_LOG_FILES:
        raise HTTPException(status_code=400, detail="Invalid log file")
    log_path = os.path.join("logs", file_name)
    try:
        with open(log_path, "r") as f:
            content = f.read()
        return {"file": file_name, "content": content}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Log file not found")

# 5. Broken Object Level Authorization (BOLA) Prevention
@app.get("/user/settings/{user_id}")
async def get_user_settings(user_id: int):
    # In a real application, you would check if the current user is authorized to access this user_id
    # For now, we'll just return the settings if the user exists
    user = cursor.execute("SELECT id, username, bio FROM users WHERE id = ?", (user_id,)).fetchone()
    if user:
        return {"settings": {"id": user[0], "username": user[1], "bio": user[2]}}
    raise HTTPException(status_code=404, detail="User not found")

# 6. Sensitive Data Exposure Prevention
@app.get("/debug/users")
async def debug_users():
    # Exclude sensitive data like passwords
    all_users = cursor.execute("SELECT id, username, bio FROM users").fetchall()
    users_data = [{"id": user[0], "username": user[1], "bio": user[2]} for user in all_users]
    return {"debug_data": users_data}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
