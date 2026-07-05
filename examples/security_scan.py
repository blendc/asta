"""security_scan.py — Programmatic security scan of target code.

Runs security analysis rules and prints matching vulnerabilities.
"""



from __future__ import annotations



from pathlib import Path



from asta import parse_file, run_visitors

from asta.security.find_eval import FindEval

from asta.security.find_exec import FindExec

from asta.security.find_hardcoded_secrets import FindHardcodedSecrets

from asta.security.find_pickle_loads import FindPickleLoads

from asta.security.find_shell_injection import FindShellInjection

from asta.security.find_sql_injection import FindSQLInjection

from asta.security.find_weak_crypto import FindWeakCrypto

from asta.security.find_yaml_unsafe import FindYamlUnsafe





def main():

    sample_file = Path(__file__).parent / "sample_code" / "insecure_app.py"

    if not sample_file.exists():

        print(f"Error: Sample file {sample_file} not found.")

        return



    print(f"Running programmatic security scan on {sample_file}...")

    print("-" * 60)



                      

    tree, source_lines = parse_file(sample_file)



                                

    rules = [

        FindEval(str(sample_file), source_lines),

        FindExec(str(sample_file), source_lines),

        FindHardcodedSecrets(str(sample_file), source_lines),

        FindPickleLoads(str(sample_file), source_lines),

        FindShellInjection(str(sample_file), source_lines),

        FindSQLInjection(str(sample_file), source_lines),

        FindWeakCrypto(str(sample_file), source_lines),

        FindYamlUnsafe(str(sample_file), source_lines),

    ]



                     

    matches = run_visitors(tree, rules)



                                          

    matches.sort(key=lambda m: (m.severity == "info", m.severity == "warning", m.severity == "error"))



    print(f"\nDiscovered {len(matches)} potential security findings:\n")

    for match in matches:

        color = "\033[91m" if match.severity == "error" else "\033[93m" if match.severity == "warning" else "\033[94m"

        reset = "\033[0m"



        print(f"{color}[{match.severity.upper()}]{reset} {match.message}")

        print(f"  Location: {Path(match.file).name}:{match.line}:{match.col}")

        if match.context:

            print(f"  Code:     {match.context.strip()}")

        if "cwe" in match.metadata:

            print(f"  CWE ID:   {match.metadata['cwe']}")

        if "recommendation" in match.metadata:

            print(f"  Fix:      {match.metadata['recommendation']}")

        print("-" * 60)





if __name__ == "__main__":

    main()

