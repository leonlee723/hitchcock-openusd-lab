"""Check the locked local NumPy tree before importing it in the isolated USD worker."""

from hashlib import sha256
from ..sdk_identity import ROOT, digest
from ..protocol import require

RUNTIME = ROOT / ".lab/h/runtime"


def package_hash():
    h = sha256()
    for path in sorted(RUNTIME.glob("numpy*/**/*")):
        if path.is_file() and path.suffix in (".so", ".py", ".0"):
            require(path.resolve() == path, "IDENTITY_MISMATCH")
            h.update(str(path.relative_to(RUNTIME)).encode())
            h.update(digest(path).encode())
    return h.hexdigest()


NUMPY_SHA256 = "0b81749135d30c7d117cae18979b46f62a757d0eb59705227403873b4c98a960"
