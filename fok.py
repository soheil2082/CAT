#!/usr/bin/env python3
"""
Secure authentication demo:
- Keeps your username->password rule (duodecimal mapping + swap rules)
- Adds pepper + per-user salt + PBKDF2-HMAC-SHA256
- Stores only salt + hash in a JSON file
"""

import os
import json
import secrets
import hashlib
import hmac
from getpass import getpass
from pathlib import Path

USERS_FILE = Path("users_db.json")
# Set a secret pepper in your environment: export AUTH_PEPPER="a-very-secret-value"
PEPPER = os.environ.get("AUTH_PEPPER")
if not PEPPER:
    # Warning — in production exit and require a pepper. Here we generate a temp pepper and warn.
    print("WARNING: AUTH_PEPPER not set in environment. Using a randomly-generated runtime pepper (not persistent).")
    PEPPER = secrets.token_hex(16)


# -------------------------------
# Duodecimal conversion (no zero)
# -------------------------------
DUO_DIGITS = "123456789XYZ"  # digit values 1..12

def to_duodecimal_no_zero(n: int) -> str:
    """Convert 1-based integer n (1.. ) to the custom base-12 digits without zero."""
    if n <= 0:
        raise ValueError("n must be >= 1")
    result = ""
    while n > 0:
        n -= 1
        result = DUO_DIGITS[n % 12] + result
        n //= 12
    return result


def char_to_duodecimal(text: str) -> str:
    out = []
    for ch in text.lower():
        if 'a' <= ch <= 'z':
            num = ord(ch) - ord('a') + 1
            out.append(to_duodecimal_no_zero(num))
        else:
            # keep non-letters (space, punctuation) as-is — or you can map them specially
            out.append(ch)
    return "".join(out)


# -------------------------------
# Username -> base password rule
# -------------------------------
def process_word(word: str) -> str:
    """Apply the username transformation per your rules (no left reverse, reverse right, swap)."""
    if not word:
        return ""
    n = len(word)
    if n % 2 == 1:  # odd
        mid = n // 2
        left = word[:mid]
        m = word[mid]
        right = word[mid+1:]
        right_rev = right[::-1]
        base = right_rev + m + left
    else:  # even
        half = n // 2
        left = word[:half]
        right = word[half:]
        right_rev = right[::-1]
        base = right_rev + left
    return char_to_duodecimal(base)


def password_from_username(username: str) -> str:
    """Process multi-word username: returns string with space-separated processed words (duodecimal digits)."""
    words = username.split()
    processed = [process_word(w) for w in words]
    return " ".join(processed)


# -------------------------------
# Key derivation & storage
# -------------------------------
def derive_key(password: str, salt: bytes, iterations: int = 200_000) -> bytes:
    """Derive a secure key from password + salt using PBKDF2-HMAC-SHA256."""
    # pepper is appended to password before deriving (server-side secret)
    pw_peppered = (password + PEPPER).encode("utf-8")
    key = hashlib.pbkdf2_hmac("sha256", pw_peppered, salt, iterations, dklen=32)
    return key


def load_users() -> dict:
    if USERS_FILE.exists():
        return json.loads(USERS_FILE.read_text())
    return {}


def save_users(data: dict):
    USERS_FILE.write_text(json.dumps(data, indent=2))


def create_user(username: str):
    """Create user record: computes deterministic password from username, then salts+hashes it."""
    users = load_users()
    if username in users:
        print("User already exists.")
        return

    base_password = password_from_username(username)  # deterministic result like "1295..."
    # You could also let user input an extra secret here to increase entropy
    salt = secrets.token_bytes(16)
    key = derive_key(base_password, salt)

    users[username] = {
        "salt": salt.hex(),
        "key": key.hex(),
        "iterations": 200_000
    }
    save_users(users)
    print(f"User '{username}' created. (stored hash + salt only).")
    print(f"NOTE: base password (derived from username) is: {base_password}  <-- keep it secret!")


def verify_login(username: str, provided_password: str) -> bool:
    users = load_users()
    rec = users.get(username)
    if not rec:
        return False
    salt = bytes.fromhex(rec["salt"])
    expected_key = bytes.fromhex(rec["key"])
    iterations = rec.get("iterations", 200_000)
    provided_derived = hashlib.pbkdf2_hmac("sha256", (provided_password + PEPPER).encode("utf-8"), salt, iterations, dklen=32)
    return hmac.compare_digest(provided_derived, expected_key)


# -------------------------------
# Interactive CLI
# -------------------------------
def cli_create_user():
    username = input("New username (e.g. 'soheil alizadeh'): ").strip()
    if not username:
        print("Username required.")
        return
    create_user(username)


def cli_login():
    username = input("Username: ").strip()
    if not username:
        print("Username required.")
        return
    # Let the user either enter the final password directly OR compute from username automatically
    mode = input("Type '1' to enter password manually, '2' to use username-derived password: ").strip()
    if mode == "1":
        provided = getpass("Enter password (hidden): ")
    else:
        provided = password_from_username(username)
        print("(Using derived password from username.)")

    ok = verify_login(username, provided)
    if ok:
        print("Access Granted ✓")
    else:
        print("Access Denied ✗")


def main():
    print("Options: [1] Create user  [2] Login  [q] Quit")
    while True:
        cmd = input("Choose: ").strip().lower()
        if cmd == "1":
            cli_create_user()
        elif cmd == "2":
            cli_login()
        elif cmd in ("q", "quit", "exit"):
            break
        else:
            print("Unknown option. 1=create user, 2=login, q=quit")


if __name__ == "__main__":
    main()
