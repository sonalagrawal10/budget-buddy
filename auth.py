"""
auth.py - Registration and login logic.

Passwords are NEVER stored as plain text. Each password is combined with a
random "salt" and hashed with PBKDF2-HMAC-SHA256 (200,000 rounds). Only the
salt and the hash are saved in the database. At login we hash the entered
password with the stored salt and compare the two hashes.
"""
import hashlib
import hmac
import os
import re

import db

ITERATIONS = 200_000


def hash_password(password, salt_hex=None):
    """Return (hash_hex, salt_hex). A new random salt is created if none is given."""
    salt = bytes.fromhex(salt_hex) if salt_hex else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return digest.hex(), salt.hex()


def validate_registration(full_name, username, password, confirm):
    """Return a list of error messages (an empty list means the input is valid)."""
    errors = []
    if len(full_name.strip()) < 2:
        errors.append("Please enter your full name.")
    if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username.strip()):
        errors.append("Username must be 3-20 characters: letters, numbers or underscore.")
    if len(password) < 6:
        errors.append("Password must be at least 6 characters long.")
    if password != confirm:
        errors.append("Passwords do not match.")
    return errors


def register_user(full_name, username, password, confirm):
    """Create a new account. Returns (success, list_of_errors)."""
    errors = validate_registration(full_name, username, password, confirm)
    if errors:
        return False, errors

    password_hash, salt = hash_password(password)
    created = db.create_user(
        full_name.strip(), username.strip().lower(), password_hash, salt
    )
    if not created:
        return False, ["This username is already taken. Please choose another one."]
    return True, []


def login_user(username, password):
    """Return {'id', 'full_name'} if the credentials are correct, otherwise None."""
    user = db.get_user(username.strip().lower())
    if user is None:
        return None
    candidate_hash, _ = hash_password(password, user["salt"])
    # compare_digest avoids timing attacks when comparing hashes
    if hmac.compare_digest(candidate_hash, user["password_hash"]):
        return {"id": user["id"], "full_name": user["full_name"]}
    return None
