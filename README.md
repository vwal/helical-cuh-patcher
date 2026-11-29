# Helical + CUH patcher

Build Helical 2.10+c1 and CUH 1.00+c1 on the [Helical + CUH patcher website](https://vwal.github.io/helical-cuh-patcher/). All pages, patching code, USB libraries, printable PDFs and SD files are served from this directory. Each instrument owner supplies the SDKC originals.

## Local preview

From this directory run `python3 -m http.server 8177 --bind 127.0.0.1` and visit [the preview](http://127.0.0.1:8177/). Use desktop Chrome or Edge for WebUSB. The firmware pickers use local files and verify both input and output with SHA-256.

## Release inputs

The Helical builder takes the exact SDKC 2.10 beta binary. The patch targets the r6 resident with its SD filename changed from HMPE.BIN to HELI.BIN. The download named HELI.BIN matches the rack-tested r8 performance payload byte for byte. Pair the release resident with that file at the SD root. Earlier development residents still look for HMPE.BIN.

The HPERF.CFG example selects each voice’s own timing with `divisionSource 1` for hands-on play. To clock the groups from Poly CV, use `divisionSource 0` or omit the key, reboot, and turn Poly fully counterclockwise. With an external clock at ÷8, a divided group can attack on pulses 1, 9 and 17. A steady knob position supplies no further rising edges.

The CUH builder takes the extracted SDKC 1.00 UF2 and reproduces the tested USB-ready r2 candidate, including the MPE DIN fix. Install it using the case-powered RP2040 boot drive. The on-site Daisy programmer targets Helical only. See the site and guides for the full installation and recovery procedures.

## Reproduce and check

From the site directory, run the following with the Helical project path as the argument. Python 3.9+ builds the static content. The PDF generator also uses ReportLab. The JavaScript checks use Node 22+.

    python3 -B tools/prepare_release.py /path/to/Helical
    python3 -B tools/prepare_resources.py /path/to/Helical
    python3 -B tools/build_page.py
    python3 -B tools/print_guides.py
    node --test tests/*.test.mjs
    node tools/check_release.mjs /path/to/Helical

The shared reference in `tools/reference.py` feeds the website and paper editions. The USB transport tests use a simulated device. The r8 SD payload and CUH firmware were tested on hardware. Physical verification of the release-named Helical pair and the on-site programmer’s write, readback and restart sequence is still pending. The stock firmware files and generated full device images are excluded from this directory.

See [the license](LICENSE.txt) and [third-party notices](NOTICES.txt).
