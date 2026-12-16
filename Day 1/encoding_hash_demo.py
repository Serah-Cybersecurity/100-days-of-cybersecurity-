import base64
import hashlib

# Security Takeaway:
# - Base64 is ENCODING (reversible representation), NOT encryption. Anyone can decode it.
# - SHA-256 is a cryptographic HASH (one-way digest), NOT reversible. Used for integrity checks.

sample = "day1-security-check"
encoded = base64.b64encode(sample.encode("utf-8")).decode("utf-8")
decoded = base64.b64decode(encoded.encode("utf-8")).decode("utf-8")
digest = hashlib.sha256(sample.encode("utf-8")).hexdigest()

print("Encoded (Base64):", encoded)
print("Decoded (Base64):", decoded)
print("SHA-256 Digest:  ", digest)
print("Note: Base64 != Encryption; SHA-256 is a one-way hash.")
