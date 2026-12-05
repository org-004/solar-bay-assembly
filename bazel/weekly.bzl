"""weekly: whether this build is the weekly (or by-hand) run of every test.

A change to layout/ reruns every test that links the checker, so the tests a
push runs check each behaviour once, on the layouts and bays that show it, and
the exhaustive repeats (more layouts, more bays, the whole of a long plan) run
in targets tagged "manual" on a push, which `bazel test //...` leaves out.

The repository @sba_weekly holds weekly.bzl with WEEKLY = True when

  - GITHUB_EVENT_NAME is "schedule" or "workflow_dispatch": CI's weekly run
    (cron "0 3 * * 0") and a run started by hand (.github/workflows/ci.yml,
    whose step is `bazel test --config=opt $RERUN //...`); or
  - SBA_WEEKLY is set and not "0": by hand on any machine,
      SBA_WEEKLY=1 bazel test --config=opt //...

and False otherwise (a push, a pull request, tools/check.sh). Either way the
weekly targets can be named on the command line, e.g.
  bazel test --config=opt //layout:scorecard_weekly_test

WEEKLY_TAGS is the tags a weekly-only target takes: "weekly" in the weekly
run, "manual" and "weekly" otherwise. "weekly" marks the target as such in
either run (bazel/check_reports.bzl, no_weekly_report_on_push, run 225).
"""

def _weekly_repo_impl(rctx):
    event = rctx.getenv("GITHUB_EVENT_NAME", "") or ""
    forced = rctx.getenv("SBA_WEEKLY", "") or ""
    weekly = (forced != "" and forced != "0") or event in ("schedule", "workflow_dispatch")
    rctx.file("BUILD.bazel", "")
    rctx.file("weekly.bzl", "\n".join([
        "# Made by //bazel:weekly.bzl from GITHUB_EVENT_NAME=%r, SBA_WEEKLY=%r." % (event, forced),
        "WEEKLY = %s" % weekly,
        "WEEKLY_TAGS = %s" % (["weekly"] if weekly else ["manual", "weekly"]),
        "",
    ]))

weekly_repo = repository_rule(
    implementation = _weekly_repo_impl,
    environ = ["GITHUB_EVENT_NAME", "SBA_WEEKLY"],
    local = True,
)
