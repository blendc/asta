"""generate_metrics.py — Programmatic codebase metrics generation.

Generates a metrics report (lines, classes, functions, complexity) and
prints it out.
"""



from __future__ import annotations



from pathlib import Path



from asta.metrics.report import generate_report





def main():

    sample_dir = Path(__file__).parent / "sample_code"

    if not sample_dir.exists():

        print(f"Error: Sample directory {sample_dir} not found.")

        return



    print(f"Generating codebase metrics report for {sample_dir}...")

    print("-" * 60)



                              

    report_md = generate_report(sample_dir, format="markdown")

    print(report_md)





if __name__ == "__main__":

    main()

