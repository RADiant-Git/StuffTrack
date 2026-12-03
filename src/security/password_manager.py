from hashlib import pbkdf2_hmac
from hmac import compare_digest
from secrets import token_bytes

SCHEME = "pbkdf2_sha256"
ITERATIONS = 600_000
SALT_BYTES = 16
PREFIX_PLAIN = "plain:"


def hash_password(plain_password: str) -> str:
    salt = token_bytes(SALT_BYTES)
    digest = pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, ITERATIONS)
    return "$".join((SCHEME, str(ITERATIONS), salt.hex(), digest.hex()))


def is_legacy_hash(stored_hash: str) -> bool:
    return stored_hash.startswith(PREFIX_PLAIN)


def verify_password(plain_password: str, stored_hash: str) -> bool:
    if not plain_password or not stored_hash:
        return False
    password = plain_password.encode("utf-8")
    if is_legacy_hash(stored_hash):
        return compare_digest(password, stored_hash[len(PREFIX_PLAIN):].encode("utf-8"))

    try:
        scheme, rounds, salt_hex, digest_hex = stored_hash.split("$")
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        iterations = int(rounds)
    except ValueError:
        return False

    if scheme != SCHEME or not 1 <= iterations <= ITERATIONS:
        return False
    if len(salt) != SALT_BYTES or len(expected) != 32:
        return False
    digest = pbkdf2_hmac("sha256", password, salt, iterations)
    return compare_digest(digest, expected)
