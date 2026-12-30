#!/bin/bash
# Runs the organizers' LVS scripts on this repository's lvs_config.json (see docs/reproduce.md).
#
#   scripts/organizers_lvs.sh EXTRA_BE_CHECKS [OUTPUT_DIR]        needs the IIC-OSIC-TOOLS container (PDK_ROOT set)
#   LVS_TECH=stock scripts/organizers_lvs.sh ...                  with the PDK's own Magic tech file (default: this repository's)
#
# EXTRA_BE_CHECKS is a clone of https://github.com/d-m-bailey/extra_be_checks, branch wafer.space-run1.  The PDK is not changed: the
# output folder gets a copy made of links, in which only the Magic tech file is replaced.  Exit code 0: circuits match uniquely.
main() {
  set -u
  export UPRJ_ROOT; UPRJ_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
  export LVS_ROOT; LVS_ROOT=$(cd "${1:?folder of extra_be_checks}" && pwd) || exit 1
  OUT=$(mkdir -p "${2:-e03_lvs}" && cd "${2:-e03_lvs}" && pwd)
  : "${PDK_ROOT:?set PDK_ROOT to the folder that holds gf180mcuD}"
  export PDK=gf180mcuD
  if [ "${LVS_TECH:-repo}" != stock ]; then
    P=$OUT/pdk/$PDK; rm -rf "$OUT/pdk"; mkdir -p "$P/libs.tech/magic"
    for f in "$PDK_ROOT/$PDK"/*; do [ "${f##*/}" = libs.tech ] || ln -s "$f" "$P/"; done
    for f in "$PDK_ROOT/$PDK"/libs.tech/*; do [ "${f##*/}" = magic ] || ln -s "$f" "$P/libs.tech/"; done
    for f in "$PDK_ROOT/$PDK"/libs.tech/magic/*; do [ "${f##*/}" = $PDK.tech ] || ln -s "$f" "$P/libs.tech/magic/"; done
    cp "$UPRJ_ROOT/build/layout/lm5/tech/gf180mcuD_sk.tech" "$P/libs.tech/magic/$PDK.tech"
    export PDK_ROOT=$OUT/pdk
  fi
  export WORK_ROOT=$OUT/work LOG_ROOT=$OUT/logs SIGNOFF_ROOT=$OUT/signoff
  rm -rf "$WORK_ROOT"; mkdir -p "$WORK_ROOT" "$LOG_ROOT" "$SIGNOFF_ROOT"
  cd "$OUT" && "$LVS_ROOT/run_full_lvs" "$UPRJ_ROOT/lvs_config.json" > run.log 2>&1
  r=$?
  echo "Magic tech: ${LVS_TECH:-repo}, exit code $r: $(grep 'Final result' "$WORK_ROOT/lvs.report" 2>/dev/null | tail -1) (see $OUT/work/lvs.report)"
  return $r
}
main "$@"; exit
