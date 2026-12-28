# Build guide

## What you need

- 64-bit Linux with `podman`, `git`, `rsync` and `python3`
- About 250 GB of free disk space, SSD strongly recommended
- About 40 GB of memory and swap together. 16 GB of RAM plus a 24 GB swap file works.

Everything else runs inside a container, so nothing else is installed on your PC.

<details>
<summary>How to add a swap file</summary>

```bash
sudo fallocate -l 24G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

It turns off when you restart; run the last line again before the next build. On Btrfs, create the file with
`sudo btrfs filesystem mkswapfile --size 24g /swapfile` instead of the first three lines.
</details>

## Build

```bash
./setup.sh
./build.sh
```

The first setup downloads the whole Android source and takes hours. The first build also takes hours; later ones are much
faster. If the download stops, run `./setup.sh` again and it continues.

With plenty of memory you can use more jobs: `JOBS=12 ./build.sh`. The finished zip is in `src/out/target/product/r0q/`.

## Rebuild later

`./setup.sh` always uses the exact source versions listed in `manifests/pinned.xml`, so you get the same code next year.

To move to the newest Evolution X code instead:

```bash
./setup.sh --latest
./build.sh
```

If a patch no longer fits the new code, setup says which one.

## What is where

| Folder | What it is |
|---|---|
| `device/samsung/r0q` | Phone setup: kernel, hardware settings, permissions |
| `vendor/r0q` | The S22 extras: settings app, overlays, tuning and source patches |
| `manifests/pinned.xml` | Exact version of every source project |
| `manifests/r0q.xml` | Extra projects, used by `--latest` |
| `scripts/` | The steps behind `setup.sh` and `build.sh` |
| `scripts/debug/` | Tools to measure smoothness and battery use |
| `src/`, `firmware/`, `ccache/`, `logs/` | Created on your PC, never uploaded |

Samsung's and Qualcomm's own files are not in this repo. `scripts/get-blobs.sh` downloads them from public collections and
checks each listed checksum.

## Change something

1. Edit files in `device/` or `vendor/r0q/`.
2. Run `scripts/copy-trees.sh`, then `./build.sh`.

If you edited inside `src/device/samsung/r0q` or `src/vendor/r0q` instead, bring the changes back with
`scripts/copy-trees.sh --back`.

To change another part of Android, save it as a patch in `vendor/r0q/patches/<project>/` and list the project in
`scripts/apply-patches.sh`.

## If the build fails

- `python3 scripts/failures.py` shows only the real errors from the log.
- Killed or frozen while "analyzing": not enough memory. Add more swap or close other programs.
- "Run ./setup.sh first": setup did not finish. Run it again.
