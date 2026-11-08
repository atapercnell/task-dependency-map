import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re


TASK_NAME = re.compile(r"[A-Za-z0-9_-]+")


def read_graph(path):
    graph = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(graph, dict) or not graph:
        raise ValueError("expected a nonempty object mapping tasks to dependencies")
    for task, dependencies in graph.items():
        if not TASK_NAME.fullmatch(task):
            raise ValueError(f"invalid task name {task!r}")
        if not isinstance(dependencies, list) or any(
            not isinstance(dependency, str) or dependency not in graph
            for dependency in dependencies
        ):
            raise ValueError(f"{task} needs a list of known task names")
    return graph


def batches(graph):
    sorter = TopologicalSorter(graph)
    sorter.prepare()
    plan = []
    while sorter.is_active():
        ready = sorted(sorter.get_ready())
        plan.append(ready)
        sorter.done(*ready)
    return plan


def mermaid(graph):
    identifiers = {task: f"t{index}" for index, task in enumerate(sorted(graph))}
    lines = ["flowchart LR"]
    for task, identifier in identifiers.items():
        lines.append(f'    {identifier}["{task}"]')
        for dependency in sorted(set(graph[task])):
            lines.append(f"    {identifiers[dependency]} --> {identifier}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Plan tasks from a JSON dependency graph.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--mermaid", action="store_true")
    args = parser.parse_args()

    try:
        graph = read_graph(args.file)
        plan = batches(graph)
    except CycleError as error:
        parser.exit(1, "Dependency cycle: " + " -> ".join(error.args[1]) + "\n")
    except (ValueError, OSError, UnicodeError) as error:
        parser.exit(1, f"{error}\n")

    print(mermaid(graph) if args.mermaid else json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
