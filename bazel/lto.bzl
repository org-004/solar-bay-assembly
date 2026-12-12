"""lto: MuJoCo's link-time optimisation for the programs that run for hours (task 485).

mujoco_lto_binary(name, ...) takes cc_binary's attributes and makes two targets:
  NAME_nolto  the cc_binary as it always was: what //... (tools/check.sh, CI's
              bazel test //...) and the tests build.
  NAME        the same program built in a configuration of its own
              (_mujoco_lto): MuJoCo's files compiled with -flto (GCC's
              intermediate code only) and the program linked with -flto=auto -O3,
              so MuJoCo is compiled again at the link as one program and
              inlined across its files. Tagged manual: //... leaves it out;
              build or run it by name. Its executable, runfiles and env are
              NAME_nolto's, so `bazel run` and bazel-bin/<pkg>/NAME work as before.

Why a configuration and not a flag in .bazelrc: GCC (13 and 14) runs LTO at
every link that meets an object holding intermediate code, -flto given or not,
and -fno-lto at the link cannot be undone by a later -flto. So MuJoCo's
objects with intermediate code must reach only the links that want LTO; every
other target keeps the objects it had. This repository's own files are
compiled as before (no -flto) in either configuration, so their code is the
same: only MuJoCo is optimised across files (LTO of our own code moves plans
and check reports). The first build of NAME compiles its dependencies again in
its own output directory; an LTO link costs tens of CPU seconds.

A copy of a sweep run for hours (a variant binary of one's own) gets the
saving by being declared with mujoco_lto_binary instead of cc_binary. lld
cannot read GCC's intermediate code (the link passes and nothing is
optimised): keep bfd (slots) or gold (CI).
"""

load("@rules_cc//cc:cc_binary.bzl", "cc_binary")

MUJOCO_LTO_COPT = "^external/mujoco.*@-flto"
MUJOCO_LTO_LINKOPTS = ["-flto=auto", "-O3"]

def _mujoco_lto_impl(settings, attr):
    _ignore = attr  # buildifier: disable=unused-variable
    return {
        "//command_line_option:per_file_copt": settings["//command_line_option:per_file_copt"] + [MUJOCO_LTO_COPT],
        "//command_line_option:linkopt": settings["//command_line_option:linkopt"] + MUJOCO_LTO_LINKOPTS,
    }

_mujoco_lto = transition(
    implementation = _mujoco_lto_impl,
    inputs = ["//command_line_option:per_file_copt", "//command_line_option:linkopt"],
    outputs = ["//command_line_option:per_file_copt", "//command_line_option:linkopt"],
)

def _lto_binary_impl(ctx):
    dep = ctx.attr.binary[0]
    src = dep[DefaultInfo].files_to_run.executable
    out = ctx.actions.declare_file(ctx.label.name)
    ctx.actions.run_shell(
        inputs = [src],
        outputs = [out],
        command = 'cp "$1" "$2" && chmod +x "$2"',
        arguments = [src.path, out.path],
        mnemonic = "CopyLtoBinary",
        progress_message = "Copying %{output}",
    )
    runfiles = ctx.runfiles(files = [out]).merge(dep[DefaultInfo].default_runfiles)
    providers = [DefaultInfo(executable = out, files = depset([out]), runfiles = runfiles)]
    if RunEnvironmentInfo in dep:
        providers.append(dep[RunEnvironmentInfo])
    return providers

_lto_binary = rule(
    implementation = _lto_binary_impl,
    executable = True,
    attrs = {
        "binary": attr.label(cfg = _mujoco_lto, executable = True, mandatory = True),
    },
)

def mujoco_lto_binary(name, tags = [], visibility = None, **kwargs):
    cc_binary(
        name = name + "_nolto",
        tags = tags,
        visibility = visibility,
        **kwargs,
    )
    _lto_binary(
        name = name,
        binary = ":" + name + "_nolto",
        tags = tags + ["manual"],
        visibility = visibility,
    )
