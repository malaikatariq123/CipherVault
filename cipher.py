"""
cipher.py
---------
Core Caesar Cipher logic for CipherVault.

IMPORTANT EDUCATIONAL NOTE:
The Caesar Cipher is a classical substitution cipher used for teaching
basic cryptographic concepts. It is NOT secure and should NEVER be used
to protect real, sensitive, or production data. Modern applications use
algorithms like AES, RSA, or ChaCha20 instead.

This module contains pure functions only - no Flask, no database,
no I/O. This keeps the cryptographic logic easy to test and reason about.
"""

import string

ALPHABET_SIZE = 26


def _shift_char(char: str, shift: int) -> str:
    """
    Shift a single character by `shift` positions in the alphabet.

    - Uppercase letters wrap within A-Z.
    - Lowercase letters wrap within a-z.
    - Any other character (spaces, punctuation, digits, symbols)
      is returned unchanged.
    """
    if char in string.ascii_uppercase:
        start = ord('A')
        return chr((ord(char) - start + shift) % ALPHABET_SIZE + start)

    if char in string.ascii_lowercase:
        start = ord('a')
        return chr((ord(char) - start + shift) % ALPHABET_SIZE + start)

    # Numbers, spaces, punctuation, and everything else pass through untouched
    return char


def caesar_encrypt(text: str, shift: int) -> str:
    """
    Encrypt `text` using a Caesar Cipher with the given `shift`.

    Example:
        caesar_encrypt("HELLO", 3) -> "KHOOR"
    """
    normalized_shift = shift % ALPHABET_SIZE
    return "".join(_shift_char(ch, normalized_shift) for ch in text)


def caesar_decrypt(text: str, shift: int) -> str:
    """
    Decrypt `text` that was encrypted with a Caesar Cipher using `shift`.

    Decryption is just encryption with the shift reversed.

    Example:
        caesar_decrypt("KHOOR", 3) -> "HELLO"
    """
    normalized_shift = shift % ALPHABET_SIZE
    return caesar_encrypt(text, -normalized_shift)


def process_text(text: str, shift: int, operation: str) -> str:
    """
    Single entry point used by app.py.

    `operation` must be either "encrypt" or "decrypt".
    Raises ValueError for anything else, so the route can handle it cleanly.
    """
    operation = operation.lower().strip()

    if operation == "encrypt":
        return caesar_encrypt(text, shift)
    elif operation == "decrypt":
        return caesar_decrypt(text, shift)
    else:
        raise ValueError(f"Unknown operation: {operation}")
