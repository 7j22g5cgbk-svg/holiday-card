#!/bin/sh
# Installs the guard as git hooks (run once per copy of the repository):  sh tools/install_hook.sh
cd "$(git rev-parse --show-toplevel)" || exit 1
for h in pre-commit:staged pre-push:tracked; do
  name=${h%%:*}; mode=${h##*:}
  printf '#!/bin/sh\nexec "$(git rev-parse --show-toplevel)/tools/guard.sh" %s\n' "$mode" > ".git/hooks/$name"
  chmod +x ".git/hooks/$name"
done
chmod +x tools/guard.sh
echo "guard hooks installed (pre-commit and pre-push)"
