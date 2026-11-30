#!/usr/bin/env bash
# Expand the "<!-- include sections/x.md -->" lines of report.md into build/report_full.md
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
while IFS= read -r line; do
  if [[ "$line" =~ ^\<\!--\ include\ (sections/[a-z]+\.md)\ --\>$ ]]; then
    cat "${BASH_REMATCH[1]}"
  else
    printf '%s\n' "$line"
  fi
done < report.md > build/report_full.md
echo "wrote build/report_full.md"
