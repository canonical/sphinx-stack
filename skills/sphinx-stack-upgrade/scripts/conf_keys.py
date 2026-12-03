#!/usr/bin/env python3
"""Compare a project's conf.py with Sphinx Stack versions, by key.

Usage:
  conf_keys.py OLD_STACK_CONF PROJECT_CONF NEW_STACK_CONF
  conf_keys.py --closest STACK_CLONE PROJECT_CONF

A positional diff of conf.py is noisy because the stack reorders and reflows
the file. This script compares top-level assignments instead, and one level
into dict literals (so html_context["feedback"] is its own key). Assignments
inside if/try blocks are included.

The first form reports five sets:
  PROJECT-ADDED    in the project, not in the old stack: customisations
  PROJECT-CHANGED  in both, with a different value: project-owned values
  NOT-ADOPTED      in the old stack and the new stack, missing from the
                   project: the stack recommends it and the project does not
                   have it. Either an earlier upgrade was skipped or the
                   project removed it on purpose. Ask which.
  NEW-IN-STACK     in the new stack only (not in the old stack, not in the
                   project): candidates to take
  DROPPED-BY-STACK in the old stack, not in the new one: candidates to drop
                   (verify each against the theme reference first)

The second form ranks every tag of a local stack clone by how closely its
docs/conf.py matches the project's (keys missing on either side, plus keys
with a different value). The lowest score is the stack version the project is
really on, which can differ from the version file: at tag 3.0 that file still
reads 2.0.

Keys defined by calls or loops, such as app.add_*() or setup(), are not seen.
"""

import ast
import subprocess
import sys


def collect(body, out):
    for node in body:
        if isinstance(node, ast.If):
            collect(node.body, out)
            collect(node.orelse, out)
        elif isinstance(node, ast.Try):
            collect(node.body, out)
            collect(node.orelse, out)
            collect(node.finalbody, out)
            for handler in node.handlers:
                collect(handler.body, out)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if not isinstance(target, ast.Name):
                    continue
                out[target.id] = ast.unparse(node.value) if node.value else ""
                if isinstance(node.value, ast.Dict):
                    for key, value in zip(node.value.keys, node.value.values):
                        if isinstance(key, ast.Constant):
                            out[f"{target.id}[{key.value!r}]"] = ast.unparse(value)
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            out[node.target.id] = ast.unparse(node.value)


def keys_from_text(text, name):
    out = {}
    collect(ast.parse(text, filename=name).body, out)
    return out


def keys(path):
    with open(path, encoding="utf-8") as fh:
        return keys_from_text(fh.read(), path)


def report_sets(old, project, new):
    return {
        "PROJECT-ADDED (not in old stack)": set(project) - set(old),
        "PROJECT-CHANGED (differs from old stack)": {
            k for k in project if k in old and project[k] != old[k]
        },
        "NOT-ADOPTED (in old and new stack, missing from project)": (
            set(old) & set(new)
        )
        - set(project),
        "NEW-IN-STACK (new stack only, not in project)": set(new)
        - set(old)
        - set(project),
        "DROPPED-BY-STACK (in old stack, not in new)": set(old) - set(new),
    }


def compare(old_path, project_path, new_path):
    old, project, new = (keys(p) for p in (old_path, project_path, new_path))
    for title, found in report_sets(old, project, new).items():
        print(f"{title}:")
        for key in sorted(found):
            print(f"  {key}")
        if not found:
            print("  (none)")
    return 0


def tags(clone):
    out = subprocess.run(
        ["git", "-C", clone, "tag", "--list"],
        check=True,
        capture_output=True,
        text=True,
    )
    return out.stdout.split()


def conf_at(clone, tag):
    """Return the tag's conf.py text. The pre-extension layout has it at the root."""
    for path in (f"{tag}:docs/conf.py", f"{tag}:conf.py"):
        out = subprocess.run(
            ["git", "-C", clone, "show", path], capture_output=True, text=True
        )
        if out.returncode == 0:
            return out.stdout
    return None


def closest(clone, project_path):
    project = keys(project_path)
    scores = []
    for tag in tags(clone):
        text = conf_at(clone, tag)
        if text is None:
            continue
        stack = keys_from_text(text, tag)
        missing = set(stack) ^ set(project)
        changed = {k for k in set(stack) & set(project) if stack[k] != project[k]}
        scores.append((len(missing) + len(changed), tag, len(missing), len(changed)))
    print("score  tag             keys only on one side  keys with different value")
    for score, tag, missing, changed in sorted(scores):
        print(f"{score:5}  {tag:<15} {missing:21}  {changed}")
    return 0


def main(argv):
    if len(argv) == 4 and argv[1] != "--closest":
        return compare(*argv[1:])
    if len(argv) == 4 and argv[1] == "--closest":
        return closest(argv[2], argv[3])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
