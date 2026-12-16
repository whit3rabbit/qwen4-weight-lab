#!/usr/bin/env bash
# Build the GitHub Pages branch from the generated site in docs/.
#
# The docs branch holds only the static files that Pages serves at its root:
# index.html, strength.svg and .nojekyll. It is generated; edit paper/article.html,
# run tools/render_paper.py and commit to main instead of editing the branch.
#
# Usage, from the repository root:
#   tools/publish_docs_branch.sh            # commit to refs/heads/docs locally
#   tools/publish_docs_branch.sh --push     # also push the branch to origin
set -euo pipefail

BRANCH=docs
FILES=(index.html strength.svg .nojekyll)
cd "$(git rev-parse --show-toplevel)"

for f in "${FILES[@]}"; do
  [ -e "docs/$f" ] || { echo "missing docs/$f" >&2; exit 1; }
done

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/site"
for f in "${FILES[@]}"; do cp "docs/$f" "$work/site/$f"; done
cat > "$work/site/README.md" <<EOF
# Generated GitHub Pages branch

This branch is the published copy of \`docs/\` from
[main](https://github.com/whit3rabbit/qwen4-weight-lab). Do not edit it by hand.
Edit \`paper/article.html\`, run \`python tools/render_paper.py\` on main, and the
Pages workflow (or \`tools/publish_docs_branch.sh --push\`) refreshes this branch.

Source commit: $(git rev-parse HEAD)
EOF

# Build the tree with a private index so the main checkout is untouched.
export GIT_INDEX_FILE="$work/index"
git --work-tree="$work/site" add -A -- .
tree=$(git write-tree)
unset GIT_INDEX_FILE

if [ "${1:-}" = "--push" ]; then
  git fetch --quiet origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH" 2>/dev/null || true
fi
parent=""
for ref in "refs/remotes/origin/$BRANCH" "refs/heads/$BRANCH"; do
  if git rev-parse -q --verify "$ref^{commit}" >/dev/null; then parent=$(git rev-parse "$ref"); break; fi
done

# Ignore the README's source-commit line when deciding whether the site changed.
site_changed=1
if [ -n "$parent" ]; then
  site_changed=0
  for f in "${FILES[@]}"; do
    [ "$(git rev-parse "$parent:$f" 2>/dev/null || true)" = "$(git rev-parse "$tree:$f")" ] || site_changed=1
  done
fi
if [ "$site_changed" = 0 ]; then
  echo "docs branch already matches docs/ at $(git rev-parse --short HEAD)"
  exit 0
fi

msg="Publish site from $(git rev-parse --short HEAD)"
if [ -n "$parent" ]; then
  commit=$(git commit-tree "$tree" -p "$parent" -m "$msg")
else
  commit=$(git commit-tree "$tree" -m "$msg")
fi
git update-ref "refs/heads/$BRANCH" "$commit"
echo "refs/heads/$BRANCH -> $commit"

if [ "${1:-}" = "--push" ]; then
  git push origin "$commit:refs/heads/$BRANCH"
fi
