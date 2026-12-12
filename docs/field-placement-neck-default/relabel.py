# Task 464: relabel a neck-first sweep record printed before the near cradle's names followed the neck
# (bay_figures.h NearName/FarName, placement_sweep.cc PrintBay and the "tyres" line): a pure swap of labels.
import re, sys


def relabel(text):
    out, modules = [], None
    for l in text.split("\n"):
        if l.startswith("bay: "):
            modules = int(l.split()[1])
            l = l.replace("(plain end) / ", "(@@ end) / ").replace(
                "(neck end); statics", "(plain end); statics"
            )
            l = l.replace("(@@ end)", "(neck end)")
            head, _, stat = l.partition("statics: ")
            stat = stat.replace("hold_3", "@@").replace("hold_7", "hold_3").replace("@@", "hold_7")
            l = head + "statics: " + stat
        elif l.startswith("tyres ") and modules == 8:
            l = l.replace("bay 9 modules", "bay 8 modules")
        else:
            l = re.sub(r"\b([XZ])([37])\b", lambda m: m[1] + ("7" if m[2] == "3" else "3"), l)
            l = l.replace("the cradle at hold_3)", "the cradle at hold_7)")
        out.append(l)
    return "\n".join(out)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        t = open(p).read()
        open(p, "w").write(relabel(t))
