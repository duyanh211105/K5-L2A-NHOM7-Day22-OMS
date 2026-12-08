"""Low-light cabin enhancer and SAM ViT-H tight-box QC assistant (Day 22 Bonus)."""

from __future__ import annotations

import argparse
import csv
import json
from copy import deepcopy
from pathlib import Path
from typing import Callable

import numpy as np
import yaml
from PIL import Image

from oms_lab.match import iou
from oms_lab.schema import iou_pass_threshold
from oms_lab.xmlio import parse_cvat_images, write_images_xml

SegmentFn = Callable[[np.ndarray, list[float]], np.ndarray]
DEFAULT_LOCAL_SAM_HUB = Path("D:/AI/HuggingFace/hub/models--facebook--sam-vit-huge/snapshots")


def enhance_cabin_image(rgb: np.ndarray, gamma: float = 0.45) -> np.ndarray:
    """Lift dark SVIRO cabin shadows while keeping exact image shape and uint8 type."""
    arr = np.asarray(rgb, dtype=np.uint8)
    lifted = np.clip((arr.astype(np.float32) / 255.0) ** gamma * 255.0, 0, 255).astype(np.uint8)
    try:
        import cv2  # optional speed/contrast boost when OpenCV is present

        lab = cv2.cvtColor(lifted, cv2.COLOR_RGB2LAB)
        l_chan, a_chan, b_chan = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        merged = cv2.merge((clahe.apply(l_chan), a_chan, b_chan))
        return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)
    except ImportError:
        return lifted


def mask_to_tight_bbox(mask: np.ndarray) -> list[float] | None:
    """Convert a 2D foreground mask into CVAT [xtl, ytl, xbr, ybr] pixel bounds."""
    ys, xs = np.nonzero(np.asarray(mask, dtype=bool))
    if xs.size == 0:
        return None
    x1, y1, x2, y2 = float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())
    if x2 <= x1 or y2 <= y1:
        return None
    return [x1, y1, x2, y2]


def resolve_sam_source(model_id: str = "facebook/sam-vit-huge") -> str:
    candidate = Path(model_id)
    if candidate.exists():
        return str(candidate)
    if model_id == "facebook/sam-vit-huge" and DEFAULT_LOCAL_SAM_HUB.is_dir():
        snaps = sorted(p for p in DEFAULT_LOCAL_SAM_HUB.iterdir() if (p / "config.json").is_file())
        if snaps:
            return str(snaps[-1])
    return model_id


def build_sam_segmenter(model_id: str = "facebook/sam-vit-huge", device: str | None = None):
    """Build a box/point-prompted SAM ViT-H segmenter reusing per-image embeddings."""
    import torch
    from transformers import SamModel, SamProcessor

    source = resolve_sam_source(model_id)
    local_only = Path(source).exists()
    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    processor = SamProcessor.from_pretrained(source, local_files_only=local_only)
    model = SamModel.from_pretrained(source, local_files_only=local_only).to(dev).eval()
    cache: dict[tuple[int, int, bytes], object] = {}

    def segment(
        rgb: np.ndarray,
        bbox: list[float],
        input_points: list[list[float]] | None = None,
        input_labels: list[int] | None = None,
    ) -> np.ndarray:
        pil = Image.fromarray(rgb)
        key = (rgb.shape[0], rgb.shape[1], rgb[::16, ::16].tobytes())
        if key not in cache:
            img_inputs = processor(pil, return_tensors="pt").to(dev)
            with torch.no_grad():
                emb = model.get_image_embeddings(img_inputs["pixel_values"])
            cache.clear()
            cache[key] = (emb, img_inputs["original_sizes"], img_inputs["reshaped_input_sizes"])
        emb, orig_sizes, reshaped_sizes = cache[key]

        kwargs = {"input_boxes": [[[float(v) for v in bbox]]], "return_tensors": "pt"}
        if input_points:
            kwargs["input_points"] = [[input_points]]
            kwargs["input_labels"] = [[input_labels or [1] * len(input_points)]]
        prompt_inputs = processor(pil, **kwargs).to(dev)
        with torch.no_grad():
            outputs = model(
                image_embeddings=emb,
                input_boxes=prompt_inputs.get("input_boxes"),
                input_points=prompt_inputs.get("input_points"),
                input_labels=prompt_inputs.get("input_labels"),
                multimask_output=True,
            )
        masks = processor.image_processor.post_process_masks(
            outputs.pred_masks.cpu(),
            orig_sizes.cpu(),
            reshaped_sizes.cpu(),
        )[0][0]
        scores = outputs.iou_scores.cpu()[0][0]
        best_idx = int(scores.argmax().item())
        return masks[best_idx].numpy().astype(bool)

    return segment


