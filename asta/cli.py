"""Command Line Interface for asta.

Provides commands for scanning code, security audits, metrics reports,
generating dependency graphs, and running AST refactorings.
"""



from __future__ import annotations



import ast

import json

import sys

from pathlib import Path

from typing import Any



import click

from rich.console import Console

from rich.panel import Panel

from rich.table import Table



from asta.core import (

    Match,

    parse_file,

    run_visitors,

    collect_python_files,

)

from asta.visitors import get_all_visitors

from asta.security import get_all_security_rules

from asta.metrics.report import generate_report

from asta.patterns import get_all_patterns

from asta.transforms import get_all_transforms

from asta.graph.import_graph import build_import_graph

from asta.graph.call_graph import build_call_graph

from asta.graph.export import (

    import_graph_to_mermaid,

    import_graph_to_dot,

    import_graph_to_tree,

    call_graph_to_mermaid,

    call_graph_to_dot,

)



import io



                                                                              

for stream in (sys.stdout, sys.stderr):

    if stream:

        try:

            stream.reconfigure(encoding="utf-8")

        except (AttributeError, io.UnsupportedOperation):

            pass



console = Console()





@click.group()

@click.version_option(version="0.1.0")

def main():

    """asta — AST Pattern Cookbook CLI."""

    pass





@main.command()

@click.argument("path", type=click.Path(exists=True, file_okay=True, dir_okay=True))

@click.option(

    "--visitor",

    "-v",

    "visitor_names",

    multiple=True,

    help="Specific visitors to run (run all by default).",

)

@click.option(

    "--list-visitors",

    is_flag=True,

    help="List all available visitors and exit.",

)

def scan(path: str, visitor_names: tuple[str, ...], list_visitors: bool):

    """Scan Python files using AST visitors."""

    all_visitor_classes = get_all_visitors()



    if list_visitors:

        table = Table(title="Available Visitors")

        table.add_column("Name", style="cyan")

        table.add_column("Description", style="green")

        for cls in all_visitor_classes:

            table.add_row(cls.name, cls.description)

        console.print(table)

        return



                                  

    if visitor_names:

        visitor_classes = [

            cls for cls in all_visitor_classes if cls.name in visitor_names

        ]

        if not visitor_classes:

            console.print(

                f"[bold red]Error:[/] None of the specified visitors {visitor_names} were found."

            )

            sys.exit(1)

    else:

        visitor_classes = all_visitor_classes



    files = collect_python_files(path)

    if not files:

        console.print(f"[bold yellow]Warning:[/] No Python files found in {path}")

        return



    all_matches: list[Match] = []

    with console.status("[bold green]Scanning files..."):

        for filepath in files:

            try:

                tree, source_lines = parse_file(filepath)

                                      

                instances = [cls(str(filepath), source_lines) for cls in visitor_classes]

                matches = run_visitors(tree, instances)

                all_matches.extend(matches)

            except SyntaxError as e:

                console.print(f"[bold red]Syntax Error in {filepath}:[/] {e}")

            except Exception as e:

                console.print(f"[bold red]Error reading {filepath}:[/] {e}")



    _print_matches_table(all_matches, "Scan Findings")





@main.command()

@click.argument("path", type=click.Path(exists=True, file_okay=True, dir_okay=True))

@click.option(

    "--severity",

    "-s",

    type=click.Choice(["info", "warning", "error"]),

    default="info",

    help="Minimum severity level to report.",

)

def security(path: str, severity: str):

    """Run security analysis rules."""

    rules = get_all_security_rules()

    files = collect_python_files(path)



    all_matches: list[Match] = []

    severity_order = {"info": 0, "warning": 1, "error": 2}

    min_sev = severity_order.get(severity, 0)



    with console.status("[bold red]Running security scan..."):

        for filepath in files:

            try:

                tree, source_lines = parse_file(filepath)

                instances = [cls(str(filepath), source_lines) for cls in rules]

                matches = run_visitors(tree, instances)

                filtered = [

                    m for m in matches if severity_order.get(m.severity, 0) >= min_sev

                ]

                all_matches.extend(filtered)

            except SyntaxError as e:

                console.print(f"[bold red]Syntax Error in {filepath}:[/] {e}")

            except Exception as e:

                console.print(f"[bold red]Error reading {filepath}:[/] {e}")



    _print_matches_table(all_matches, "Security Audit Findings")

    

                                      

    errors = [m for m in all_matches if m.severity == "error"]

    if errors:

        sys.exit(1)





