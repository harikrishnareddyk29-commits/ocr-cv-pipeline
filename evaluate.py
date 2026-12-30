"""Measure exact-field match and elapsed time on a synthetic invoice."""
import json
import tempfile
import time
from pathlib import Path
from examples.generate_invoice import EXPECTED, generate
from ocr import process


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "invoice.png"
        generate(path)
        started = time.perf_counter()
        result = process(path)
        elapsed = (time.perf_counter() - started) * 1000
        matches = {key: result["fields"][key] == value for key, value in EXPECTED.items()}
        print(json.dumps({"expected": EXPECTED, "actual": result["fields"], "field_matches": matches,
                          "exact_match_rate": sum(matches.values()) / len(matches),
                          "mean_word_confidence": result["mean_word_confidence"], "elapsed_ms": round(elapsed, 2)}, indent=2))
