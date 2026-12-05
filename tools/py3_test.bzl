"""py3_test: a test that runs one Python file with the machine's python3.

The repository has no Python rules (MODULE.bazel loads none) and takes no outside
library; tools/ is run with python3. This rule wraps such a script as a test the
suite runs: a launcher that execs `python3 -B <main>` in the runfiles tree, with
the srcs beside it and the data it reads. The test passes when the script exits 0.
"""

def _py3_test_impl(ctx):
    launcher = ctx.actions.declare_file(ctx.label.name + ".sh")
    ctx.actions.write(
        output = launcher,
        content = "#!/bin/sh\nexec python3 -B \"%s\" \"$@\"\n" % ctx.file.main.short_path,
        is_executable = True,
    )
    files = [ctx.file.main] + ctx.files.srcs + ctx.files.data
    return [DefaultInfo(executable = launcher, runfiles = ctx.runfiles(files = files))]

py3_test = rule(
    implementation = _py3_test_impl,
    test = True,
    doc = "Runs main with python3 in the runfiles tree; passes on exit 0.",
    attrs = {
        "main": attr.label(allow_single_file = [".py"], mandatory = True),
        "srcs": attr.label_list(allow_files = [".py", ".json"]),
        "data": attr.label_list(allow_files = True),
    },
)