@main.command()

@click.argument("path", type=click.Path(exists=True, file_okay=True, dir_okay=True))

def patterns(path: str):

    """Detect design patterns in Python code."""

    pattern_visitors = get_all_patterns()

    files = collect_python_files(path)



    all_matches: list[Match] = []

    with console.status("[bold cyan]Analyzing design patterns..."):

        for filepath in files:

            try:

                tree, source_lines = parse_file(filepath)

                instances = [cls(str(filepath), source_lines) for cls in pattern_visitors]

                matches = run_visitors(tree, instances)

                all_matches.extend(matches)

            except SyntaxError as e:

                console.print(f"[bold red]Syntax Error in {filepath}:[/] {e}")

            except Exception as e:

                console.print(f"[bold red]Error reading {filepath}:[/] {e}")



    _print_matches_table(all_matches, "Design Pattern Detections")





@main.command()

@click.argument("path", type=click.Path(exists=True, file_okay=True, dir_okay=True))

@click.option(

    "--format",

    "-f",

    type=click.Choice(["text", "json", "markdown"]),

    default="text",

    help="Report output format.",

)

@click.option(

    "--output",

    "-o",

    type=click.Path(writable=True),

    help="Save report to a file instead of printing to stdout.",

)

def metrics(path: str, format: str, output: str | None):

    """Generate codebase size and complexity metrics."""

    with console.status("[bold blue]Calculating codebase metrics..."):

        report = generate_report(path, format)



    if output:

        Path(output).write_text(report, encoding="utf-8")

        console.print(f"[bold green]Report written to {output}[/]")

    else:

        if format == "json":

            console.print_json(report)

        else:

            console.print(report)





@main.command()

@click.argument("path", type=click.Path(exists=True, file_okay=True, dir_okay=True))

@click.option(

    "--type",

    "-t",

    "graph_type",

    type=click.Choice(["import", "call"]),

    default="import",

    help="Type of graph to generate.",

)

@click.option(

    "--format",

    "-f",

    type=click.Choice(["mermaid", "dot", "tree"]),

    default="mermaid",

    help="Graph output format.",

)

@click.option(

    "--output",

    "-o",

    type=click.Path(writable=True),

    help="Save graph to a file.",

)

def graph(path: str, graph_type: str, format: str, output: str | None):

    """Generate dependency or function call graphs."""

    path_obj = Path(path)

    

    if graph_type == "import":

        with console.status("[bold magenta]Building import graph..."):

            import_g = build_import_graph(path)

            

        if format == "mermaid":

            result = import_graph_to_mermaid(import_g, f"Import Graph for {path_obj.name}")

        elif format == "dot":

            result = import_graph_to_dot(import_g, f"Import Graph for {path_obj.name}")

        else:

            result = import_graph_to_tree(import_g)

    else:

        if path_obj.is_dir():

            console.print("[bold red]Error:[/] Call graphs can only be generated for a single file.")

            sys.exit(1)

            

        with console.status("[bold magenta]Building call graph..."):

            try:

                tree, _ = parse_file(path_obj)

                call_g = build_call_graph(tree)

            except Exception as e:

                console.print(f"[bold red]Error parsing call graph:[/] {e}")

                sys.exit(1)

                

        if format == "mermaid":

            result = call_graph_to_mermaid(call_g, f"Call Graph for {path_obj.name}")

        elif format == "dot":

            result = call_graph_to_dot(call_g, f"Call Graph for {path_obj.name}")

        else:

                                        

            lines = []

            for func in sorted(call_g.functions):

                calls = call_g.get_calls(func)

                if calls:

                    lines.append(func)

                    for i, edge in enumerate(calls):

                        is_last = i == len(calls) - 1

                        prefix = "└── " if is_last else "├── "

                        lines.append(f"  {prefix}calls {edge.callee} (line {edge.line})")

                    lines.append("")

            result = "\n".join(lines)



    if output:

        Path(output).write_text(result, encoding="utf-8")

        console.print(f"[bold green]Graph saved to {output}[/]")

    else:

        console.print(result)





