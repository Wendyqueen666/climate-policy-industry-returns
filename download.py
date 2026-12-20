# Optional. Preserve the archived data when publishers revise a series.
from pathlib import Path
import csv
import hashlib
from urllib.request import urlopen

root = Path(__file__).resolve().parent
(root / 'raw').mkdir(exist_ok=True)
with (root / 'sources.csv').open() as manifest:
    for row in csv.DictReader(manifest):
        with urlopen(row['url'], timeout=120) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() == row['sha256']:
            (root / 'raw' / row['file']).write_bytes(data)
        else:
            print('Different version, skipped:', row['file'])
