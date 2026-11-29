"""Build the printable site's SD examples from the local Helical project."""
import argparse
from pathlib import Path
import shutil
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

DOWNLOADS = Path(__file__).resolve().parents[1] / "downloads"

def settings(path):
    return dict(line.split() for line in path.read_text("ascii").splitlines()
                if line.strip() and not line.lstrip().startswith("#"))

def write_ascii(path, content, limit):
    data = content.encode("ascii")
    if len(data) > limit:
        raise ValueError(f"{path.name} is larger than {limit} bytes")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)

def profiles(dev):
    template = (dev / "midi-configs/osmose/HMIDI.CFG").read_text("ascii")
    defaults = dict(mpeGroup="0", routing="0", channelArc="1", channelOrbit="2",
                    gateArc="50", gateOrbit="50", voicesArc="8", voicesOrbit="8", bendRange="48")
    for name in ("legacy", "custom-normal", "osmose", "iridium"):
        values = defaults | settings(dev / "2.10-c-r6/examples" / name / "HMIDI.CFG")
        lines = template.splitlines()
        lines[0] = "# MIDI output profile. Read at boot. Maximum 1024 ASCII bytes."
        target = DOWNLOADS / "profiles" / name / "HMIDI.CFG"
        for i, line in enumerate(lines):
            if line and not line.startswith("#"):
                key, _ = line.split()
                lines[i] = f"{key} {values[key]}"
        write_ascii(target, "\n".join(lines) + "\n", 1024)
        if settings(target) != values:
            raise ValueError(f"Profile does not match source: {name}")
    performance = dev / "2.10-c-r8-division-resume/overlay/examples/performance/HPERF.CFG"
    write_ascii(DOWNLOADS / "HPERF.CFG", performance.read_text("ascii").replace("2.10-c r8", "2.10+c1"), 1024)
    root = dev / "2.10-c-r6/examples/root-input/HROOT.CFG"
    note = "enable master, CC102 Arc, CC103 Orbit and pitch wheel"
    write_ascii(DOWNLOADS / "HROOT.CFG", root.read_text("ascii").replace("enable the two mappings below", note), 1024)

def scale_banks(dev):
    for name in ("mixed", "arabic-persian", "carnatic", "japanese", "microtonal", "nine-defaults"):
        target = DOWNLOADS / "scales" / name
        source = dev / "scale-banks" / name
        if name == "nine-defaults":
            source = dev / "2.10-c-r6/examples/custom-scales"
        bank = (source / "HSCAL.CFG").read_text("ascii").replace("2.10-c r5", "2.10+c1")
        if name == "microtonal":
            bank = bank.replace("See README for receiver tuning.", "See Read me.txt for receiver tuning.")
        write_ascii(target / "HSCAL.CFG", bank, 2048)
        if name == "microtonal":
            for filename in ("Neutral.scl", "Ratios.scl", "ConcertC.kbm"):
                shutil.copyfile(source / filename, target / filename)
            (target / "Read me.txt").write_text(
                "Copy HSCAL.CFG to Helical. Select Neutral.scl on the receiver for slots 17-19 "
                "and Ratios.scl for 20-21. ConcertC.kbm anchors C on compatible receivers. "
                "Start at Root C with all transpose offsets neutral. Helical audio uses integer semitones.\n", "ascii")

def archive(name, files):
    with ZipFile(DOWNLOADS / (name + ".zip"), "w") as output:
        for path in sorted(files):
            if path.is_file():
                entry = ZipInfo(path.relative_to(DOWNLOADS).as_posix())
                entry.compress_type = ZIP_DEFLATED
                entry.external_attr = 0o100644 << 16
                output.writestr(entry, path.read_bytes())

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("helical_project", type=Path)
    dev = parser.parse_args().helical_project / "firmware-development"
    profiles(dev)
    scale_banks(dev)
    archive("scale-library", (DOWNLOADS / "scales").rglob("*"))
    archive("config-examples", [DOWNLOADS / "HPERF.CFG", DOWNLOADS / "HROOT.CFG",
                                *(DOWNLOADS / "profiles").rglob("*")])
