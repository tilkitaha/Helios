"""Reconstruct the exact input files from the Azure public release."""
import hashlib
import itertools
from pathlib import Path
from urllib.request import urlopen

BASE = 'https://github.com/Azure/AzurePublicDataset/releases/download/dataset-llm-2024/'

def main():
    for line in Path('inputs.sha256').read_text().splitlines():
        expected, name = line.split()
        path = Path(name)
        if path.exists():
            data = path.read_bytes()
        else:
            url = BASE + f'AzureLLMInferenceTrace_{path.stem}_1week.csv'
            with urlopen(url, timeout=90) as response:
                data = b''.join(itertools.islice(response, 250001))
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f'Unexpected bytes in {name}. Check the source before continuing.')
        if not path.exists():
            with path.open('xb') as out:
                out.write(data)
        if name == 'code.csv':
            pilot = Path('trace.csv')
            sample = b''.join(data.splitlines(keepends=True)[:50001])
            if not pilot.exists():
                with pilot.open('xb') as out:
                    out.write(sample)
            if pilot.read_bytes() != sample:
                raise ValueError('Pilot does not match code trace')
        print('Verified', name)

if __name__ == '__main__':
    main()
