#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
rev=3f0e5cf63ac037567bad71b8d886efa21f92c377
if [ ! -d upstream/.git ]; then
    git clone --no-checkout --filter=blob:none https://github.com/SamG-Coder/ProcThreeTree.git upstream
    git -C upstream checkout --detach "$rev"
fi
test "$(git -C upstream rev-parse HEAD)" = "$rev"
git -C upstream diff --exit-code HEAD
npm ci --ignore-scripts --no-audit --no-fund
npm ci --prefix upstream --ignore-scripts --no-audit --no-fund
node generate.mjs
