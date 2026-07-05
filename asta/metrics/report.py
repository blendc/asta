"""report — Aggregate metrics report generator.

Combines all metrics (size, complexity) into a unified report.
Supports text, JSON, and Markdown output formats.
"""



from __future__ import annotations



import json

from pathlib import Path



from asta.core import parse_file, collect_python_files

from asta.metrics.complexity import FindComplexity

from asta.metrics.size import SizeMetrics, analyze_size





def generate_report(

    path: str | Path,

    format: str = "text",

) -> str:

    """Generate a metrics report for a file or directory.

    Args:
        path: File or directory to analyze.
        format: Output format — 'text', 'json', or 'markdown'.

    Returns:
        Formatted report string.
    """

    files = collect_python_files(path)

    total_metrics = SizeMetrics()

    all_complexity: list[dict] = []



    for filepath in files:

        try:

            tree, source_lines = parse_file(filepath)

        except (SyntaxError, UnicodeDecodeError):

            continue



                      

        file_metrics = analyze_size(tree, source_lines)

        total_metrics.merge(file_metrics)



                    

        complexity_visitor = FindComplexity(str(filepath), source_lines)

        complexity_visitor.visit(tree)

        for result in complexity_visitor.results:

            all_complexity.append({

                "file": str(filepath),

                "function": result.qualified_name,

                "line": result.line,

                "complexity": result.complexity,

                "grade": result.grade,

            })



                                                   

    all_complexity.sort(key=lambda x: x["complexity"], reverse=True)



    if format == "json":

        return _format_json(total_metrics, all_complexity)

    elif format == "markdown":

        return _format_markdown(total_metrics, all_complexity)

    else:

        return _format_text(total_metrics, all_complexity)





def _format_text(metrics: SizeMetrics, complexity: list[dict]) -> str:

    """Format report as plain text."""

    lines = [

        "═" * 50,

        "  ASTA METRICS REPORT",

        "═" * 50,

        "",

        "  📁 Files & Lines",

        f"    Files:          {metrics.files:,}",

        f"    Total lines:    {metrics.lines:,}",

        f"    Code lines:     {metrics.code_lines:,}",

        f"    Blank lines:    {metrics.blank_lines:,}",

        f"    Comment lines:  {metrics.comment_lines:,}",

        "",

        "  🔧 Structure",

        f"    Functions:      {metrics.functions:,}",

        f"    Methods:        {metrics.methods:,}",

        f"    Classes:        {metrics.classes:,}",

        f"    Imports:        {metrics.imports:,}",

        "",

        "  📊 Insights",

        f"    Avg args/func:  {metrics.avg_args}",

        f"    Async %:        {metrics.async_pct}%",

        f"    Decorators:     {metrics.decorators:,}",

        f"    Dataclasses:    {metrics.dataclasses:,}",

        f"    Enums:          {metrics.enums:,}",

        f"    Longest func:   {metrics.longest_function} ({metrics.max_function_lines} lines)",

        "",

    ]



    if complexity:

        lines.append("  🧮 Top 10 Most Complex Functions")

        for item in complexity[:10]:

            grade = item["grade"]

            lines.append(

                f"    [{grade}] {item['function']} — "

                f"complexity {item['complexity']} "

                f"({Path(item['file']).name}:{item['line']})"

            )



    lines.append("")

    lines.append("═" * 50)

    return "\n".join(lines)





def _format_json(metrics: SizeMetrics, complexity: list[dict]) -> str:

    """Format report as JSON."""

    data = {

        "summary": {

            "files": metrics.files,

            "lines": metrics.lines,

            "code_lines": metrics.code_lines,

            "blank_lines": metrics.blank_lines,

            "comment_lines": metrics.comment_lines,

            "functions": metrics.functions,

            "methods": metrics.methods,

            "classes": metrics.classes,

            "imports": metrics.imports,

            "avg_args": metrics.avg_args,

            "async_pct": metrics.async_pct,

            "decorators": metrics.decorators,

            "dataclasses": metrics.dataclasses,

            "enums": metrics.enums,

            "longest_function": metrics.longest_function,

            "max_function_lines": metrics.max_function_lines,

        },

        "complexity": complexity,

    }

    return json.dumps(data, indent=2)





def _format_markdown(metrics: SizeMetrics, complexity: list[dict]) -> str:

    """Format report as Markdown."""

    lines = [

        "# 📊 Asta Metrics Report",

        "",

        "## Files & Lines",

        "",

        "| Metric | Value |",

        "|--------|-------|",

        f"| Files | {metrics.files:,} |",

        f"| Total Lines | {metrics.lines:,} |",

        f"| Code Lines | {metrics.code_lines:,} |",

        f"| Blank Lines | {metrics.blank_lines:,} |",

        f"| Comment Lines | {metrics.comment_lines:,} |",

        "",

        "## Structure",

        "",

        "| Metric | Value |",

        "|--------|-------|",

        f"| Functions | {metrics.functions:,} |",

        f"| Methods | {metrics.methods:,} |",

        f"| Classes | {metrics.classes:,} |",

        f"| Imports | {metrics.imports:,} |",

        f"| Avg Args/Func | {metrics.avg_args} |",

        f"| Async % | {metrics.async_pct}% |",

        f"| Decorators | {metrics.decorators:,} |",

        f"| Dataclasses | {metrics.dataclasses:,} |",

        f"| Enums | {metrics.enums:,} |",

        f"| Longest Function | `{metrics.longest_function}` ({metrics.max_function_lines} lines) |",

        "",

    ]



    if complexity:

        lines.extend([

            "## Top Complex Functions",

            "",

            "| Grade | Function | Complexity | Location |",

            "|-------|----------|------------|----------|",

        ])

        for item in complexity[:15]:

            lines.append(

                f"| {item['grade']} | `{item['function']}` | "

                f"{item['complexity']} | "

                f"`{Path(item['file']).name}:{item['line']}` |"

            )



    return "\n".join(lines)

