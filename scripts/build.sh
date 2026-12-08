#!/bin/bash
renice -n 19 $$ >/dev/null; ionice -c3 -p $$
source "$(dirname "$0")/env.sh"
lunch lineage_trlteduos-userdebug >/dev/null 2>&1
NINJA_ARGS="-k 0" m ${TARGETS:-bacon} -j${JOBS:-4} 2>&1
echo "BUILD_EXIT=$?"
