import shutil
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from ocr import extract_fields, parse_tsv, preprocess, process
from examples.generate_invoice import EXPECTED, generate


class OCRTests(unittest.TestCase):
    def test_fields(self):
        self.assertEqual(EXPECTED, extract_fields("Invoice number: INV-12345\nDate: 2025-01-31\nSubtotal: $100.00\nTotal: $1,234.56"))

    def test_missing_fields(self):
        self.assertEqual({"invoice_number": None, "date": None, "total": None}, extract_fields("a note"))

    def test_subtotal_not_total(self):
        self.assertIsNone(extract_fields("Subtotal: $10.00")["total"])

    def test_tsv(self):
        tsv = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n5\t1\t1\t1\t1\t1\t3\t5\t20\t10\t91.6\tHello\n5\t1\t1\t1\t1\t2\t30\t5\t20\t10\t90\tWorld\n"
        text, words = parse_tsv(tsv)
        self.assertEqual("Hello World", text)
        self.assertEqual([3, 5, 20, 10], words[0]["box"])

    def test_preprocess(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source.png"
            output = root / "prepared.png"
            Image.new("RGB", (200, 100), "white").save(source)
            preprocess(source, output)
            with Image.open(output) as image:
                self.assertEqual("L", image.mode)
                self.assertEqual((1200, 600), image.size)

    @unittest.skipUnless(shutil.which("tesseract"), "Tesseract not installed")
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invoice.png"
            generate(path)
            result = process(path)
            self.assertEqual(EXPECTED, result["fields"])
            self.assertGreater(result["mean_word_confidence"], 0)
            self.assertTrue(result["words"])


if __name__ == "__main__":
    unittest.main()
