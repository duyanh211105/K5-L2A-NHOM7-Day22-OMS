"""Merge local CVAT 1.1 XML exports and diff primary vs independent annotations.

Usage:
    python -m src.merge_and_review merge-xml \
        --manifest qc/pack_manifest.jsonl \
        --out exports/before/oms.xml \
        --source work/incoming/Phong/phong_job1_oms.xml:d22_wa01.jpg,d22_wa02.jpg,d22_wa03.jpg,d22_wa04.jpg,d22_wa05.jpg \
        --source work/incoming/VA_OMS/annotations.xml:d22_wa06.jpg,d22_wa07.jpg,d22_wa08.jpg,d22_wa09.jpg,d22_wa10.jpg \
        --source work/incoming/An/oms_w11_w20_An.xml:d22_wa11.jpg,d22_wa12.jpg,d22_wa13.jpg,d22_wa14.jpg,d22_wa15.jpg,d22_wa16.jpg,d22_wa17.jpg,d22_wa18.jpg,d22_wa19.jpg,d22_wa20.jpg

    python -m src.merge_and_review diff-oms \
        --primary exports/before/oms.xml \
        --indep work/incoming/An/oms_w08_An.xml:d22_wa08.jpg \
        --indep work/incoming/Phong/phong_double_oms.xml:d22_wa11.jpg,d22_wa13.jpg \
        --indep work/incoming/VA_OMS_Pass2/annotations.xml:d22_wa15.jpg,d22_wa17.jpg \
        --out reports/indep_oms_diff.csv
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import defusedxml.ElementTree as DET

from oms_lab.xmlio import parse_cvat_images


def load_manifest_rows(manifest_path: Path, *, pose_only: bool = False) -> list[dict]:
    rows = [
        json.loads(line)
        for line in manifest_path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]
    if pose_only:
        rows = [row for row in rows if row.get("pose_required") is True]
    return rows


def merge_cvat_xml(
    sources: list[tuple[Path, list[str]]],
    manifest_path: Path,
    out_path: Path,
    *,
    pose_only: bool = False,
) -> int:
    """Merge selected <image> elements from multiple CVAT 1.1 XML files into one."""
    expected_rows = load_manifest_rows(manifest_path, pose_only=pose_only)
    expected_by_name = {row["file_name"]: row for row in expected_rows}

    selected_elements: dict[str, ET.Element] = {}
    for xml_path, image_names in sources:
        tree = DET.parse(xml_path)
        root = tree.getroot()
        by_name = {img.attrib["name"]: img for img in root.findall("image")}
        for name in image_names:
            if name not in by_name:
                raise ValueError(f"{xml_path}: missing requested image {name}")
            if name in selected_elements:
                raise ValueError(f"duplicate image {name} across merge sources")
            selected_elements[name] = copy.deepcopy(by_name[name])

    missing = set(expected_by_name) - set(selected_elements)
    unexpected = set(selected_elements) - set(expected_by_name)
    if missing or unexpected:
        raise ValueError(f"merged images mismatch manifest: missing={sorted(missing)}, unexpected={sorted(unexpected)}")

    out_root = ET.Element("annotations")
    version = ET.SubElement(out_root, "version")
    version.text = "1.1"

    for idx, row in enumerate(expected_rows):
        name = row["file_name"]
        elem = selected_elements[name]
        if int(elem.attrib["width"]) != int(row["width"]) or int(elem.attrib["height"]) != int(row["height"]):
            raise ValueError(f"{name}: dimensions {elem.attrib['width']}x{elem.attrib['height']} != {row['width']}x{row['height']}")
        elem.attrib["id"] = str(idx)
        out_root.append(elem)

    ET.indent(out_root, space="  ")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = b'<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(out_root, encoding="utf-8") + b"\n"
    out_path.write_bytes(xml_bytes)
    return len(expected_rows)


def box_iou(a: dict, b: dict) -> float:
    ax1, ay1, ax2, ay2 = a["bbox"]
    bx1, by1, bx2, by2 = b["bbox"]
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def diff_oms_annotations(
    primary_xml: Path,
    indep_sources: list[tuple[Path, list[str]]],
    iou_threshold: float = 0.5,
) -> list[dict]:
    """Compare primary OMS boxes against independent 2nd-pass OMS boxes."""
    primary_data = parse_cvat_images(primary_xml)
    primary_by_name = {img["name"]: img["boxes"] for img in primary_data["images"]}

    diffs: list[dict] = []
    for xml_path, image_names in indep_sources:
        indep_data = parse_cvat_images(xml_path)
        indep_by_name = {img["name"]: img["boxes"] for img in indep_data["images"]}
        for name in image_names:
            p_boxes = primary_by_name.get(name, [])
            i_boxes = indep_by_name.get(name, [])
            used_i: set[int] = set()
            for pi, pb in enumerate(p_boxes):
                best_j = None
                best_iou = 0.0
                for j, ib in enumerate(i_boxes):
                    if j in used_i:
                        continue
                    score = box_iou(pb, ib)
                    if score >= iou_threshold and score > best_iou:
                        best_iou = score
                        best_j = j
                if best_j is None:
                    diffs.append({
                        "image": name,
                        "kind": "ONLY_IN_PRIMARY",
                        "iou": "0.000",
                        "primary": f"{pb['label']} seat={pb['attributes'].get('seat')} age={pb['attributes'].get('age')} belt={pb['attributes'].get('belt')}",
                        "indep": "",
                    })
                    continue
                used_i.add(best_j)
                ib = i_boxes[best_j]
                mismatches = []
                if pb["label"] != ib["label"]:
                    mismatches.append(f"label:{pb['label']}!={ib['label']}")
                for attr in ("seat", "age", "belt", "can_review"):
                    pv = pb["attributes"].get(attr, "")
                    iv = ib["attributes"].get(attr, "")
                    if pv != iv:
                        mismatches.append(f"{attr}:{pv}!={iv}")
                if mismatches or best_iou < 0.85:
                    diffs.append({
                        "image": name,
                        "kind": "ATTR_OR_IOU_DIFF" if mismatches else "LOW_IOU",
                        "iou": f"{best_iou:.3f}",
                        "primary": f"{pb['label']} {pb['attributes']}",
                        "indep": f"{ib['label']} {ib['attributes']} ({'; '.join(mismatches) or 'iou<0.85'})",
                    })
            for j, ib in enumerate(i_boxes):
                if j not in used_i:
                    diffs.append({
                        "image": name,
                        "kind": "ONLY_IN_INDEP",
                        "iou": "0.000",
                        "primary": "",
                        "indep": f"{ib['label']} seat={ib['attributes'].get('seat')} age={ib['attributes'].get('age')} belt={ib['attributes'].get('belt')}",
                    })
    return diffs


def diff_pose_annotations(
    primary_xml: Path,
    indep_xml: Path,
    image_names: list[str],
    px_threshold: float = 15.0,
) -> list[dict]:
    """Compare primary Pose skeletons against independent 2nd-pass skeletons by seat."""
    p_by_name = {img["name"]: img["poses"] for img in parse_cvat_images(primary_xml)["images"]}
    i_by_name = {img["name"]: img["poses"] for img in parse_cvat_images(indep_xml)["images"]}

    diffs: list[dict] = []
    for name in image_names:
        p_map = {pose["attributes"].get("seat", ""): pose for pose in p_by_name.get(name, [])}
        i_map = {pose["attributes"].get("seat", ""): pose for pose in i_by_name.get(name, [])}
        for seat in sorted(set(p_map) | set(i_map)):
            if seat not in p_map:
                diffs.append({"image": name, "seat": seat, "kind": "ONLY_IN_INDEP", "details": "missing in primary"})
                continue
            if seat not in i_map:
                diffs.append({"image": name, "seat": seat, "kind": "ONLY_IN_PRIMARY", "details": "missing in indep"})
                continue
            p_kps = {kp["id"]: kp for kp in p_map[seat]["points"]}
            i_kps = {kp["id"]: kp for kp in i_map[seat]["points"]}
            kp_notes = []
            for kp_id in range(1, 18):
                pk = p_kps.get(kp_id)
                ik = i_kps.get(kp_id)
                if not pk or not ik:
                    kp_notes.append(f"kp{kp_id}:missing")
                    continue
                if pk["state"] != ik["state"]:
                    kp_notes.append(f"kp{kp_id}:{pk['state']}!={ik['state']}")
                elif pk["state"] != "outside":
                    dist = math.hypot(pk["x"] - ik["x"], pk["y"] - ik["y"])
                    if dist > px_threshold:
                        kp_notes.append(f"kp{kp_id}:dist={dist:.1f}px")
            if kp_notes:
                diffs.append({
                    "image": name,
                    "seat": seat,
                    "kind": "POSE_DIFF",
                    "details": "; ".join(kp_notes),
                })
    return diffs


def _parse_source_spec(spec: str) -> tuple[Path, list[str]]:
    path_str, _, names_str = spec.rpartition(":")
    if not path_str or not names_str:
        raise argparse.ArgumentTypeError(f"expected PATH:img1,img2 got {spec!r}")
    return Path(path_str), [n.strip() for n in names_str.split(",") if n.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Merge local CVAT XMLs and diff independent passes")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_merge = sub.add_parser("merge-xml")
    p_merge.add_argument("--manifest", type=Path, required=True)
    p_merge.add_argument("--out", type=Path, required=True)
    p_merge.add_argument("--pose-only", action="store_true")
    p_merge.add_argument("--source", type=_parse_source_spec, action="append", required=True)

    p_oms = sub.add_parser("diff-oms")
    p_oms.add_argument("--primary", type=Path, required=True)
    p_oms.add_argument("--indep", type=_parse_source_spec, action="append", required=True)
    p_oms.add_argument("--out", type=Path, required=True)

    p_pose = sub.add_parser("diff-pose")
    p_pose.add_argument("--primary", type=Path, required=True)
    p_pose.add_argument("--indep", type=Path, required=True)
    p_pose.add_argument("--images", required=True)
    p_pose.add_argument("--out", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "merge-xml":
        count = merge_cvat_xml(args.source, args.manifest, args.out, pose_only=args.pose_only)
        print(f"merged {count} images -> {args.out}")
        return 0
    if args.cmd == "diff-oms":
        rows = diff_oms_annotations(args.primary, args.indep)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["image", "kind", "iou", "primary", "indep"])
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {len(rows)} OMS diff rows -> {args.out}")
        return 0
    if args.cmd == "diff-pose":
        images = [n.strip() for n in args.images.split(",") if n.strip()]
        rows = diff_pose_annotations(args.primary, args.indep, images)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["image", "seat", "kind", "details"])
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {len(rows)} Pose diff rows -> {args.out}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
