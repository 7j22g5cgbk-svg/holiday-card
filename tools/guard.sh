#!/bin/sh
# Privacy and security guard. Blocks a commit or push that could leak personal data.
# usage: tools/guard.sh staged   (what you are about to commit)
#        tools/guard.sh tracked  (everything in the repository)
cd "$(git rev-parse --show-toplevel)" || exit 1
mode=${1:-staged}; fail=0
TMPFAIL=$(mktemp); : > "$TMPFAIL"
bad(){ echo "BLOCKED: $1"; fail=1; }

# 1. Your git email must be a private/no-reply one, because it is public in the history.
email=$(git config user.email)
case "$email" in *noreply*|*privaterelay*) ;; *) bad "git email '$email' is not a no-reply address. Use your GitHub no-reply address (GitHub Desktop > Settings > Git).";; esac

if [ "$mode" = staged ]; then files=$(git diff --cached --name-only --diff-filter=ACMR); else files=$(git ls-files); fi
printf '%s\n' "$files" | while IFS= read -r f; do
  [ -z "$f" ] && continue
  # 2. never-upload names
  case "$f" in
    *.env|.env*|*.pem|*.key|*.p12|*id_rsa*|*.DS_Store|*.bak-*|*recipients.csv|*links.csv|*.sqlite|*.log|shots/*|reference/*)
      case "$f" in recipients.example.csv) ;; *) echo "BLOCKED: $f is a private or temporary file"; echo FAIL >> "$TMPFAIL";; esac;;
  esac
  # 3. allowlist: only these places may be published
  case "$f" in
    index.html|site.txt|email-snippet.html|README.md|.gitignore|recipients.example.csv|assets/*|tools/*) ;;
    *) echo "BLOCKED: $f is not on the publish list (edit tools/guard.sh if it should be)"; echo FAIL >> "$TMPFAIL";;
  esac
  # 4. size
  size=$(git cat-file -s ":$f" 2>/dev/null || echo 0)
  [ "$size" -gt 2000000 ] && { echo "BLOCKED: $f is larger than 2 MB"; echo FAIL >> "$TMPFAIL"; }
  # 5. content (text files only)
  case "$f" in *.png|*.jpg|*.jpeg|*.ttf|*.woff|*.woff2|*.ico) continue;; esac
  content=$(git show ":$f" 2>/dev/null)
  chk(){ n=$(printf '%s\n' "$content" | grep -EIn -m1 -e "$1" | cut -d: -f1); [ -n "$n" ] && { echo "BLOCKED: $f $2 (line $n)"; echo FAIL >> "$TMPFAIL"; }; }
  chk '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}' "contains an email address"
  chk '\+[0-9][0-9 ()./-]{7,}[0-9]' "contains a phone number"
  chk '/Users/[A-Za-z]|C:\\Users' "contains a local computer path"
  chk "AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|(api[_-]?key|secret|token|passw(or)?d)[[:space:]]*[:=][[:space:]]*[\"'][A-Za-z0-9/+_.-]{12,}|(api[_-]?key|secret|token|passw(or)?d)[[:space:]]*=[[:space:]]*[A-Za-z0-9/+_.-]{12,}" "looks like it contains a key or password"
done
[ -s "$TMPFAIL" ] && fail=1
rm -f "$TMPFAIL"
if [ "$fail" = 1 ]; then echo; echo "Nothing was committed/pushed. Remove the problem above, then try again."; exit 1; fi
echo "guard: ok ($mode)"
