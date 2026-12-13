# One Image: The Cat Is Innocent

[![make.fun](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/c/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/sw897636-web/makefun-cat-innocent-12088b7c-20261213/rank.svg)](https://make.fun/c/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/sw897636-web/makefun-cat-innocent-12088b7c-20261213/reward.svg)](https://make.fun/c/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

An entry for the [make.fun](https://make.fun) bounty
"One Image: The Cat Is Innocent"
(`u-ikancesi-one-image-the-cat-is-innocent-12088b7c`).

A serene orange tabby sits primly under a slightly crooked halo, gazing
away with one nervous sweat drop, while its other paw is still inside
the tipped-over treat bag — and the spilled kibble has been restacked
into a suspiciously neat pyramid with a tiny white flag on top. A peace
offering. Case closed.

![entry](entry.png)

## How it works

`main.py` is pure Python standard library (no Pillow, no numpy): a small
flat-shape rasteriser (ellipses, polygons, capsules, rings) renders the
scene at 2x, box-downsamples to 1024x1024 for clean edges, and encodes
the PNG by hand with `zlib` + `struct`. Deterministic: two runs produce
byte-identical output (42,348 bytes).

It writes `entry.png` to `MAKEFUN_OUTPUT_DIR` (default `/output`):

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
