"""cc_test_of: a cc_test whose shared attributes come as one dict.

BUILD files may not pass **kwargs, so the targets that a run splits into a
per-push test and its weekly twin (run 177; bazel/weekly.bzl) name the
attributes they share once, as a dict, and pass it here as `common`; the
attributes given by name are added to it (and win over it).
"""

load("@rules_cc//cc:cc_test.bzl", "cc_test")

def cc_test_of(name, common, **kwargs):
    cc_test(name = name, **(common | kwargs))
