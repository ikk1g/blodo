# Blodo PR 99 comparison

Run from the root of a Blodo clone containing both commits, with the usual Blood and WGPU build environment configured. Requires Python 3 and Pillow. Save these scripts together and set EVIDENCE to their directory.

```sh
D=$(mktemp -d)
mkdir "$D/before" "$D/after"
git archive 1722dc2787dc779732ce103c979f36960b39e95a | tar -xC "$D/before"
git archive 10bc1a0f883de65aedb2e7246fd7e1f0ccdacb11 | tar -xC "$D/after"
cd "$D"
python3 "$EVIDENCE/prepare.py"
python3 "$EVIDENCE/fixtures.py"
for v in before after; do
  (cd "$v" && blood build explorer.shots.main --opt 2 -o bench)
  ./$v/bench "$PWD/$v" "$PWD/Albums"
done
python3 "$EVIDENCE/measure.py"
```

The same temporary change to the built-in screenshot driver switches from a settled list to grid view. The timer includes the Ctrl+G event and the driver's settle loop (six quiet ticks). It excludes startup and screenshot encoding. The benchmark does not take screenshots. Peak RSS covers each entire process, measured via wait4 on Linux. Each case uses one warmup per build followed by 20 fresh processes per build in alternating order. No OS cache flush. Each of the 200 photo folders contains separate copies of the same four synthetic 1200×800 JPEGs derived from Blodo's demo artwork. Only the initial viewport and its prefetch range are requested. The screenshot fixture uses eight folders with zero to four images.
