# Task Dependency Map

Turn a JSON dependency graph into ordered batches or a Mermaid diagram. The tool is useful for outlining a workflow, planning parallel work, and spotting a circular dependency before running tasks.

## Start with the example

Requires Python 3.9 or later.

    python3 plan.py example.json

The example produces four batches:

1. read_config
2. fetch_accounts and prepare_request
3. evaluate
4. write_report

Tasks in a batch can run in parallel once the previous batch finishes. Names within each batch are sorted for repeatable output.

## Draw the graph

    python3 plan.py example.json --mermaid

Paste the output into a Mermaid code block in a Markdown document. Arrows point from each prerequisite to the task that depends on it.

```mermaid
flowchart LR
    read_config --> fetch_accounts & prepare_request
    fetch_accounts & prepare_request --> evaluate
    evaluate --> write_report
```

## Define your own pipeline

Use a JSON object whose keys are task names. Each value is an array of prerequisite names. Tasks without prerequisites use an empty array. Task names can contain ASCII letters, digits, underscores, and hyphens.

The command exits with code 1 for unknown dependencies, malformed input, or cycles. A cycle error includes the chain of task names so you can locate the conflicting edges.
