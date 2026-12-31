#!/usr/bin/env python3
"""The last step of the nuea.ai set (step 8 of this skill): what the house folder holds, and the render part of
สรุปบ้าน.md.

    python3 house_summary.py <house folder>          # the render project is <house>/<name>_render
    python3 house_summary.py --selftest

Lists the house's files by kind (model, calculation, drawings, BOQ, images, clips), writes the render section of สรุปบ้าน.md
through nuea_state.py (beside this script), prints the whole summary, and names what the folder lacks. It moves and
deletes nothing: a file of this house that sits outside the folder is moved only by the user, or with their yes.
"""
import glob
import re
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # python3 -I leaves the script's folder off the path
import nuea_state  # noqa: E402

KINDS = [   # (label, patterns under the house folder)
    ("โมเดล", ["*.blend", "ST[0-9][0-9]*_spec.md"]),
    ("รายการคำนวณ", ["structure/*.xlsx", "structure/ตารางขนาด.md"]),   # nuea-ai-blender-house's, before the model is built
    ("แบบ", ["drawings/*.pdf", "drawings/**/*.pdf", "drawings/*.dwg"]),
    ("BOQ", ["boq/BOQ-*.xlsx", "boq/prices_*.csv"]),
    ("ภาพจริง", ["*_render/renders/*_real.png"]),
    ("คลิป", ["*_render/renders/*.mp4", "*_render/walkthrough/media/*.mp4"]),
    ("หน้าแผนที่", ["*_render/walkthrough/index.html"]),
]


BACKUP = re.compile(r"\.bak-|\.pre_|\.blend\d+$|-เล่มเก่า(-\d+)?\.pdf$")   # backup copies a skill keeps are not the house's files, nor a set of drawings it put aside


def inventory(house):
    out = {}
    for label, patterns in KINDS:
        found = set()
        for pat in patterns:
            found.update(os.path.relpath(p, house)   # escape: a folder named with [ ] is not a pattern
                         for p in glob.glob(os.path.join(glob.escape(house), pat), recursive=True))
        out[label] = sorted(f for f in found if not BACKUP.search(os.path.basename(f)))
    return out


def lines_for(inv):
    """The render section: what was made, then one line per kind with its count and first files."""
    clips = {os.path.basename(p) for p in inv["คลิป"]}   # a clip copied into walkthrough/media is the same clip
    lines = [f"ภาพจริง {len(inv['ภาพจริง'])} ภาพ · คลิป {len(clips)} คลิป · "
             + (f"หน้าแผนที่ {inv['หน้าแผนที่'][0]}" if inv["หน้าแผนที่"] else "ยังไม่มีหน้าแผนที่"),
             "ภาพและคลิปทำด้วย AI: บอกทุกครั้งที่ให้คนอื่นดู"]
    for label, files in inv.items():
        shown = ", ".join(files[:3]) + (f" และอีก {len(files) - 3} ไฟล์" if len(files) > 3 else "")
        lines.append(f"ในโฟลเดอร์ · {label}: " + (shown if files else "ยังไม่มี"))
    return lines


def main(argv):
    for stream in (sys.stdout, sys.stderr):   # Thai on a Windows console would crash
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if argv == ["--selftest"]:
        return selftest()
    if not argv or not os.path.isdir(argv[0]):
        sys.exit(__doc__)
    house = argv[0]
    inv = inventory(house)
    try:
        path = nuea_state.note(house, "render", lines_for(inv))
    except (OSError, ValueError) as err:
        sys.exit(f"house_summary: {err}")
    with open(path, encoding="utf-8") as fh:
        print(fh.read())
    missing = [label for label, files in inv.items() if not files]
    if missing:
        print("ยังไม่มีในโฟลเดอร์บ้าน: " + ", ".join(missing)
              + " · ถ้าไฟล์อยู่ที่อื่น ให้ผู้ใช้ย้ายเข้ามา หรือย้ายให้เมื่อผู้ใช้ตกลง")


def selftest():
    with tempfile.TemporaryDirectory() as house:
        for rel in ("N-01.blend", "N-01.bak-20261130.blend", "N-01.pre_st12.blend", "ST01_ฐานราก_spec.md", "boq/BOQ-N01.xlsx", "boq/prices_20261124.csv",
                    "structure/รายการคำนวณเบื้องต้น-N01.xlsx", "structure/ตารางขนาด.md", "structure/ผังเสาคาน.png", "drawings/N01-เล่มแบบ-เล่มเก่า.pdf", "drawings/N01-เล่มแบบ-เล่มเก่า-2.pdf",
                    "N-01_render/renders/01_living_real.png", "N-01_render/renders/01_living.mp4",
                    "N-01_render/walkthrough/media/01_living.mp4", "N-01_render/walkthrough/index.html"):
            os.makedirs(os.path.dirname(os.path.join(house, rel)) or house, exist_ok=True)
            open(os.path.join(house, rel), "w", encoding="utf-8").close()
        nuea_state.save(house, nuea_state.new("N-01", "บ้านเรียน N-01"))
        inv = inventory(house)
        assert inv["โมเดล"] == ["N-01.blend", "ST01_ฐานราก_spec.md"] and inv["แบบ"] == [] and len(inv["BOQ"]) == 2
        assert [os.path.basename(f) for f in inv["รายการคำนวณ"]] == ["ตารางขนาด.md", "รายการคำนวณเบื้องต้น-N01.xlsx"], inv["รายการคำนวณ"]
        lines = lines_for(inv)
        assert lines[0] == "ภาพจริง 1 ภาพ · คลิป 1 คลิป · หน้าแผนที่ " + os.path.join("N-01_render", "walkthrough", "index.html"), lines[0]
        assert "ในโฟลเดอร์ · แบบ: ยังไม่มี" in lines
        main([house])
        text = open(os.path.join(house, nuea_state.SUMMARY), encoding="utf-8").read()
        assert "## ภาพและคลิป (nuea-ai-house-render)" in text and "- ภาพจริง 1 ภาพ" in text
        assert sorted(os.listdir(os.path.join(house, "N-01_render", "renders"))) == ["01_living.mp4", "01_living_real.png"]   # nothing moved
    print("selftest ok")


if __name__ == "__main__":
    main(sys.argv[1:])
