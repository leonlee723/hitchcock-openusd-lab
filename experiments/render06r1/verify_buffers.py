"""Read back render passes against a trusted receipt digest and request."""
from pathlib import Path
from worker import PASSES, check, digest, read
import sys


def verify(out: Path, receipt: str) -> None:
    manifest = out / 'complete.json'
    check(digest(manifest) == receipt, 'INVALID_ARTIFACT')
    record = read(manifest)
    request = out / 'request.json'
    check(record['rc'] == 0 and digest(request) == record['request'], 'INVALID_ARTIFACT')
    width, height = read(request)['size']
    for name, channels in zip(PASSES, (4, 1, 3, 1, 1), strict=True):
        path = out / (name + '.bin')
        check(path.is_file() and not path.is_symlink(), 'MISSING_PASS')
        size = path.stat().st_size
        check(size == width * height * channels * 4, 'SHAPE')
        check(record['files'].get(path.name) == [size, digest(path)], 'INVALID_ARTIFACT')


if __name__ == '__main__':
    for prefix in sys.argv[1:]:
        receipts = sorted(Path(prefix).glob('runs/*/complete.json'))
        check(bool(receipts), 'NO_RECEIPTS')
        for item in receipts:
            verify(item.parent, digest(item))
        print(Path(prefix).name, len(receipts), 'verified')
