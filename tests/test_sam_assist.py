from pathlib import Path

import numpy as np
import yaml
from PIL import Image

from oms_lab.xmlio import parse_cvat_images, write_images_xml
from src.sam_assist import (
    audit_xml_with_segmenter,
    enhance_cabin_image,
    mask_to_tight_bbox,
    merge_cvat_xmls,
)

ROOT = Path(__file__).resolve().parents[1]
THR = yaml.safe_load((ROOT / "config/thresholds.yaml").read_text(encoding="utf-8"))


def test_enhance_cabin_image_brightens_shadows_preserving_shape():
    dark = np.full((64, 96, 3), 12, dtype=np.uint8)
    dark[16:48, 20:60] = [28, 18, 14]
    out = enhance_cabin_image(dark)
    assert out.shape == dark.shape
    assert out.dtype == np.uint8
    assert float(out.mean()) > float(dark.mean()) * 2.0


def test_mask_to_tight_bbox_handles_valid_and_empty_masks():
    mask = np.zeros((100, 200), dtype=bool)
    assert mask_to_tight_bbox(mask) is None
    mask[20:81, 30:151] = True
    assert mask_to_tight_bbox(mask) == [30.0, 20.0, 150.0, 80.0]


def test_audit_xml_flags_loose_box_and_writes_refined_xml(tmp_path):
    img_dir = tmp_path / "images"
    img_dir.mkdir()
    canvas = np.full((200, 300, 3), 15, dtype=np.uint8)
    canvas[40:161, 50:171] = [120, 90, 80]
    Image.fromarray(canvas).save(img_dir / "d22_wa01.jpg")

    in_xml = tmp_path / "draft.xml"
    write_images_xml(
        [
            {
                "name": "d22_wa01.jpg",
                "width": 300,
                "height": 200,
                "boxes": [
                    {
                        "label": "person",
                        "bbox": [30.0, 20.0, 200.0, 185.0],
                        "occluded": False,
                        "attributes": {
                            "seat": "S3",
                            "age": "adult",
                            "belt": "unknown",
                            "can_review": "false",
                        },
                    }
                ],
                "poses": [],
            }
        ],
        in_xml,
    )

    seen_luma = []

    def fake_segmenter(rgb: np.ndarray, bbox: list[float]) -> np.ndarray:
        seen_luma.append(float(rgb.mean()))
        mask = np.zeros(rgb.shape[:2], dtype=bool)
        mask[40:161, 50:171] = True
        return mask

    refined_xml = tmp_path / "refined.xml"
    report = audit_xml_with_segmenter(
        xml_path=in_xml,
        images_dir=img_dir,
        thresholds=THR,
        segment_fn=fake_segmenter,
        refined_xml_out=refined_xml,
    )
    assert seen_luma and seen_luma[0] > float(canvas.mean())
    assert report["summary"]["n_boxes"] == 1
    assert report["summary"]["n_loose"] == 1
    row = report["rows"][0]
    assert row["status"] == "LOOSE_BOX"
    assert row["sam_bbox"] == [50.0, 40.0, 170.0, 160.0]

    parsed = parse_cvat_images(refined_xml)
    assert parsed["images"][0]["boxes"][0]["bbox"] == [50.0, 40.0, 170.0, 160.0]
    assert parsed["images"][0]["boxes"][0]["attributes"]["seat"] == "S3"


def test_merge_cvat_xmls_sorts_and_deduplicates(tmp_path):
    xml_a = tmp_path / "job2.xml"
    xml_b = tmp_path / "job1.xml"
    write_images_xml([{"name": "d22_wa06.jpg", "width": 960, "height": 640, "boxes": [], "poses": []}], xml_a)
    write_images_xml([{"name": "d22_wa01.jpg", "width": 960, "height": 640, "boxes": [], "poses": []}], xml_b)
    merged = tmp_path / "merged.xml"
    merge_cvat_xmls([xml_a, xml_b], merged)
    names = [img["name"] for img in parse_cvat_images(merged)["images"]]
    assert names == ["d22_wa01.jpg", "d22_wa06.jpg"]
