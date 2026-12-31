#!/bin/bash
# Repeats the checks of the submitted chip file from a clone of this repository, at any path (see docs/reproduce.md).
#
#   scripts/verify_e03.sh [OUTPUT_DIR]          needs the IIC-OSIC-TOOLS container with the gf180mcuD PDK (PDK_ROOT set)
#   LVS_TECH=stock scripts/verify_e03.sh ...    LVS with the PDK's own magic tech file (default: this repository's)
#   STEPS="drc lvs" scripts/verify_e03.sh ...   only some steps (default: "drc antenna lvs butted density")
#
# It reads lvs_config.json, so it checks exactly the GDS, top cell and netlists that are submitted.  Nothing in the
# repository is changed.  Density is reported only: the rules apply to the whole chip after fill.
# Exit code 0: every step that can fail has passed.
main() {
  set -u
  ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
  OUT=$(mkdir -p "${1:-e03_check}" && cd "${1:-e03_check}" && pwd)
  STEPS=${STEPS:-drc antenna lvs butted density}
  : "${PDK_ROOT:?set PDK_ROOT to the folder that holds gf180mcuD}"
  P=$PDK_ROOT/gf180mcuD
  fail=0
  say() { printf '%-9s %-5s %s\n' "$1" "$2" "$3"; [ "$2" = FAIL ] && fail=1; return 0; }
  read -r GDS TOP < <(python3 - "$ROOT" <<'PY'
import json, sys
c = json.load(open(sys.argv[1] + "/lvs_config.json"))
s = lambda q: q.replace("$UPRJ_ROOT", sys.argv[1]).replace("$TOP_LAYOUT", c["TOP_LAYOUT"]).replace("$TOP_SOURCE", c["TOP_SOURCE"])
print(s(c["LAYOUT_FILE"]), s(c["TOP_LAYOUT"]))
PY
)
  echo "repository $ROOT ($(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo 'no git data'))"
  echo "GDS        ${GDS#"$ROOT"/}, top cell $TOP"
  echo "           md5 $(md5sum < "$GDS" | cut -c1-32)"
  echo "           sha256 $(sha256sum < "$GDS" | cut -c1-64)"
  echo "PDK        $(tr -d '\n' < "$P/SOURCES" 2>/dev/null)"
  echo "tools      $(klayout -v 2>/dev/null | head -1), Magic $(magic --version 2>/dev/null | head -1)"
  echo "output     $OUT"
  DRC=$P/libs.tech/klayout/tech/drc/run_drc.py
  items() { cat "$1"/*.lyrdb 2>/dev/null | grep -c '<item>'; }
  for step in $STEPS; do
    d=$OUT/$step
    rm -rf "$d"; mkdir -p "$d"
    case $step in
    drc | antenna | density)
      if [ ! -f "$DRC" ]; then
        say "$step" FAIL "this PDK has no run_drc.py (releases since 2026 use gf180mcu.drc, see docs/reproduce.md)"; continue
      fi
      opt=(); ok="DRC run is clean"
      [ "$step" = antenna ] && opt=(--antenna_only) && ok="Completed running Antenna checks only"
      [ "$step" = density ] && opt=(--density_only) && ok="Completed running density checks only"
      python3 "$DRC" --path="$GDS" --variant=D --topcell="$TOP" --run_dir="$d" --thr=4 --run_mode=deep "${opt[@]}" > "$d.log" 2>&1
      n=$(items "$d")
      if [ -z "$(ls "$d"/*.lyrdb 2>/dev/null)" ]; then
        say "$step" FAIL "no result file (see $d.log)"
      elif [ "$step" = density ]; then
        say density INFO "$n density rules not met by the block alone (no fill; the organizers add it after assembly)"
      elif [ "$n" = 0 ] && grep -q "$ok" "$d.log"; then
        say "$step" PASS "0 errors (variant D: 5LM, MIM-B, 11 kA top metal)"
      else
        say "$step" FAIL "$n errors, or the run did not finish (see $d.log)"
      fi ;;
    lvs)
      python3 - "$ROOT" "$GDS" "$TOP" "$d" "$P" <<'PY'
import json, sys
import klayout.db as db
root, gds, top, out, pdk = sys.argv[1:6]
c = json.load(open(root + "/lvs_config.json"))
ly = db.Layout(); ly.read(gds); t = ly.cell(top)
# flat extraction: only the labels directly in the top cell name nets
keep = [(li, s.text.dup()) for li in ly.layer_indexes() for s in t.shapes(li).each() if s.is_text()]
t.flatten(True)
for li in ly.layer_indexes():
    for s in [s for s in t.shapes(li).each() if s.is_text()]:
        t.shapes(li).erase(s)
for li, x in keep:
    t.shapes(li).insert(x)
ly.cleanup()
ly.write(out + "/flat.gds")
lib = c["STD_CELL_LIBRARY"]            # the digital blocks are netlists of the PDK's standard cells
with open(out + "/ref.spice", "w") as f:
    for p in [f"{pdk}/libs.ref/{lib}/spice/{lib}.spice"] + c["LVS_SPICE_FILES"]:
        if p:
            f.write(open(p.replace("$UPRJ_ROOT", root)).read() + "\n")
PY
      tech=$ROOT/build/layout/lm5/tech/gf180mcuD_sk.tech
      [ "${LVS_TECH:-repo}" = stock ] && tech=$P/libs.tech/magic/gf180mcuD.tech
      EXT_TECH=$tech bash "$ROOT/build/layout/ext.sh" "$d/flat.gds" "$TOP" "$d" > "$d/ext.log" 2>&1
      (cd "$d" && netgen -batch lvs "$TOP.spice $TOP" "ref.spice $TOP" "$P/libs.tech/netgen/gf180mcuD_setup.tcl" lvs.report > netgen.log 2>&1)
      r=$(grep "Final result" "$d/lvs.report" 2>/dev/null | tail -1)
      e=$(grep -ci "property error" "$d/lvs.report" 2>/dev/null)
      dv=$(grep "Number of devices" "$d/lvs.report" 2>/dev/null | tail -1 | sed -E 's/Number of devices: *([0-9]+).*/\1/')
      if [[ "$r" == *"Circuits match uniquely"* ]] && [ "$e" = 0 ]; then
        say lvs PASS "circuits match uniquely, $dv devices, no property errors (magic tech: $(basename "$tech"))"
      else
        say lvs FAIL "${r:-no result}; property errors: ${e:-?} (magic tech: $(basename "$tech"), see $d/lvs.report)"
      fi ;;
    butted)
      (cd "$ROOT/build/verification" && python3 -B buttedtest.py) > "$d/controls.txt" 2>&1
      python3 -B "$ROOT/build/verification/buttedchk.py" "$GDS" "$TOP" > "$d/result.txt" 2>&1
      if grep -q "CONTROLS: all right" "$d/controls.txt" && grep -q "BUTTED CHECK: OK" "$d/result.txt"; then
        say butted PASS "no n+ / p+ diffusion shorted by salicide; the check's own 5 test cases are right"
      else
        say butted FAIL "see $d/result.txt and $d/controls.txt"
      fi ;;
    *) say "$step" FAIL "unknown step" ;;
    esac
  done
  [ "$fail" = 0 ] && echo "RESULT    all steps passed" || echo "RESULT    at least one step FAILED"
  return $fail
}
main "$@"; exit
