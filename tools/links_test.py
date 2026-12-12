#!/usr/bin/env python3
"""The test of tools/links.py on a checkout made in a temporary directory.

bazel test //tools:links_test     (or: python3 tools/links_test.py)
"""

import os
import tempfile
import unittest

import links


def make(root, files):
    for path, text in files.items():
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)


class LinksTest(unittest.TestCase):
    def run_on(self, readme, extra=None):
        with tempfile.TemporaryDirectory() as root:
            make(
                root,
                dict(
                    {"a/b.h": "", "a/c/d.md": "", "pkg/x.txt": "", "pkg/README.md": readme},
                    **(extra or {}),
                ),
            )
            return links.problems(root, "pkg/README.md")

    def test_links_resolve_from_the_document(self):
        self.assertEqual(
            self.run_on(
                "[x](x.txt) [d](../a/c/d.md#top) ![i](<x.txt>)\n[ref]: ../a/b.h\n[root](/a/b.h)\n"
            ),
            [],
        )

    def test_broken_links_fail(self):
        found = self.run_on("[x](missing.md)\n[y](../a/c/gone.md#part)\n[ref]: nowhere.h\n")
        self.assertEqual(len(found), 3)
        self.assertIn("pkg/README.md:1:", found[0])

    def test_links_left_alone(self):
        self.assertEqual(
            self.run_on(
                "[w](https://example.com/x.md) [a](#anchor) [m](mailto:a@b.c) `[x](inline.md)`\n"
            ),
            [],
        )

    def test_backticked_paths(self):
        self.assertEqual(self.run_on("`a/b.h` `a/c/` `a/c/d.md` `x.txt`\n"), [])
        found = self.run_on("`a/missing.h` `gone/`\n")
        self.assertEqual(len(found), 2)

    def test_backticks_left_alone(self):
        self.assertEqual(
            self.run_on(
                "`//a:b` `-c/d.h` `$X/y.h` `/tmp/z.h` `~/x.md` `http://x/y.md` `origin/main` "
                "`layouts/*.json` `scores/<name>.json` `a b/c.h` `x/y.h:12` `constraint-set/1`\n"
            ),
            [],
        )

    def test_fenced_code_is_skipped(self):
        self.assertEqual(self.run_on("```\n`gone/x.h` [y](gone.md)\n```\n"), [])

    def test_documents(self):
        with tempfile.TemporaryDirectory() as root:
            make(root, {"README.md": "", "pkg/README.md": "", "pkg/sub/README.md": ""})
            self.assertEqual(links.documents(root), ["README.md", "pkg/README.md"])


if __name__ == "__main__":
    unittest.main()