def audit_xml_with_segmenter(
    *,
    xml_path: Path,
    images_dir: Path,
    thresholds: dict,
    segment_fn: SegmentFn,
    dark_luma_threshold: float = 65.0,
    refined_xml_out: Path | None = None,
) -> dict:
    """Compare CVAT boxes against SAM mask tight bounds on raw or enhanced cabin frames."""
    parsed = parse_cvat_images(xml_path)
    refined_images = deepcopy(parsed["images"])
    rows = []

    for img_idx, image_entry in enumerate(parsed["images"]):
        img_file = images_dir / image_entry["name"]
        if not img_file.is_file():
            continue
        raw_rgb = np.asarray(Image.open(img_file).convert("RGB"), dtype=np.uint8)
        mean_luma = float(raw_rgb.mean())
        enhanced = mean_luma < dark_luma_threshold
        work_rgb = enhance_cabin_image(raw_rgb) if enhanced else raw_rgb

        for box_idx, box in enumerate(image_entry["boxes"]):
            orig_bbox = [float(v) for v in box["bbox"]]
            mask = segment_fn(work_rgb, orig_bbox)
            sam_bbox = mask_to_tight_bbox(mask)
            bar = iou_pass_threshold(sam_bbox or orig_bbox, thresholds) or 0.70
            score = iou(orig_bbox, sam_bbox) if sam_bbox is not None else 0.0
            status = "EMPTY_MASK" if sam_bbox is None else ("OK" if score >= bar else "LOOSE_BOX")
            if sam_bbox is not None:
                refined_images[img_idx]["boxes"][box_idx]["bbox"] = sam_bbox
            rows.append(
                {
                    "image": image_entry["name"],
                    "box_index": box_idx,
                    "label": box["label"],
                    "seat": box["attributes"].get("seat", ""),
                    "mean_luma": round(mean_luma, 2),
                    "clahe_enhanced": enhanced,
                    "orig_bbox": [round(v, 2) for v in orig_bbox],
                    "sam_bbox": [round(v, 2) for v in sam_bbox] if sam_bbox else None,
                    "box_mask_iou": round(score, 4),
                    "iou_bar": bar,
                    "status": status,
                }
            )

    if refined_xml_out is not None:
        write_images_xml(refined_images, refined_xml_out)

    ious = [r["box_mask_iou"] for r in rows if r["sam_bbox"] is not None]
    summary = {
        "n_boxes": len(rows),
        "n_ok": sum(1 for r in rows if r["status"] == "OK"),
        "n_loose": sum(1 for r in rows if r["status"] == "LOOSE_BOX"),
        "n_enhanced_boxes": sum(1 for r in rows if r["clahe_enhanced"]),
        "mean_iou": round(float(np.mean(ious)), 4) if ious else 0.0,
    }
    return {"summary": summary, "rows": rows}


def merge_cvat_xmls(xml_paths: list[Path], out_path: Path) -> int:
    """Merge per-job CVAT 1.1 XML files sorted by image filename and stripped of <meta>."""
    by_name: dict[str, dict] = {}
    for path in xml_paths:
        for img in parse_cvat_images(Path(path))["images"]:
            by_name[img["name"]] = img
    ordered = [by_name[k] for k in sorted(by_name)]
    write_images_xml(ordered, Path(out_path))
    return len(ordered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m src.sam_assist")
    sub = parser.add_subparsers(dest="cmd", required=True)

    enh = sub.add_parser("enhance", help="generate low-light enhanced preview images")
    enh.add_argument("--images", default="data/images")
    enh.add_argument("--prefix", default="d22_wa")
    enh.add_argument("--out", default="work/enhanced_preview")

    aud = sub.add_parser("audit", help="run SAM ViT-H box-tightness QC on a CVAT XML")
    aud.add_argument("--xml", required=True)
    aud.add_argument("--images", default="data/images")
    aud.add_argument("--thresholds", default="config/thresholds.yaml")
    aud.add_argument("--model", default="facebook/sam-vit-huge")
    aud.add_argument("--out", default="reports/sam_bonus")
    aud.add_argument("--write-refined", default="")

    mrg = sub.add_parser("merge", help="merge multiple per-job CVAT XML exports")
    mrg.add_argument("--inputs", nargs="+", required=True)
    mrg.add_argument("--out", required=True)

    args = parser.parse_args(argv)
    if args.cmd == "enhance":
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        count = 0
        for img_path in sorted(Path(args.images).glob(f"{args.prefix}*.jpg")):
            rgb = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.uint8)
            Image.fromarray(enhance_cabin_image(rgb)).save(out_dir / img_path.name, quality=95)
            count += 1
        print(json.dumps({"enhanced_images": count, "out": str(out_dir)}))
        return 0

    if args.cmd == "merge":
        n = merge_cvat_xmls([Path(p) for p in args.inputs], Path(args.out))
        print(json.dumps({"merged_images": n, "out": args.out}))
        return 0

    thr = yaml.safe_load(Path(args.thresholds).read_text(encoding="utf-8"))
    seg = build_sam_segmenter(args.model)
    refined = Path(args.write_refined) if args.write_refined else None
    report = audit_xml_with_segmenter(
        xml_path=Path(args.xml),
        images_dir=Path(args.images),
        thresholds=thr,
        segment_fn=seg,
        refined_xml_out=refined,
    )
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "sam_audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    if report["rows"]:
        with (out_dir / "sam_audit.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(report["rows"][0].keys()))
            writer.writeheader()
            writer.writerows(report["rows"])
    print(json.dumps(report["summary"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
