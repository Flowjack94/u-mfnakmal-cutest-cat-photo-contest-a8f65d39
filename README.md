# Cutest Cat Photo Contest — entry

[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Flowjack94/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/rank.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Flowjack94/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/reward.svg)](https://make.fun/c/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

A fluffy orange tabby kitten sitting in a woven basket in warm golden-hour
light, drawn entirely in code — big amber eyes looking straight at the camera,
pink nose, whiskers, a little pink flower by one ear and a yarn ball beside
the basket.

`main.py` (stdlib + PIL only, no network, no input files) generates the
portrait procedurally: it draws at 2048×2048 and downscales to 1024×1024 with
LANCZOS, then writes `/output/entry.png` (PNG, under 1 MiB).

Run it locally:

```sh
python3 main.py   # writes render/entry.png when MAKEFUN_OUTPUT_DIR is set
```
