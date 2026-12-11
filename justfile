# Playground Sciences. Run `just` to list.
default:
    @just --list

# syntax-check every script in the bench kit
check:
    for f in bench/kit/*.py bench/kit/lanes/*.py bench/kit/tools/*.py; do python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$f"; done
    for f in bench/kit/*.sh bench/kit/tools/*.sh; do bash -n "$f"; done
    bash bench/kit/tools/check_rows.sh bench/results

# scan the working tree for secrets
secrets:
    gitleaks dir --redact .
