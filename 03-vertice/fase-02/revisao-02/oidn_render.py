"""Etapa Open Image Denoise do render em máquinas que compilam Cycles sem OIDN."""

import sys, os, subprocess as sp, numpy as np
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "deps"))
import oidn

name = os.environ["NOME"]
src = str(root / (name + ".png"))
w, h = map(int, sp.check_output(["identify", "-format", "%w %h", src]).split())
buf = (
    np.frombuffer(
        sp.check_output(
            ["convert", src, "-colorspace", "RGB", "-depth", "16", "-endian", "LSB", "rgb:-"]
        ),
        dtype="<u2",
    )
    .reshape(h, w, 3)
    .astype("f")
    / 65535
)
out = np.zeros_like(buf)
d = oidn.NewDevice(oidn.DEVICE_TYPE_CPU)
oidn.CommitDevice(d)
f = oidn.NewFilter(d, "RT")
for k, v in [("color", buf), ("output", out)]:
    oidn.SetSharedFilterImage(f, k, v, oidn.FORMAT_FLOAT3, w, h)
oidn.CommitFilter(f)
oidn.ExecuteFilter(f)
assert not oidn.GetDeviceError(d)
oidn.ReleaseFilter(f)
oidn.ReleaseDevice(d)
result = (np.clip(0.95 * out + 0.05 * buf, 0, 1) * 65535).astype("<u2")
sp.run(
    [
        "convert",
        "-size",
        f"{w}x{h}",
        "-depth",
        "16",
        "-endian",
        "LSB",
        "rgb:-",
        "-set",
        "colorspace",
        "RGB",
        "-colorspace",
        "sRGB",
        "-quality",
        "97",
        str(root / (name + ".jpg")),
    ],
    input=result.tobytes(),
    check=True,
)
