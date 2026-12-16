#!/usr/bin/env python3
"""Rasterise the static box models of a Gazebo SDF world into a Nav2 map (.pgm + .yaml).

The map is expressed in the Gazebo WORLD frame, so with the robot spawned at world
(0, 0, yaw 0) the `map` frame == Gazebo world frame and AMCL's initial pose is just (0, 0, 0).

Only boxes that intersect the lidar's scan plane are drawn.  The robot rests with base_link at z = 0.4
(wheel radius) and the lidar is 0.5 above base_link, so the scan plane is at world z = 0.9
(above the wheel tops at 0.8, below the 1.0 m boxes).
Inside the walls' bounding box -> free (254); drawn boxes -> occupied (0); outside -> unknown (205).

    python3 make_map_from_sdf.py ../../robot_description/worlds/robotics_lab.sdf \
            ../maps/robotics_lab_map --resolution 0.05
"""
import argparse
import math
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw


def parse_boxes(sdf_path, scan_z):
    root = ET.parse(sdf_path).getroot()
    boxes = []
    for model in root.iter("model"):
        pose_txt = (model.findtext("pose") or "0 0 0 0 0 0").split()
        mx, my, mz, _, _, myaw = [float(v) for v in pose_txt]
        for link in model.findall("link"):
            lp = (link.findtext("pose") or "0 0 0 0 0 0").split()
            lx, ly, lz, _, _, lyaw = [float(v) for v in lp]
            for col in link.findall("collision"):
                size_txt = col.findtext("geometry/box/size")
                if not size_txt:
                    continue  # ground plane etc.
                sx, sy, sz = [float(v) for v in size_txt.split()]
                cp = (col.findtext("pose") or "0 0 0 0 0 0").split()
                cx, cy, cz, _, _, cyaw = [float(v) for v in cp]
                # compose model * link * collision (yaw-only transforms)
                def comp(px, py, pz, pyaw, x, y, z, yaw):
                    c, s = math.cos(pyaw), math.sin(pyaw)
                    return px + c * x - s * y, py + s * x + c * y, pz + z, pyaw + yaw
                x, y, z, yaw = comp(0, 0, 0, 0, mx, my, mz, myaw)
                x, y, z, yaw = comp(x, y, z, yaw, lx, ly, lz, lyaw)
                x, y, z, yaw = comp(x, y, z, yaw, cx, cy, cz, cyaw)
                if z - sz / 2 <= scan_z <= z + sz / 2:
                    boxes.append((model.get("name"), x, y, sx, sy, yaw))
    return boxes


def corners(x, y, sx, sy, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for dx, dy in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)):
        pts.append((x + c * dx - s * dy, y + s * dx + c * dy))
    return pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sdf")
    ap.add_argument("out_prefix", help="writes <prefix>.pgm and <prefix>.yaml")
    ap.add_argument("--resolution", type=float, default=0.05)
    ap.add_argument("--scan-z", type=float, default=0.9, help="world height of the lidar scan plane")
    ap.add_argument("--margin", type=float, default=0.5, help="unknown border around the room (m)")
    a = ap.parse_args()

    boxes = parse_boxes(a.sdf, a.scan_z)
    if not boxes:
        raise SystemExit("no boxes intersect the scan plane")
    allpts = [p for b in boxes for p in corners(*b[1:])]
    xmin = min(p[0] for p in allpts); xmax = max(p[0] for p in allpts)
    ymin = min(p[1] for p in allpts); ymax = max(p[1] for p in allpts)

    res = a.resolution
    ox, oy = xmin - a.margin, ymin - a.margin
    w = int(math.ceil((xmax - xmin + 2 * a.margin) / res))
    h = int(math.ceil((ymax - ymin + 2 * a.margin) / res))

    def to_px(p):  # world -> pixel (row 0 = top = max y)
        return ((p[0] - ox) / res, h - (p[1] - oy) / res)

    img = Image.new("L", (w, h), 205)                       # unknown
    d = ImageDraw.Draw(img)
    d.rectangle([to_px((xmin, ymax)), to_px((xmax, ymin))], fill=254)   # free inside walls' bbox
    for name, x, y, sx, sy, yaw in boxes:
        d.polygon([to_px(p) for p in corners(x, y, sx, sy, yaw)], fill=0)  # occupied

    img.save(a.out_prefix + ".pgm")
    name = a.out_prefix.split("/")[-1]
    with open(a.out_prefix + ".yaml", "w") as f:
        f.write(f"image: {name}.pgm\nmode: trinary\nresolution: {res}\n"
                f"origin: [{ox:.3f}, {oy:.3f}, 0]\nnegate: 0\n"
                f"occupied_thresh: 0.65\nfree_thresh: 0.25\n")
    print(f"{len(boxes)} boxes -> {w}x{h} px, origin=({ox:.2f},{oy:.2f}), wrote {a.out_prefix}.pgm/.yaml")


if __name__ == "__main__":
    main()