@main.command()

@click.argument("transformer_name", type=str)

@click.argument("filepath", type=click.Path(exists=True, file_okay=True, dir_okay=False))

@click.option(

    "--output",

    "-o",

    type=click.Path(writable=True),

    help="Write transformed code to this file instead of in-place.",

)

@click.option(

    "--arg",

    "-a",

    "args",

    multiple=True,

    help="Positional arguments for the transformer initialization.",

)

def transform(transformer_name: str, filepath: str, output: str | None, args: tuple[str, ...]):

    """Apply AST transformations to a Python file."""

    all_transforms = get_all_transforms()

    transformer_cls = next((t for t in all_transforms if t.name == transformer_name), None)



    if not transformer_cls:

        console.print(f"[bold red]Error:[/] Transformer '{transformer_name}' not found.")

        console.print("Available transformers:")

        for t in all_transforms:

            console.print(f"  - {t.name}: {t.description}")

        sys.exit(1)



    try:

        tree, _ = parse_file(filepath)

    except Exception as e:

        console.print(f"[bold red]Error parsing file:[/] {e}")

        sys.exit(1)



                                                        

    try:

                                                                  

                                                          

        typed_args = []

        for arg in args:

            if arg.lower() == "true":

                typed_args.append(True)

            elif arg.lower() == "false":

                typed_args.append(False)

            elif arg.isdigit():

                typed_args.append(int(arg))

            else:

                typed_args.append(arg)



        transformer = transformer_cls(*typed_args)

    except Exception as e:

        console.print(f"[bold red]Error instantiating {transformer_name}:[/] {e}")

        sys.exit(1)



    with console.status(f"[bold yellow]Applying {transformer_name}..."):

        new_tree = transformer.run(tree)

        new_code = ast.unparse(new_tree)



                   

    if transformer.changes:

        table = Table(title=f"Changes Applied by {transformer_name}")

        table.add_column("Line", style="cyan")

        table.add_column("Node Type", style="magenta")

        table.add_column("Description", style="green")

        for change in transformer.changes:

            table.add_row(

                str(change["line"]),

                change["node_type"],

                change["description"],

            )

        console.print(table)

    else:

        console.print("[yellow]No changes were made.[/]")



    out_path = Path(output) if output else Path(filepath)

    out_path.write_text(new_code, encoding="utf-8")

    console.print(f"[bold green]Transformed file written to {out_path}[/]")





def _print_matches_table(matches: list[Match], title: str):

    """Helper to display findings in a pretty Rich table."""

    if not matches:

        console.print(f"[bold green]No findings for:[/] {title}")

        return



    table = Table(title=f"{title} ({len(matches)} matches)")

    table.add_column("File:Line", style="cyan")

    table.add_column("Severity", style="bold")

    table.add_column("Name", style="magenta")

    table.add_column("Finding", style="white")

    table.add_column("Snippet/Context", style="dim white")



    severity_styles = {

        "error": "red",

        "warning": "yellow",

        "info": "blue",

    }



    for match in matches:

        sev_style = severity_styles.get(match.severity, "white")

        table.add_row(

            f"{Path(match.file).name}:{match.line}",

            f"[{sev_style}]{match.severity.upper()}[/]",

            match.name,

            match.message,

            match.context.strip() if match.context else "",

        )



    console.print(table)





if __name__ == "__main__":

    main()

