"""Render the pre-calculated A4 example using the same JS as the interactive form."""
import json
import re
import subprocess
from hashlib import sha256

from lxml import html


def transport_example(root, markup):
    page = html.fromstring(markup)
    fields = ('transDistance', 'transMass', 'transMode', 'transReturn')
    defaults = [page.get_element_by_id(field).value for field in fields]
    script = root / 'js/narzedzia.js'
    # Node reads the same raw form values and formats them with the Polish locale.
    result = subprocess.run(
        ['node', root / 'scripts/transport-example.cjs', *defaults], check=True, capture_output=True, text=True,
    )
    for field, value in zip(('transResult', 'transPerTon', 'transPerTkm'), json.loads(result.stdout), strict=True):
        # Keep the original serialization of the rest of the historical HTML page.
        pattern = rf'(<span id="{field}">)[^<]*(</span>)'
        markup, count = re.subn(pattern, lambda m: m[1] + value + m[2], markup)
        if count != 1:
            raise ValueError(f'Expected exactly one output for {field}')
    version = sha256(script.read_bytes()).hexdigest()[:10]
    return re.sub(r'(src="js/narzedzia\.js\?v=)[^"]+', lambda m: m[1] + version, markup)
