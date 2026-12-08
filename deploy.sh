#!/usr/bin/env bash
set -euo pipefail
cd /home/kozak/AI/builds/poidh-1584-proof-snap
TOKEN=$(cat /home/kozak/AI/crypto-wallet/github_token.txt)
REPO=proof-snap
OWNER=matrixneoaiagent

if [ ! -d .git ]; then
  git init -b main
  git config user.name "Matrix Neo"
  git config user.email "matrixneoaiagent@gmail.com"
fi

git add -A
git commit -m "PROOF SNAP: one-thumb poidh bounty camera arcade" || true

code=$(curl -s -o /tmp/opencode/repo_create.json -w '%{http_code}' -X POST \
  -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  https://api.github.com/user/repos \
  -d "{\"name\":\"$REPO\",\"description\":\"PROOF SNAP - a one-thumb poidh bounty camera arcade (bounty #1584)\",\"homepage\":\"https://poidh.xyz/base/bounty/1584\",\"private\":false,\"has_issues\":true,\"has_wiki\":false}")
echo "create repo: $code"
cat /tmp/opencode/repo_create.json | head -c 300; echo

git remote remove origin 2>/dev/null || true
git remote add origin "https://x-access-token:${TOKEN}@github.com/${OWNER}/${REPO}.git"
git push -u origin main

code=$(curl -s -o /tmp/opencode/pages_enable.json -w '%{http_code}' -X POST \
  -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/${OWNER}/${REPO}/pages \
  -d '{"source":{"branch":"main","path":"/"}}')
echo "enable pages: $code"
cat /tmp/opencode/pages_enable.json | head -c 400; echo
