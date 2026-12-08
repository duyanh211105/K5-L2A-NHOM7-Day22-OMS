"""Unit tests for the local CVAT XML merge and independent-pass diff tool."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.merge_and_review import diff_oms_annotations, diff_pose_annotations, merge_cvat_xml


def _write_manifest(path: Path) -> None:
    rows = [
        {"file_name": "d22_wa01.jpg", "width": 960, "height": 640, "pose_required": True},
        {"file_name": "d22_wa02.jpg", "width": 960, "height": 640, "pose_required": False},
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


def test_merge_cvat_xml_combines_sources_and_checks_manifest(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.jsonl"
    _write_manifest(manifest)

    xml1 = tmp_path / "part1.xml"
    xml1.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<annotations><version>1.1</version>'
        '<image id="0" name="d22_wa01.jpg" width="960" height="640">'
        '<box label="person" xtl="10" ytl="20" xbr="110" ybr="220" occluded="0">'
        '<attribute name="seat">S3</attribute>'
        '</box></image></annotations>',
        encoding="utf-8",
    )
    xml2 = tmp_path / "part2.xml"
    xml2.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<annotations><version>1.1</version>'
        '<image id="0" name="d22_wa02.jpg" width="960" height="640">'
        '<box label="child_seat" xtl="50" ytl="60" xbr="200" ybr="300" occluded="0">'
        '<attribute name="seat">S5</attribute>'
        '</box></image></annotations>',
        encoding="utf-8",
    )

    out = tmp_path / "merged.xml"
    count = merge_cvat_xml(
        [(xml1, ["d22_wa01.jpg"]), (xml2, ["d22_wa02.jpg"])],
        manifest,
        out,
    )
    assert count == 2
    text = out.read_text(encoding="utf-8")
    assert 'name="d22_wa01.jpg"' in text
    assert 'name="d22_wa02.jpg"' in text


def test_merge_cvat_xml_rejects_missing_image(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.jsonl"
    _write_manifest(manifest)
    xml1 = tmp_path / "part1.xml"
    xml1.write_text(
        '<annotations><version>1.1</version>'
        '<image id="0" name="d22_wa01.jpg" width="960" height="640"/></annotations>',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="mismatch manifest"):
        merge_cvat_xml([(xml1, ["d22_wa01.jpg"])], manifest, tmp_path / "out.xml")


def test_diff_oms_detects_attribute_mismatch_and_missing_box(tmp_path: Path) -> None:
    primary = tmp_path / "primary.xml"
    primary.write_text(
        '<annotations><version>1.1</version>'
        '<image id="0" name="d22_wa13.jpg" width="960" height="640">'
        '<box label="person" xtl="100" ytl="100" xbr="300" ybr="400" occluded="0">'
        '<attribute name="seat">S3</attribute>'
        '<attribute name="age">child</attribute>'
        '<attribute name="belt">not_fastened</attribute>'
        '<attribute name="can_review">false</attribute>'
        '</box></image></annotations>',
        encoding="utf-8",
    )
    indep = tmp_path / "indep.xml"
    indep.write_text(
        '<annotations><version>1.1</version>'
        '<image id="0" name="d22_wa13.jpg" width="960" height="640">'
        '<box label="person" xtl="100" ytl="100" xbr="300" ybr="400" occluded="0">'
        '<attribute name="seat">S3</attribute>'
        '<attribute name="age">child</attribute>'
        '<attribute name="belt">not_fastened</attribute>'
        '<attribute name="can_review">true</attribute>'
        '</box></image></annotations>',
        encoding="utf-8",
    )
    diffs = diff_oms_annotations(primary, [(indep, ["d22_wa13.jpg"])])
    assert len(diffs) == 1
    assert diffs[0]["kind"] == "ATTR_OR_IOU_DIFF"
    assert "can_review:false!=true" in diffs[0]["indep"]


def test_diff_pose_detects_seat_mismatch(tmp_path: Path) -> None:
    def _skeleton(seat: str) -> str:
        pts = "".join(f'<points label="{i}" points="100,100" outside="0" occluded="0"/>' for i in range(1, 18))
        return f'<skeleton label="person"><attribute name="seat">{seat}</attribute>{pts}</skeleton>'

    primary = tmp_path / "p_pose.xml"
    primary.write_text(
        f'<annotations><version>1.1</version><image id="0" name="d22_wa20.jpg" width="960" height="640">{_skeleton("S5")}</image></annotations>',
        encoding="utf-8",
    )
    indep = tmp_path / "i_pose.xml"
    indep.write_text(
        f'<annotations><version>1.1</version><image id="0" name="d22_wa20.jpg" width="960" height="640">{_skeleton("S3")}</image></annotations>',
        encoding="utf-8",
    )
    diffs = diff_pose_annotations(primary, indep, ["d22_wa20.jpg"])
    assert {(d["seat"], d["kind"]) for d in diffs} == {
        ("S5", "ONLY_IN_PRIMARY"),
        ("S3", "ONLY_IN_INDEP"),
    }
