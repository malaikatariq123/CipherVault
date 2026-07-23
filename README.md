# CipherVault — Secure Encryption & Decryption System

A portfolio-quality Flask web application demonstrating classical cryptography
concepts through a Caesar Cipher, built with a professional cybersecurity-themed
UI, admin-only history tracking, and secure development practices.

> **Project 2 — Cybersecurity Internship, DecodeLabs**

---

## ⚠️ Educational Disclaimer

**The Caesar Cipher is a classical substitution cipher used purely for teaching
basic encryption concepts.** It shifts each letter a fixed number of positions
through the alphabet and can be broken almost instantly with basic frequency
analysis or brute force (only 25 possible shifts exist).

**This project does NOT provide real security.** It must never be used to
protect actual sensitive, personal, or production data. Modern applications
should use vetted, standard algorithms such as AES-256, RSA, or ChaCha20,
implemented through audited libraries — never hand-rolled ciphers.

---

## Features

- Encrypt or decrypt text with a custom numeric shift key
- Clean validation: empty text, missing shift key, and non-numeric shift key
  are all caught with friendly error messages instead of crashing
- One-click copy of the result
- Every operation is logged to a private SQLite history table
- Admin-only dashboard (session-authenticated) to view, search, filter,
  delete, and clear history — never exposed to public users
- Dark, cybersecurity-themed, responsive UI (desktop and mobile)
- Deployment-ready for Railway with Gunicorn

---

## Technologies Used

**Backend:** Python, Flask, SQLite, Werkzeug (password hashing), Flask sessions
**Frontend:** HTML5, CSS3, vanilla JavaScript
**Deployment:** Gunicorn, Railway

---

## Project Structure

```
CipherVault/
├── app.py              # Flask routes
├── cipher.py            # Caesar cipher logic (pure functions)
├── database.py           # SQLite access layer
├── requirements.txt
├── Procfile
├── README.md
├── .gitignore
├── templates/
│   ├── index.html
│   ├── login.html
│   └── dashboard.html
├── static/
│   ├── css/style.css
│   └── js/script.js
└── instance/
    └── ciphervault.db    # created at runtime, not committed to Git
```

---

## How the Caesar Cipher Works

Each letter is shifted forward through the alphabet by the shift key, wrapping
around after `Z`/`z`. Non-letter characters (spaces, punctuation, digits) are
left unchanged. Decryption simply shifts backward by the same amount.

**Example:**

```
Input:  HELLO
Shift:  3
Output: KHOOR
```

```
Input:  KHOOR
Shift:  3
Output: HELLO   (decryption reverses the shift)
```

---

## Installation & Local Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd CipherVault
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set environment variables

CipherVault reads its configuration from environment variables — **never
hardcode secrets in source code.**

| Variable              | Description                                      |
|------------------------|---------------------------------------------------|
| `SECRET_KEY`           | Flask session secret — use a long random string  |
| `ADMIN_USERNAME`       | Username for admin login                         |
| `ADMIN_PASSWORD_HASH`  | Werkzeug hash of the admin password (not plaintext) |

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Generate the admin password hash:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your-chosen-password'))"
```

**macOS / Linux:**

```bash
export SECRET_KEY="paste-your-generated-key-here"
export ADMIN_USERNAME="admin"
export ADMIN_PASSWORD_HASH="paste-your-generated-hash-here"
```

**Windows (PowerShell):**

```powershell
$env:SECRET_KEY="paste-your-generated-key-here"
$env:ADMIN_USERNAME="admin"
$env:ADMIN_PASSWORD_HASH="paste-your-generated-hash-here"
```

### 5. Run locally

```bash
python app.py
```

Visit `http://localhost:5000`.

---

## Admin Login Setup

1. Generate a password hash as shown above.
2. Set `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH` as environment variables.
3. Go to `/admin/login` and sign in with your chosen username/password
   (the plaintext password — the hash is only ever compared, never stored
   or logged in plaintext).
4. You'll be redirected to `/admin/dashboard`.
5. Use `/admin/logout` to end the session.

Unauthenticated visits to `/admin/dashboard` automatically redirect to
`/admin/login`.

---

## Database Information

- SQLite database stored at `instance/ciphervault.db`, created automatically
  on first run.
- A single `history` table logs every successful encrypt/decrypt operation:
  `id`, `operation`, `input_text`, `output_text`, `shift_key`, `created_at`.
- History is **never** exposed through any public route or API — only the
  authenticated `/admin/dashboard` route can read it.
- The `instance/` folder is included in `.gitignore` so the database (and any
  private data in it) is never committed to GitHub.

---

## Security Considerations

- Admin password is never stored in plaintext — only a Werkzeug hash is kept,
  and only via an environment variable.
- `SECRET_KEY`, `ADMIN_USERNAME`, and `ADMIN_PASSWORD_HASH` are all read from
  environment variables, not hardcoded.
- All SQL queries use parameterized statements (`?` placeholders) to prevent
  SQL injection.
- Jinja2 auto-escaping is used throughout, so user-submitted text displayed
  in the dashboard is safely escaped.
- Deleting a record or clearing all history requires a `POST` request —
  never possible via a simple `GET` link — and clearing all history requires
  explicit confirmation.
- Admin routes are protected by a `login_required` decorator checking Flask
  session state; unauthenticated access redirects to the login page.
- Input validation prevents empty text, missing shift keys, and non-numeric
  shift keys from ever reaching the cipher logic or crashing the app.
- The Caesar Cipher itself is explicitly documented (here and in the UI) as
  an educational tool with no real cryptographic security.

---

## Future Improvements

- Support additional classical ciphers (Vigenère, Atbash) for comparison
- Rate limiting on the `/process` and `/admin/login` endpoints
- CSRF token protection on all POST forms
- Pagination for large history tables
- Export history to CSV from the admin dashboard
- Optional two-factor authentication for admin login

---

## Deployment (Railway)

1. Push this repository to GitHub (the `.gitignore` already excludes secrets
   and the database).
2. Create a new project on [Railway](https://railway.app) and connect your
   GitHub repository.
3. In the Railway project's **Variables** tab, add:
   - `SECRET_KEY`
   - `ADMIN_USERNAME`
   - `ADMIN_PASSWORD_HASH`
4. Railway automatically detects `requirements.txt` and the `Procfile`
   (`web: gunicorn app:app`) and deploys the app.
5. Once deployed, Railway provides a public URL for your live CipherVault
   instance.

---

## Author

Built as **Project 2** for the Cybersecurity Internship at **DecodeLabs**.

*This project is intended for educational and portfolio purposes to
demonstrate encryption fundamentals, secure Flask development practices,
and full-stack application architecture.*
