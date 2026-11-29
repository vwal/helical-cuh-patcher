"""Regenerate the public deltas from exact local originals and rack-test artifacts."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

SITE = Path(__file__).resolve().parents[1]
def checked(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected source, expected {digest}')
    return data

def make_patch(original, target, filename):
    # Sparse differing spans. New bytes beyond the original start as zero.
    padded = original + bytes(len(target) - len(original))
    runs = []
    i = 0
    while i < len(target):
        if padded[i] == target[i]:
            i += 1
            continue
        start = i
        while i < len(target) and padded[i] != target[i]:
            i += 1
        runs.append([start, base64.b64encode(target[start:i]).decode()])
    return dict(filename=filename, inputSize=len(original), outputSize=len(target),
                inputHash=hashlib.sha256(original).hexdigest(),
                outputHash=hashlib.sha256(target).hexdigest(), runs=runs)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('helical_project', type=Path)
    project=parser.parse_args().helical_project
    dev=project/'firmware-development'
    stock=checked((project/'beta/helical_firmware_v2.10.bin').read_bytes(),
                  'f28da95fbf4d1060285b4ae3b5c8dfd22b193b7e202cff899ca84fbc757fc666')
    resident=checked((dev/'2.10-c-r6/build/helical_v2.10-c-r6_candidate.bin').read_bytes(),
                     'e191ff8349b6aa1768e4dd2bf3fd2c57ee0726f11f705039e35f31183c3f3978')
    if resident.count(b'HMPE.BIN\0')!=1:
        raise ValueError('Expected one original loader filename')
    release=resident.replace(b'HMPE.BIN\0', b'HELI.BIN\0')
    sd=checked((dev/'2.10-c-r8-division-resume/HMPE.BIN').read_bytes(),
               '0bd2d06acf1ba15aacbec2cbeb3e786048a7270157599250e4df11e770efeb84')
    with ZipFile(project/'firmware/Cuh_firmware_v1.00.zip') as archive:
        cuh=checked(archive.read('Cuh_firmware_v1.00/Cuh_v1.00.uf2'),
                    '901669ee8690a0700650fdcc05efe604ea2ab99de01ae0e840ad5e60a9da1d99')
    patched=checked((dev/'cuh-1.00-usb-ready-r2/Cuh_v1.00_usb-ready-r2_candidate.uf2').read_bytes(),
                    'bd9548524b0b2155de46c7eae4f7d7c376e39dbb0e4ea61679801412ec7467a1')
    manifest=dict(version='2.10+c1', helical=make_patch(stock,release,'Helical_2.10-c1.bin'),
                  cuh=make_patch(cuh,patched,'CUH_1.00-c1.uf2'), sdHash=hashlib.sha256(sd).hexdigest())
    (SITE/'assets/release.json').write_text(json.dumps(manifest,separators=(',',':'))+'\n')
    (SITE/'downloads/HELI.BIN').write_bytes(sd)

if __name__=='__main__':
    main()
