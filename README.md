# InternSwipe
A local full-stack internship discovery demo. React + Flask + MongoDB.

## Windows setup
Install Python 3.10+, Node.js 20+ and MongoDB Community Server. Start MongoDB on port 27017.
Open the project folder in VS Code. In PowerShell terminal 1:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and replace SECRET_KEY with a long random secret (generate with `python -c "import secrets; print(secrets.token_hex(32))"`). Then run:

```powershell
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe app.py
```
In terminal 2, from the project root:

```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Register, filter internships, skip or save applications. Touch devices support horizontal swipes.

## Architecture
React UI -> Flask REST API -> MongoDB (users, internships, actions).
Passwords are hashed; Flask signed session cookies identify logged-in users. The demo uses localhost HTTP and is not production-hardened. Sample companies and listings are fictional. Saving an application does not send it to an employer. Profile functionality is limited to account creation and viewing the account name; no profile editor is included.

## API
POST /api/register, /api/login, /api/logout, /api/swipe
GET /api/me, /api/internships?skill=&location=, /api/applications
