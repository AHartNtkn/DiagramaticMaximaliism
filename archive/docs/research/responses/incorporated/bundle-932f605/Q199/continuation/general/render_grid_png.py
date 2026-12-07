#!/usr/bin/env python3
"""Rasterize the exact worksheet glyph grid for visual inspection."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from native_bit_compiler import worksheet_model


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("controller", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--pitch", type=int, default=18)
    args = parser.parse_args()
    if args.pitch < 12:
        raise ValueError("Pitch must be at least twelve pixels")
    controller = json.loads(args.controller.read_text())
    model = worksheet_model(controller)
    pitch = args.pitch
    image = Image.new("RGB", (model["width"]*pitch, model["height"]*pitch), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(args.font), pitch-3)
    for x in range(model["width"]+1):
        draw.line((x*pitch, 0, x*pitch, image.height), fill="#e1e6ec")
    for y in range(model["height"]+1):
        draw.line((0, y*pitch, image.width, y*pitch), fill="#e1e6ec")
    draw.rectangle((0,0,image.width-1,image.height-1), outline="#203040", width=2)
    text_cells = 0
    for (x,y), glyph in model["cells"].items():
        cx, cy = (x+0.5)*pitch, (y+0.5)*pitch
        if glyph in ("@STATE","@RAIL"):
            radius = 0.37*pitch
            draw.rectangle((cx-radius,cy-radius,cx+radius,cy+radius), fill="white", outline="#172635", width=2)
            if glyph == "@STATE":
                radius = 0.27*pitch
                draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius), fill="#005e91")
        elif glyph == "@HEAD":
            radius = 0.4*pitch
            draw.polygon([(cx,cy-radius),(cx+radius,cy),(cx,cy+radius),(cx-radius,cy)], fill="#005e91")
        elif glyph == "@GATE":
            for delta in (-0.2*pitch,0.2*pitch):
                draw.line((cx+delta,cy-0.35*pitch,cx+delta,cy+0.35*pitch), fill="#166448", width=3)
        else:
            color = "#172635"
            if x>=model["matrix_x"] and y<3*model["states"]:
                color = "#a0a8af" if (x-model["matrix_x"])%3==1 else "#a11a36"
            box = draw.textbbox((cx,cy),glyph,font=font,anchor="mm")
            if box[0]<x*pitch or box[2]>(x+1)*pitch or box[1]<y*pitch or box[3]>(y+1)*pitch:
                raise ValueError(f"Glyph {glyph!r} does not fit its microcell")
            draw.text((cx,cy),glyph,fill=color,font=font,anchor="mm")
            text_cells += 1
    image.save(args.output)
    print(json.dumps({"output":str(args.output),"width":image.width,"height":image.height,
                      "all_text_glyphs_fit":True,"text_glyphs_checked":text_cells}))


if __name__ == "__main__":
    main()
