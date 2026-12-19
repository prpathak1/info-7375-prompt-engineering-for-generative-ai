"""plan_check.py: the executability check for PLAN.md (PLAN §2, D-3 + amendment A2). Standard library only.

  python -I plan_check.py            check PLAN.md in this folder; print the order; exit 1 on any failure

It reads the graph and typed inputs ONLY from PLAN.md section 3 (3a edges, 3b typed inputs), plus the Outputs column of
the section 1 step table. Input types: file:<path> (must exist), step:<Sn>:<artifact> (Sn must be an ancestor and its
section 1 outputs must name the artifact), ext:<kind> (kind in EXT_KINDS).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXT_KINDS = {"network-board-get", "network-posting-get", "human"}


class PlanError(ValueError):
    pass


class CycleError(PlanError):
    pass


def topo_order(nodes, edges):
    nodes = list(nodes)
    known = set(nodes)
    for a, b in edges:
        if a not in known or b not in known:
            raise PlanError(f"edge {a}->{b} names an unknown step (known: {sorted(known)})")
    indeg = {n: 0 for n in nodes}
    out = {n: [] for n in nodes}
    for a, b in edges:
        out[a].append(b)
        indeg[b] += 1
    ready = sorted(n for n in nodes if indeg[n] == 0)
    order = []
    while ready:
        n = ready.pop(0)
        order.append(n)
        for m in sorted(out[n]):
            indeg[m] -= 1
            if indeg[m] == 0:
                ready.append(m)
        ready.sort()
    if len(order) != len(nodes):
        raise CycleError(f"cycle among {sorted(set(nodes) - set(order))}")
    return order


def ancestors(step, edges):
    preds = {}
    for a, b in edges:
        preds.setdefault(b, set()).add(a)
    seen, stack = set(), [step]
    while stack:
        for p in preds.get(stack.pop(), ()):
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def check(nodes, edges, inputs, outputs, root):
    order = topo_order(nodes, edges)
    for step, inp in inputs:
        if step not in nodes:
            raise PlanError(f"input for unknown step {step}")
        kind, _, rest = inp.partition(":")
        if kind == "file":
            if not (Path(root) / rest).exists():
                raise PlanError(f"{step}: file input {rest} does not exist")
        elif kind == "step":
            src, _, artifact = rest.partition(":")
            if src not in ancestors(step, edges):
                raise PlanError(f"{step}: {src} is not an ancestor, so {artifact} cannot be its input")
            if artifact not in outputs.get(src, ""):
                raise PlanError(f"{step}: {src} does not list {artifact} among its outputs")
        elif kind == "ext":
            if rest not in EXT_KINDS:
                raise PlanError(f"{step}: unknown external input kind {rest!r}")
        else:
            raise PlanError(f"{step}: untyped input {inp!r}")
    return order


def _section(text, num):
    m = re.search(rf"^## {num}\..*?(?=^## \d+\.|\Z)", text, re.M | re.S)
    if not m:
        raise PlanError(f"PLAN.md has no section {num}")
    return m.group(0)


def _rows(block):
    for line in block.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*-", line):
            yield [c.strip() for c in line.strip().strip("|").split("|")]


def parse_plan(text):
    s1, s3 = _section(text, 1), _section(text, 3)
    outputs = {r[0]: r[2] for r in _rows(s1) if re.fullmatch(r"S\d+", r[0])}
    nodes = list(outputs)
    edges, inputs = [], []
    for r in _rows(s3):
        m = re.fullmatch(r"(S\d+)→(S\d+)", r[0])
        if m:
            edges.append((m.group(1), m.group(2)))
        elif re.fullmatch(r"S\d+", r[0]) and len(r) >= 2:
            inputs.append((r[0], r[1].strip("`")))
    return nodes, edges, inputs, outputs


def check_plan_file(path, root):
    nodes, edges, inputs, outputs = parse_plan(Path(path).read_text(encoding="utf-8"))
    return check(nodes, edges, inputs, outputs, root)


def main(argv=None):
    try:
        order = check_plan_file(HERE / "PLAN.md", HERE)
    except PlanError as e:
        print(f"plan_check: FAIL {type(e).__name__}: {e}")
        return 1
    print("plan_check: OK order=" + " -> ".join(order))
    return 0


if __name__ == "__main__":
    sys.exit(main())
