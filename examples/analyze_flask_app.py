"""analyze_flask_app.py — Programmatic analysis of a Flask application.

Demonstrates importing asta's visitors to inspect routes, imports,
decorators, and functions.
"""



from __future__ import annotations



from pathlib import Path



from asta import parse_file, run_visitors

from asta.visitors.find_classes import FindClasses

from asta.visitors.find_decorators import FindDecorators

from asta.visitors.find_imports import FindImports

from asta.visitors.find_routes import FindRoutes





def main():

    sample_file = Path(__file__).parent / "sample_code" / "flask_app.py"

    if not sample_file.exists():

        print(f"Error: Sample file {sample_file} not found.")

        return



    print(f"Analyzing {sample_file} programmatically...")

    print("-" * 60)



                      

    tree, source_lines = parse_file(sample_file)



                        

    visitors = [

        FindImports(str(sample_file), source_lines),

        FindClasses(str(sample_file), source_lines),

        FindDecorators(str(sample_file), source_lines),

        FindRoutes(str(sample_file), source_lines),

    ]



                     

    run_visitors(tree, visitors)



                        

                   

    print("\n[Imports]")

    for match in visitors[0].matches:

        print(f"  Line {match.line}: {match.message}")



                   

    print("\n[Classes]")

    for match in visitors[1].matches:

        print(f"  Line {match.line}: {match.message}")

        if "fields" in match.metadata:

            for f in match.metadata["fields"]:

                print(f"    - Field: {f['name']} ({f['annotation']})")



                           

    print("\n[Decorators]")

    for match in visitors[2].matches:

        print(f"  Line {match.line}: {match.message}")



                            

    print("\n[Endpoints/Routes]")

    for match in visitors[3].matches:

        print(

            f"  Handler: {match.name}() "

            f"-> [{match.metadata.get('framework')}] "

            f"{match.metadata.get('method')} {match.metadata.get('path')}"

        )





if __name__ == "__main__":

    main()

