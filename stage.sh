#!/usr/bin/env bash
# Run in a session already authorized to read the source and write public drafts.
set -euo pipefail
version=${1:?supply X.Y.Z}
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
src=happycatlabs/agent-platform
dest=happycatlabs/dancer-cli-releases
dir=$(mktemp -d)
trap 'rm -r "$dir"' EXIT
sha=$(gh api "repos/$src/commits/main" --jq .sha)
test "$(gh api "repos/$src/commits/dancer-v$version" --jq .sha)" = "$sha"
gh api "repos/$src/releases/tags/dancer-v$version" > "$dir/source.json"
jq -e '.draft == false and .prerelease == false and (.assets | length == 10)' "$dir/source.json" >/dev/null
gh release download "dancer-v$version" -R "$src" -D "$dir/assets"
python3 "$(dirname "$0")/verify.py" "$version" "$dir/assets"
test "$(jq -r .sourceCommit "$dir/assets/manifest.json")" = "$sha"
(cd "$dir/assets" && jq -r '.assets[] | [.digest[7:],.name] | join("  ")' ../source.json | sha256sum -c -)
mkdir -p locks
jq -r '.assets[] | [.digest[7:],.name] | join("  ")' "$dir/source.json" | LC_ALL=C sort > "locks/$version.sha256"
gh release create "v$version" -R "$dest" --draft --target main --title "Dancer $version" \
  --notes "Signed standalone Dancer CLI from $src@$sha." "$dir/assets/"*
