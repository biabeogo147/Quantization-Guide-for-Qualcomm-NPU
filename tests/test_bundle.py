"""Check bundle integrity using only the standard library."""
import hashlib
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class BundleTests(unittest.TestCase):
    """Check editable diagrams and portable common assets."""

    def test_common_snapshot(self):
        """A standalone checkout must contain exactly the approved shared bytes."""
        for line in (ROOT/'shared.sha256').read_text(encoding='utf8').splitlines()[1:]:
            digest, name = line.split('  ')
            payload = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
            self.assertEqual(hashlib.sha256(payload).hexdigest(), digest, name)

    def test_drawio(self):
        """Validate graph references and corresponding vector exports."""
        sources = list((ROOT/'diagrams').glob('*.drawio'))
        self.assertGreaterEqual(len(sources), 14)
        for src in sources:
            cells = ET.parse(src).findall('.//mxCell')
            ids = {cell.get('id') for cell in cells}
            self.assertEqual(len(cells),len(ids))
            self.assertTrue(any(cell.get('vertex')=='1' for cell in cells))
            for cell in cells:
                for key in ('parent','source','target'):
                    if key in cell.attrib:
                        self.assertIn(cell.get(key),ids,src.name)
            self.assertTrue(src.with_suffix('.pdf').read_bytes().startswith(b'%PDF-'))

    def test_typesetting_inputs(self):
        """Prevent a regression to inline diagram code or missing diagram sources."""
        for directory in ('frontmatter','preamble','chapters','figures','appendices','style'):
            for src in (ROOT/directory).rglob('*.tex'):
                tex=src.read_text(encoding='utf8')
                self.assertNotRegex(tex,r'tikzpicture|\\usetikzlibrary|\\pgfmath|\{(?:tikz|pgfplots)\}')
                for path in re.findall(r'\{(diagrams/[^}]+\.pdf)\}',tex):
                    self.assertTrue((ROOT/path).with_suffix('.drawio').exists(),path)
