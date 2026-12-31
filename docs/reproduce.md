# Reproducing the E03 checks

## What you need

The IIC-OSIC-TOOLS container that the Chipathon uses, with its PDK:

| | Version used |
|---|---|
| Container | `hpretl/iic-osic-tools:chipathon26` (2026.04) |
| PDK | `gf180mcuD`, open_pdks `7b70722e33c03fcb5dabcf4d479fb0822d9251c9` |
| KLayout / Magic | 0.30.8 / 8.3.636 |

Other versions are in the [sign-off record](signoff_record.md#record).

## Checks of the submitted chip file

From a clone at any path, inside the container:

```sh
git clone https://github.com/glennwang3/gf180-ble-tx.git
cd gf180-ble-tx
scripts/verify_e03.sh e03_check
```

The script reads `lvs_config.json`, so it checks the GDS, top cell and netlists that are submitted. It does not change the
repository. Results and logs go to `e03_check/`. It takes about 10 minutes.

Expected result for the submitted layout (tracking DAC in `EV2` with the [Calibre DRC fixes](calibre_drc.md)):

```
GDS        build/gds/A01_topcell.gds, top cell E03
           md5 518dbb59f015861bb6866dd4e9014026
           sha256 70789c2384f70cbd79125b2a127ae4e721ece619ca251ab8333af873c05131bd
drc       PASS  0 errors (variant D: 5LM, MIM-B, 11 kA top metal)
antenna   PASS  0 errors (variant D: 5LM, MIM-B, 11 kA top metal)
lvs       PASS  circuits match uniquely, 23425 devices, no property errors (magic tech: gf180mcuD_sk.tech)
butted    PASS  no n+ / p+ diffusion shorted by salicide; the check's own 5 test cases are right
density   INFO  8 density rules not met by the block alone (no fill; the organizers add it after assembly)
RESULT    all steps passed
```

| Step | What it checks |
|---|---|
| `drc`, `antenna` | The PDK's KLayout rules |
| `lvs` | Flat Magic extraction against the [schematic netlists](../build/spice/README.md), compared by Netgen |
| `butted` | n+ and p+ diffusion that touch. Salicide shorts them, and LVS does not see it. The check is tested first on five small layouts with known answers |
| `density` | Reported only, because the rules apply to the whole chip after fill |

**LVS with the PDK's own Magic tech file fails** on the two Schottky diodes
([why](integration_notes.md#lvs-schottky-diodes)):

```sh
LVS_TECH=stock STEPS=lvs scripts/verify_e03.sh e03_check
```

**Newer PDKs:** the DRC rules were rewritten after the version above. Current PDKs have `gf180mcu.drc` instead of
`run_drc.py`, so the script's `drc`, `antenna` and `density` steps only work with the PDK listed above. The next
section runs the newest rules.

## The organizers' LVS scripts

These extract cell by cell and read `lvs_config.json`. From the root of this repository inside the container (about half a minute each):

```sh
git clone --depth 1 --branch wafer.space-run1 https://github.com/d-m-bailey/extra_be_checks.git ../extra_be_checks
scripts/organizers_lvs.sh ../extra_be_checks e03_lvs                       # our Magic tech file: circuits match uniquely
LVS_TECH=stock scripts/organizers_lvs.sh ../extra_be_checks e03_lvs_stock  # the PDK's: fails on the two Schottky diodes only
```

## Newest DRC rules

This runs all the rules at `gf180mcu_fd_pv` commit `b3eb7dd8` (2026-12-15), including antenna, fill and density. Get
them once:

```sh
git clone https://github.com/fossi-foundation/globalfoundries-pdk-libs-gf180mcu_fd_pv.git rules
git -C rules checkout b3eb7dd810646bf8f6b570626cee62048a799c9f
```

Then, from the root of this repository inside the container (about 2 minutes):

```sh
mkdir -p e03_check
run() {   # GDS, top cell, name of the report
  klayout -b -r rules/klayout/drc/gf180mcu.drc -rd input="$PWD/$1" -rd report="$PWD/e03_check/$3.lyrdb" \
    -rd topcell=$2 -rd variant=gf180mcuD -rd run_mode=deep -rd workers=1 -rd threads=4 -rd decks=all > e03_check/$3.log 2>&1
  python3 build/verification/drcsum.py e03_check/$3.lyrdb 1
}
run build/gds/A01_topcell.gds E03 e03
python3 build/verification/mk_drc_control.py e03_check/control.gds
run e03_check/control.gds CONTROL control
python3 build/verification/mk_drc_control_ant.py e03_check/control_ant.gds
run e03_check/control_ant.gds CONTROL_ANT control_ant
```

**KLayout exits with code 0 even when it finds violations, so check the report.** Expected results:

- **`e03`:** 35 violations, all for fill and density, which the organizers handle: 27 of DCF.1a, and one each of
  DCF.1b, PL.8, M1.4, M2.4, M3.4, M4.4, M5.4 and MT.3. There are no layout or antenna errors.
- **`control`:** M1.1 and M2.2a, the two planted errors, plus nine fill and density violations.
- **`control_ant`:** 13 violations. ANT.16_i_ANT.2 is reported twice, once for the gate and once for the metal of the
  planted antenna error (x = 1 to 101 µm). The rest come from the simple test layout: DF.14_LV twice (no substrate
  tap), MSLOT1.1 once (the metal plate has no slots), and eight for fill and density. The good gate (x ≈ 151.5 µm)
  has no antenna error.

Commit `0df548b2ba5a255b6a914b107d89bd7ed1063a39` (2026-11-17) gives the same results. Neither version has Calibre's MSLOT.9d,
IO.0 and IO.1 rules; [`calibre_checks.py`](calibre_drc.md#repeat-the-checks) covers those.

## Magic DRC

From the root of this repository inside the container (less than a minute):

```sh
magic -dnull -noconsole -rcfile "$PDK_ROOT/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc" << 'EOF' | grep '^RULE'
gds read build/gds/A01_topcell.gds
load E03
select top cell
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
foreach {why boxes} [drc listall why] { puts "RULE [llength [lsort -unique $boxes]] $why" }
quit -noprompt
EOF
```

Expected: six rules, PP.8a (926), HRES.7 (388), NP.8a (136), DF.3a (6), CO.1 (2) and DN.11 (1). They are
[not errors in the layout](calibre_drc.md#klayout-and-magic-drc-2026-12-26).

## Tests

```sh
pip install -r model/requirements.txt cocotb
make test              # golden model, bench tools, RTL and full-chain tests (needs Icarus Verilog)
cd model && pytest -q  # only the golden model and the bench tools
```

GitHub Actions runs the model, RTL, UART and full-chain tests on every push.

## Rebuilding the chip and the simulations

**This does not work from a fresh clone.** The scripts in [`build/layout/`](../build/layout) and
[`build/sim/`](../build/sim) are the ones that made the layout and results. They use paths on the build machine
(`/foss/designs/pll_compact` and others) and source layouts from outside this repository. The
[build notes](../build/README.md#rebuild) give the order of the steps.
