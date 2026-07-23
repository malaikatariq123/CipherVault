"""
app.py
------
Flask routes for CipherVault. Business logic lives in cipher.py,
persistence lives in database.py — this file just wires HTTP requests
to those modules and renders templates.
"""

import os
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
from werkzeug.security import check_password_hash

import cipher
import database as db

app = Flask(__name__)

# SECRET_KEY must come from an environment variable in production.
# A fallback is provided ONLY so local development doesn't crash if it's unset —
# never rely on this fallback outside of local testing.
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-insecure-key-change-me")

# Admin credentials come from environment variables — never hardcoded.
# ADMIN_PASSWORD_HASH must be a Werkzeug password hash (see README for how to generate one).
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")

MAX_TEXT_LENGTH = 5000  # basic guardrail against absurdly large inputs


# Ensure the database and its table exist before the app starts serving requests
db.init_db()


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------

def login_required(view_func):
    """Redirect to /admin/login if the session isn't authenticated as admin."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)
    return wrapped


def validate_cipher_input(text, shift_raw):
    """
    Validate user input for the encrypt/decrypt form.
    Returns (is_valid, error_message, shift_int).
    """
    if text is None or text.strip() == "":
        return False, "Please enter some text.", None

    if len(text) > MAX_TEXT_LENGTH:
        return False, f"Text is too long (max {MAX_TEXT_LENGTH} characters).", None

    if shift_raw is None or str(shift_raw).strip() == "":
        return False, "Shift key is required.", None

    try:
        shift = int(shift_raw)
    except (ValueError, TypeError):
        return False, "Shift key must be a whole number.", None

    return True, None, shift


# ----------------------------------------------------------------------
# Public routes
# ----------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/process", methods=["POST"])
def process():
    """
    Single endpoint handling both encrypt and decrypt.
    Expects JSON: { text, shift, operation }
    Returns JSON: { success, result, error }
    """
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    shift_raw = data.get("shift", "")
    operation = (data.get("operation") or "").lower().strip()

    if operation not in ("encrypt", "decrypt"):
        return jsonify(success=False, error="Invalid operation."), 400

    is_valid, error_message, shift = validate_cipher_input(text, shift_raw)
    if not is_valid:
        return jsonify(success=False, error=error_message), 400

    try:
        result = cipher.process_text(text, shift, operation)
    except Exception:
        # Never leak internal error details to the client
        return jsonify(success=False, error="Something went wrong processing your text."), 500

    try:
        db.save_history(operation, text, result, shift)
    except Exception:
        # If logging fails, the user should still get their result —
        # history logging is secondary to the core cipher feature.
        pass

    return jsonify(success=True, result=result, operation=operation, shift=shift)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        print("LOGIN ROUTE HIT")
        print("USERNAME ENTERED:", repr(username))
        print("EXPECTED USERNAME:", repr(ADMIN_USERNAME))
        print("PASSWORD VALID:", check_password_hash(ADMIN_PASSWORD_HASH, password))

        valid_username = username == ADMIN_USERNAME
        valid_password = (
            bool(ADMIN_PASSWORD_HASH)
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        )

        if valid_username and valid_password:
            session["admin_logged_in"] = True
            session.permanent = False
            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password.", "error")
        return render_template("login.html"), 401

    return render_template("login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


# ----------------------------------------------------------------------
# Admin dashboard
# ----------------------------------------------------------------------

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    operation_filter = request.args.get("operation", "").strip().lower()
    search_text = request.args.get("search", "").strip()

    if operation_filter not in ("encrypt", "decrypt"):
        operation_filter = None

    history = db.get_all_history(
        operation_filter=operation_filter,
        search_text=search_text if search_text else None,
    )
    stats = db.get_stats()

    return render_template(
        "dashboard.html",
        history=history,
        stats=stats,
        current_filter=operation_filter or "",
        current_search=search_text,
    )


@app.route("/admin/delete/<int:record_id>", methods=["POST"])
@login_required
def admin_delete(record_id):
    deleted = db.delete_record(record_id)
    if deleted:
        flash(f"Record #{record_id} deleted.", "success")
    else:
        flash(f"Record #{record_id} was not found.", "error")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/clear", methods=["POST"])
@login_required
def admin_clear():
    confirmation = request.form.get("confirm", "")
    if confirmation != "yes":
        flash("Clear-all was not confirmed. No records were deleted.", "error")
        return redirect(url_for("admin_dashboard"))

    db.clear_all_history()
    flash("All history records were deleted.", "success")
    return redirect(url_for("admin_dashboard"))


# ----------------------------------------------------------------------
# Error handlers
# ----------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template("index.html"), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify(success=False, error="Internal server error."), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
