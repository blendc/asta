"""export — Export graphs to Mermaid and Graphviz DOT formats.

Supports:
- Mermaid flowchart (for README / GitHub rendering)
- Graphviz DOT (for advanced visualization)
- Plain text tree view
"""



from __future__ import annotations



from asta.graph.import_graph import ImportGraph

from asta.graph.call_graph import CallGraph





def import_graph_to_mermaid(graph: ImportGraph, title: str = "Import Graph") -> str:

    """Export an import graph as a Mermaid flowchart.

    Args:
        graph: ImportGraph to export.
        title: Title for the diagram.

    Returns:
        Mermaid markdown string.
    """

    lines = [

        f"---",

        f"title: {title}",

        f"---",

        "flowchart LR",

    ]



                  

    seen_edges: set[tuple[str, str]] = set()

    for edge in graph.edges:

        key = (edge.source, edge.target)

        if key not in seen_edges and edge.source != edge.target:

            seen_edges.add(key)

                                        

            src = _sanitize_mermaid(edge.source)

            tgt = _sanitize_mermaid(edge.target)

            label = ", ".join(edge.names[:3])

            if len(edge.names) > 3:

                label += ", ..."

            if label:

                lines.append(f"    {src} -->|{label}| {tgt}")

            else:

                lines.append(f"    {src} --> {tgt}")



    return "\n".join(lines)





def call_graph_to_mermaid(graph: CallGraph, title: str = "Call Graph") -> str:

    """Export a call graph as a Mermaid flowchart.

    Args:
        graph: CallGraph to export.
        title: Title for the diagram.

    Returns:
        Mermaid markdown string.
    """

    lines = [

        f"---",

        f"title: {title}",

        f"---",

        "flowchart TD",

    ]



    seen_edges: set[tuple[str, str]] = set()

    for edge in graph.edges:

        key = (edge.caller, edge.callee)

        if key not in seen_edges and edge.caller != edge.callee:

            seen_edges.add(key)

            src = _sanitize_mermaid(edge.caller)

            tgt = _sanitize_mermaid(edge.callee)

            lines.append(f"    {src} --> {tgt}")



    return "\n".join(lines)





def import_graph_to_dot(graph: ImportGraph, title: str = "Import Graph") -> str:

    """Export an import graph as Graphviz DOT.

    Args:
        graph: ImportGraph to export.
        title: Title for the diagram.

    Returns:
        DOT format string.
    """

    lines = [

        f'digraph "{title}" { ',

        "    rankdir=LR;",

        '    node [shape=box, style="rounded,filled", fillcolor="#E8F4FD", fontname="Arial"];',

        '    edge [color="#666666"];',

        "",

    ]



    seen_edges: set[tuple[str, str]] = set()

    for edge in graph.edges:

        key = (edge.source, edge.target)

        if key not in seen_edges and edge.source != edge.target:

            seen_edges.add(key)

            label = ", ".join(edge.names[:3])

            src = f'"{edge.source}"'

            tgt = f'"{edge.target}"'

            if label:

                lines.append(f'    {src} -> {tgt} [label="{label}"];')

            else:

                lines.append(f"    {src} -> {tgt};")



    lines.append("}")

    return "\n".join(lines)





def call_graph_to_dot(graph: CallGraph, title: str = "Call Graph") -> str:

    """Export a call graph as Graphviz DOT."""

    lines = [

        f'digraph "{title}" { ',

        "    rankdir=TD;",

        '    node [shape=ellipse, style="filled", fillcolor="#FFF3E0", fontname="Arial"];',

        '    edge [color="#666666"];',

        "",

    ]



    seen_edges: set[tuple[str, str]] = set()

    for edge in graph.edges:

        key = (edge.caller, edge.callee)

        if key not in seen_edges and edge.caller != edge.callee:

            seen_edges.add(key)

            src = f'"{edge.caller}"'

            tgt = f'"{edge.callee}"'

            lines.append(f"    {src} -> {tgt};")



    lines.append("}")

    return "\n".join(lines)





def import_graph_to_tree(graph: ImportGraph) -> str:

    """Export an import graph as a plain text tree.

    Example output:
        mymodule
        ├── imports os
        ├── imports sys
        └── imports pathlib
    """

    lines = []

    modules = sorted(graph.modules)



    for module in modules:

        imports = graph.get_imports(module)

        if not imports:

            continue



        lines.append(module)

        for i, edge in enumerate(imports):

            is_last = i == len(imports) - 1

            prefix = "└── " if is_last else "├── "

            names_str = f" ({', '.join(edge.names)})" if edge.names else ""

            lines.append(f"  {prefix}imports {edge.target}{names_str}")

        lines.append("")



    return "\n".join(lines)





def _sanitize_mermaid(name: str) -> str:

    """Sanitize a name for use as a Mermaid node ID."""

    return name.replace(".", "_").replace("-", "_").replace("<", "").replace(">", "")

