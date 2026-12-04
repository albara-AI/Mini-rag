#!/usr/bin/env bash
# Ralph loop: runs one Claude Code iteration per SPECS.md item until done or blocked.
# Usage: ./loop.sh [max_iterations]   (default 10)

set -uo pipefail

MAX_ITER="${1:-10}"
NO_PROGRESS_LIMIT=2          # stop if this many iterations finish without a new commit
mkdir -p logs

no_progress=0
for ((i = 1; i <= MAX_ITER; i++)); do
    log_file="logs/$(date +%Y-%m-%d_%H-%M-%S)-iter-${i}.log"
    head_before="$(git rev-parse HEAD 2>/dev/null || echo none)"

    echo "== Iteration ${i}/${MAX_ITER} → ${log_file}"
    # Non-interactive run: edits auto-accepted, Bash limited to the commands below.
    # Check `claude --help` if flags differ in your version.
    claude -p "$(cat prompt.md)" \
        --permission-mode acceptEdits \
        --allowedTools "Bash(python3 -m venv .venv),Bash(.venv/bin/pip install:*),Bash(.venv/bin/pip uninstall:*),Bash(.venv/bin/python:*),Bash(.venv/bin/pytest:*),Bash(.venv/bin/ruff:*),Bash(.venv/bin/pip-audit:*),Bash(git status:*),Bash(git diff:*),Bash(git log:*),Bash(git add:*),Bash(git mv:*),Bash(git commit:*)" \
        --disallowedTools "Bash(git push:*),Read(./.env),Edit(./.env),Read(./docker/.env),Edit(./docker/.env)" \
        > "${log_file}" 2>&1
    status=$?

    if [[ ${status} -ne 0 ]]; then
        echo "EXIT: OUTAGE (claude exited with ${status}) — see ${log_file}"; exit 3
    fi
    if grep -q "EXIT: BLOCKED" "${log_file}"; then
        echo "EXIT: BLOCKED — open BLOCKED.md"; exit 2
    fi
    if grep -q "EXIT: DONE" "${log_file}"; then
        echo "EXIT: DONE — all SPECS.md items are checked"; exit 0
    fi

    head_after="$(git rev-parse HEAD 2>/dev/null || echo none)"
    if [[ "${head_before}" == "${head_after}" ]]; then
        ((no_progress++))
        if ((no_progress >= NO_PROGRESS_LIMIT)); then
            echo "EXIT: STUCK — no commits in ${NO_PROGRESS_LIMIT} iterations, check logs/"; exit 4
        fi
    else
        no_progress=0
    fi
done

echo "EXIT: BUDGET — reached ${MAX_ITER} iterations"; exit 5
