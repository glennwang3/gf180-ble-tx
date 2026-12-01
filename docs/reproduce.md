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

Expected result for the layout in commit 791335c:

```
GDS        build/gds/A01_topcell.gds, top cell E03
           md5 95239193888e19b2ca8b9eadff6df4c5
           sha256 aa8a655e771ed303b0deba5869298803f08778f35f3ebcc4de9c022520147506
drc       PASS  0 errors (variant D: 5LM, MIM-B, 11 kA top metal)
antenna   PASS  0 errors (variant D: 5LM, MIM-B, 11 kA top metal)
lvs       PASS  circuits match uniquely, 23375 devices, no property errors (magic tech: gf180mcuD_sk.tech)
butted    PASS  no n+ / p+ diffusion shorted by salicide; the check's own 5 test cases are right
density   INFO  8 density rules not met by the block alone (no fill; the organizers add it after assembly)
RESULT    all steps passed
```

| Step | What it checks |
|---|---|
| `drc`, `antenna` | The PDK's KLayout rules |
| `lvs` | Flat Magic extraction against the netlists, compared by Netgen |
| `butted` | n+ and p+ diffusion that touch. Salicide shorts them, and LVS does not see it. The check is tested first on five small layouts with known answers |
| `density` | Reported only, because the rules apply to the whole chip after fill |

**LVS with the PDK's own Magic tech file fails** on the two Schottky diodes
([why](integration_notes.md#lvs-schottky-diodes)):

```sh
LVS_TECH=stock STEPS=lvs scripts/verify_e03.sh e03_check
```

**Newer PDKs:** the DRC rules were rewritten after the version above. Current PDKs have `gf180mcu.drc` instead of
`run_drc.py`, so the script's `drc`, `antenna` and `density` steps only work with the PDK listed above. E03 has not
been checked with the new rules.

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
