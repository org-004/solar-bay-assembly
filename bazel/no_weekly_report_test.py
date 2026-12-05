"""Fails when a target a push builds depends on a weekly-only checker report.

The argument is a genquery's output (bazel/check_reports.bzl,
no_weekly_report_on_push): the check_report rules tagged "weekly" that the
package's per-push targets reach. It must be empty.
"""

import sys


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        reached = [line.strip() for line in f if line.strip()]
    if reached:
        print("targets a push builds take weekly-only checker reports:")
        for label in reached:
            print("  " + label)
        print("take them out of the per-push targets' data (bazel/check_reports.bzl)")
        return 1
    print("no per-push target takes a weekly-only report")
    return 0


if __name__ == "__main__":
    sys.exit(main())
