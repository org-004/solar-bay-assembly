"""Purpose: Check how the file description lint reads source comments, scripts
and documentation. Keep code examples and empty placeholders from passing as
opening descriptions.
"""

from pathlib import Path
import tempfile
import unittest

from file_purpose import problem, purpose


class FilePurposeTest(unittest.TestCase):
    def test_extracts_only_the_opening_paragraph(self):
        self.assertEqual(
            purpose("// Purpose: Draw the cell\n// during playback.\n//\n// Usage\n", "//"),
            "Draw the cell during playback.",
        )
        self.assertEqual(
            purpose('#!/usr/bin/python3\n"""Purpose: Record a plan.\n\nUsage"""', "#"),
            "Record a plan.",
        )

    def test_formats(self):
        with tempfile.TemporaryDirectory() as root:
            for name, valid, invalid in [
                ("a.cc", "// Purpose: Draw the cell.", "// Misc\n// Purpose: Too late."),
                ("a.h", "// Purpose: Describe the platform.", "// Purpose: ...\n#include <map>"),
                ("BUILD.bazel", "# Purpose: Build the viewer.", "# Purpose:\n\nload()"),
                ("run", "#!/bin/sh\n# Purpose: Run the viewer.", "#!/bin/sh\necho hello"),
                ("a.py", '"""Purpose: Check the model."""', '"""Purpose:"""'),
                ("a.xml", "<!-- Purpose: Model the arm. -->", "<arm/>"),
                ("a.css", "/* Purpose: Style the report. */", "/* Purpose: */"),
                ("a.md", "# Layout\n\nHow the cell fits.", "# Layout\n\n## Details"),
            ]:
                with self.subTest(name=name):
                    path = Path(root, name)
                    path.write_text(valid)
                    self.assertIsNone(problem(path))
                    path.write_text(invalid)
                    self.assertIsNotNone(problem(path))


if __name__ == "__main__":
    unittest.main()
