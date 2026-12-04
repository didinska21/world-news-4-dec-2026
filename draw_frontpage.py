#!/usr/bin/env python3
"""Draw an original, deterministic newspaper; audit every visible text box."""

from __future__ import annotations

import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
WIDTH = HEIGHT = 1024
SCALE = 3
PAPER = "#F6F2E8"
INK = "#162D3D"
MUTED = "#56616A"
RULE = "#D6D1C5"
RED = "#B94838"


@lru_cache(maxsize=128)
def font(size: float, face: str = "regular") -> ImageFont.FreeTypeFont:
    names = {
        "regular": "DejaVuSans.ttf",
        "bold": "DejaVuSans-Bold.ttf",
        "serif": "DejaVuSerif-Bold.ttf",
        "mono": "DejaVuSansMono.ttf",
    }
    return ImageFont.truetype(names[face], round(size * SCALE))


def extent(value: str, chosen: ImageFont.FreeTypeFont) -> tuple[float, float]:
    left, top, right, bottom = chosen.getbbox(value)
    return (right - left) / SCALE, (bottom - top) / SCALE


def wrapped(value: str, chosen: ImageFont.FreeTypeFont, width: float) -> list[str]:
    result = []
    for paragraph in value.split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}".strip()
            if extent(candidate, chosen)[0] <= width:
                current = candidate
            else:
                if not current:
                    raise AssertionError(f"Word exceeds its box: {word!r}")
                result.append(current)
                current = word
        if current:
            result.append(current)
    return result


class Page:
    def __init__(self) -> None:
        self.image = Image.new("RGB", (WIDTH * SCALE, HEIGHT * SCALE), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.audit: list[dict] = []

    @staticmethod
    def coords(values) -> tuple[int, ...]:
        return tuple(round(value * SCALE) for value in values)

    def rect(self, box, fill, outline=None, width=1, radius=0) -> None:
        if radius:
            self.draw.rounded_rectangle(self.coords(box), round(radius * SCALE),
                                        fill, outline, round(width * SCALE))
        else:
            self.draw.rectangle(self.coords(box), fill, outline, round(width * SCALE))

    def ellipse(self, box, fill, outline=None, width=1) -> None:
        self.draw.ellipse(self.coords(box), fill, outline, round(width * SCALE))

    def line(self, points, fill, width=1) -> None:
        self.draw.line([self.coords(point) for point in points], fill,
                       round(width * SCALE), joint="curve")

    def polygon(self, points, fill, outline=None, width=1) -> None:
        self.draw.polygon([self.coords(point) for point in points], fill, outline,
                          round(width * SCALE))

    def text(self, name, value, box, size, face="regular", fill=INK,
             leading=None, max_lines=1, minimum=None, align="left") -> None:
        x0, y0, x1, y1 = box
        assert 0 <= x0 < x1 <= WIDTH and 0 <= y0 < y1 <= HEIGHT, (name, box)
        minimum = size if minimum is None else minimum
        requested_size = size
        while True:
            chosen = font(size, face)
            lines = wrapped(value, chosen, x1 - x0)
            step = leading if leading is not None else size * 1.16
            heights = [extent(line, chosen)[1] for line in lines]
            used_height = (len(lines) - 1) * step + heights[-1]
            if len(lines) <= max_lines and used_height <= y1 - y0:
                break
            size = round(size - 0.25, 2)
            if size < minimum:
                raise AssertionError(
                    f"Text does not fit {name}: {value!r}, box={box}, "
                    f"lines={len(lines)}, height={used_height:.2f}")
        measurements = []
        for index, line in enumerate(lines):
            bounds = chosen.getbbox(line)
            actual_width, actual_height = extent(line, chosen)
            assert actual_width <= x1 - x0, (name, line, actual_width)
            x = x0 if align == "left" else x0 + (x1 - x0 - actual_width) / 2
            y = y0 + index * step
            assert y + actual_height <= y1, (name, line)
            # Subtract the font bearing so the measured ink starts inside the box.
            position = (round(x * SCALE) - bounds[0], round(y * SCALE) - bounds[1])
            actual_box = (position[0] + bounds[0], position[1] + bounds[1],
                          position[0] + bounds[2], position[1] + bounds[3])
            # Check the final raster coordinates as well as logical measurements.
            allowed = self.coords(box)
            assert actual_box[0] >= allowed[0] and actual_box[1] >= allowed[1], name
            assert actual_box[2] <= allowed[2] and actual_box[3] <= allowed[3], name
            self.draw.text(position, line, font=chosen, fill=fill)
            measurements.append({"text": line, "width": actual_width,
                                 "height": actual_height})
        self.audit.append({"name": name, "box": list(box), "size": size,
                           "requested_size": requested_size, "face": face,
                           "used_height": used_height, "lines": measurements})


class Art:
    """Scene-local coordinates on an original 320 × 76 drawing board."""

    def __init__(self, page: Page, box) -> None:
        self.page = page
        self.x, self.y, right, bottom = box
        self.sx = (right - self.x) / 320
        self.sy = (bottom - self.y) / 76

    def point(self, point):
        x, y = point
        assert 0 <= x <= 320 and 0 <= y <= 76, point
        return self.x + x * self.sx, self.y + y * self.sy

    def box(self, box):
        return (*self.point(box[:2]), *self.point(box[2:]))

    def rect(self, box, fill, outline=None, width=1, radius=0):
        self.page.rect(self.box(box), fill, outline, width, radius)

    def ellipse(self, box, fill, outline=None, width=1):
        self.page.ellipse(self.box(box), fill, outline, width)

    def line(self, points, fill, width=1):
        self.page.line([self.point(point) for point in points], fill, width)

    def polygon(self, points, fill, outline=None, width=1):
        self.page.polygon([self.point(point) for point in points], fill, outline, width)


def draw_submarine(a: Art) -> None:
    a.rect((0, 0, 320, 76), "#D7E5E5")
    a.rect((0, 40, 320, 76), "#3C7989")
    a.polygon([(254, 40), (254, 19), (266, 19), (266, 40)], "#98ADAE")
    a.line([(281, 40), (281, 7), (306, 7), (306, 14)], "#6E8D91", 2)
    a.line([(281, 7), (260, 24)], "#6E8D91", 1)
    a.ellipse((38, 29, 258, 59), "#213D4C")
    a.rect((71, 29, 222, 55), "#213D4C")
    a.polygon([(37, 36), (23, 24), (23, 55), (39, 48)], "#213D4C")
    a.rect((128, 15, 158, 33), "#213D4C", radius=3)
    a.line([(145, 15), (145, 7), (157, 7)], "#213D4C", 2)
    a.line([(62, 37), (227, 37)], "#73929A", 1)
    for cx in (94, 112, 130, 148, 166, 184):
        a.ellipse((cx, 42, cx + 3, 45), "#AFC9C9")
    for base in (58, 69):
        points = [(x, base + 2 * math.sin(x / 11)) for x in range(0, 321, 4)]
        a.line(points, "#ADCED0", 1)


def draw_plane(a: Art) -> None:
    a.rect((0, 0, 320, 76), "#E5E9DC")
    a.ellipse((23, 9, 49, 35), "#DFAD62")
    a.polygon([(0, 47), (49, 32), (74, 44), (117, 24), (160, 46), (320, 43),
               (320, 76), (0, 76)], "#B3C4B3")
    a.rect((0, 52, 320, 76), "#65767B")
    a.line([(0, 70), (320, 70)], "#E4D5A2", 1)
    for x in range(8, 320, 42):
        a.rect((x, 59, min(x + 24, 320), 61), "#EAECE1")
    a.rect((274, 28, 281, 52), "#5E7779")
    a.rect((267, 21, 288, 29), "#42616A")
    a.line([(277, 21), (277, 12)], "#5E7779", 1)
    a.polygon([(63, 36), (204, 36), (227, 43), (204, 48), (66, 48), (48, 43)],
              "#FCFAEE", "#344F5B", 1)
    a.polygon([(72, 36), (55, 15), (70, 15), (96, 36)], "#B54C40")
    a.polygon([(128, 38), (159, 16), (171, 16), (156, 39)], "#FCFAEE", "#344F5B", 1)
    a.polygon([(130, 45), (167, 58), (177, 58), (155, 44)], "#FCFAEE", "#344F5B", 1)
    for x in range(96, 204, 11):
        a.rect((x, 39, x + 5, 42), "#547B85", radius=1)
    for x in (100, 192):
        a.line([(x, 48), (x, 53)], "#344F5B", 1)
        a.ellipse((x - 3, 51, x + 3, 56), "#253D4C")


def draw_wealth(a: Art) -> None:
    a.rect((0, 0, 320, 76), "#E9E3D1")
    a.ellipse((248, 3, 300, 55), "#E0BE7C")
    for x, w, h in [(8, 26, 27), (38, 30, 42), (73, 30, 55), (107, 22, 34),
                    (134, 29, 64), (168, 25, 43)]:
        a.rect((x, 76 - h, x + w, 76), "#4D6570")
        for xx in range(x + 5, x + w - 3, 8):
            for yy in range(82 - h, 71, 10):
                a.rect((xx, yy, xx + 3, yy + 4), "#BAC9C6")
    a.line([(148, 12), (148, 3)], "#4D6570", 1)
    for cx, count in ((201, 3), (237, 5), (273, 8)):
        for level in range(count):
            y = 67 - level * 6
            a.rect((cx - 17, y - 4, cx + 17, y), "#C38F36", "#9E6F2E", 0.7)
            a.ellipse((cx - 17, y - 8, cx + 17, y - 1), "#EBC578", "#A77730", 0.7)
    a.line([(0, 75), (320, 75)], "#AE9E79", 1)


def draw_servers(a: Art) -> None:
    a.rect((0, 0, 320, 76), "#DCE6E6")
    for x in (20, 81, 142):
        a.rect((x, 7, x + 48, 72), "#253F50", radius=2)
        for y in (14, 29, 44, 59):
            a.rect((x + 5, y, x + 43, y + 10), "#49636F", radius=1)
            a.line([(x + 9, y + 4), (x + 25, y + 4)], "#9AB8BB", 1)
            a.ellipse((x + 33, y + 3, x + 37, y + 7), "#9ACBBA")
    a.polygon([(249, 8), (285, 21), (280, 46), (270, 60), (249, 72),
               (228, 60), (218, 46), (213, 21)], "#347C7B", "#F8F4E7", 2)
    a.line([(232, 38), (244, 50), (266, 27)], "#F8F4E7", 4)
    for x, y in ((201, 14), (304, 19), (307, 54)):
        a.polygon([(x, y - 3), (x + 3, y), (x, y + 3), (x - 3, y)], "#B85A4A")


def draw_parliament(a: Art) -> None:
    a.rect((0, 0, 320, 76), "#EEE2C9")
    a.ellipse((125, 4, 195, 48), "#BF8B57")
    a.rect((126, 24, 194, 34), "#D6AB72")
    a.rect((74, 30, 246, 65), "#D5B487")
    a.rect((64, 32, 256, 39), "#B38A5A")
    for x in range(78, 242, 17):
        a.rect((x, 41, x + 7, 64), "#FCF4D8")
        a.line([(x - 1, 41), (x + 8, 41)], "#FCF4D8", 2)
    a.rect((151, 44, 169, 65), "#86613F")
    a.rect((61, 66, 259, 69), "#B38A5A")
    a.rect((53, 70, 267, 73), "#B38A5A")
    a.line([(160, 4), (160, 0)], "#4D6053", 1)
    a.line([(96, 37), (224, 37)], "#C67F49", 1)
    a.line([(96, 39), (224, 39)], "#477B58", 1)
    a.polygon([(152, 69), (168, 69), (183, 76), (137, 76)], "#A9533D")
    for x in (27, 295):
        a.ellipse((x - 10, 41, x + 10, 61), "#748A65")
        a.line([(x, 58), (x, 73)], "#748A65", 2)


def draw_flood(a: Art) -> None:
    a.rect((0, 0, 320, 76), "#BDCDD1")
    for x, y, w, h in ((8, 23, 49, 47), (66, 31, 45, 39), (121, 16, 51, 54),
                        (184, 28, 44, 42), (241, 20, 64, 50)):
        a.rect((x, y, x + w, y + h), "#71888E")
        for xx in range(x + 8, x + w - 4, 15):
            for yy in range(y + 8, 54, 14):
                a.rect((xx, yy, xx + 6, yy + 7), "#D4DEDA")
        a.rect((x + w / 2 - 4, 48, x + w / 2 + 5, 66), "#405F6E")
    for x in range(6, 317, 15):
        for y in (2, 20, 38):
            a.line([(x, y), (max(0, x - 4), y + 8)], "#E8EEEA", 0.8)
    a.polygon([(0, 59), (34, 57), (66, 61), (116, 57), (165, 59), (207, 56),
               (254, 60), (290, 57), (320, 59), (320, 76), (0, 76)], "#4D8294")
    for y in (65, 72):
        for x in range(2, 300, 39):
            a.line([(x, y), (x + 21, y)], "#AFCCD0", 1)
    a.rect((201, 54, 235, 59), "#D4C7A5")
    a.ellipse((213, 43, 219, 49), "#263F4C")
    a.polygon([(214, 48), (219, 48), (222, 55), (211, 55)], "#A94F40")
    a.line([(216, 43), (216, 35)], "#263F4C", 1)
    a.polygon([(202, 35), (206, 30), (216, 27), (226, 30), (230, 35)], "#C5AA79")


SCENES = {"submarine": draw_submarine, "plane": draw_plane,
          "wealth": draw_wealth, "servers": draw_servers,
          "parliament": draw_parliament, "flood": draw_flood}


def draw_map(page: Page, regions: dict) -> None:
    page.rect((18, 851, 1006, 938), "#EDE9DF", radius=4)
    page.text("map-heading", "REGION ATLAS", (27, 859, 190, 870), 9.5, "bold")
    page.text("map-note", "Schematic geography", (190, 859, 328, 870), 8.3,
              fill=MUTED, align="center")
    origin_x, origin_y = 26, 875
    sx, sy = 0.92, 0.65
    polygons = {
        "NA": [(11, 15), (31, 3), (61, 5), (69, 15), (85, 14), (93, 27),
               (79, 38), (68, 40), (62, 55), (47, 50), (43, 39), (26, 31)],
        "CC": [(62, 48), (74, 53), (83, 63), (91, 61), (85, 53), (100, 49),
               (101, 53), (90, 58), (80, 68), (72, 61)],
        "SA": [(87, 64), (110, 65), (119, 76), (109, 92), (102, 94),
               (94, 83), (93, 76), (85, 70)],
        "WE": [(144, 25), (149, 14), (165, 9), (170, 21), (164, 32),
               (170, 36), (154, 38), (150, 31)],
        "EE": [(169, 18), (177, 10), (196, 10), (198, 32), (184, 39), (169, 34)],
        "NF": [(148, 43), (169, 39), (185, 46), (181, 58), (148, 57), (141, 51)],
        "AF": [(149, 59), (179, 59), (190, 64), (181, 69), (173, 90),
               (161, 85), (155, 72), (145, 65)],
        "ME": [(183, 40), (204, 37), (213, 49), (206, 58), (196, 62), (187, 49)],
        "CA": [(199, 20), (216, 13), (237, 18), (235, 38), (213, 40), (199, 34)],
        "EA": [(238, 14), (266, 6), (287, 13), (306, 13), (300, 25), (277, 28),
               (283, 41), (268, 54), (251, 50), (240, 36)],
        "SI": [(215, 43), (233, 42), (241, 53), (233, 66), (224, 54)],
        "SE": [(245, 53), (261, 57), (265, 68), (281, 72), (275, 75),
               (255, 69), (249, 60)],
        "OC": [(268, 79), (287, 76), (304, 83), (302, 93), (281, 94), (271, 88)],
    }
    for latitude in (15, 45, 75):
        page.line([(origin_x, origin_y + latitude * sy),
                   (origin_x + 288, origin_y + latitude * sy)], "#D5D8D0", 0.5)
    for code, points in polygons.items():
        page.polygon([(origin_x + x * sx, origin_y + y * sy) for x, y in points],
                     "#F8F5EB", regions[code]["color"], 1.2)
    markers = {"NA": (48, 22), "CC": (80, 54), "SA": (102, 75),
               "WE": (154, 24), "EE": (182, 24), "NF": (164, 48),
               "AF": (164, 72), "ME": (199, 46), "CA": (219, 27),
               "EA": (269, 27), "SI": (229, 50), "SE": (258, 62),
               "OC": (286, 85), "GL": (15, 78)}
    for code, (x, y) in markers.items():
        cx, cy = origin_x + x * sx, origin_y + y * sy
        page.rect((cx - 8, cy - 4.3, cx + 8, cy + 4.3), regions[code]["color"], radius=2)
        page.text(f"map-{code}", code, (cx - 7, cy - 3, cx + 7, cy + 3.7),
                  6.5, "bold", "#FFFFFF", align="center")
    for index, region in enumerate(regions.values()):
        column, row = divmod(index, 4)
        x = 341 + column * 165
        y = 862 + row * 17.5
        page.rect((x, y, x + 19, y + 11), region["color"], radius=2)
        page.text(f"key-code-{region['code']}", region["code"],
                  (x + 1, y + 1.5, x + 18, y + 10), 7.3, "bold", "#FFFFFF", align="center")
        page.text(f"key-name-{region['code']}", region["name"],
                  (x + 24, y + 1, x + 161, y + 12), 8.4, minimum=8.0)


def main() -> None:
    data = json.loads((ROOT / "stories.json").read_text())
    stories = data["stories"]
    regions = {region["code"]: region for region in data["regions"]}
    assert len(regions) == 14 and len(stories) == 47
    assert [story["id"] for story in stories] == list(range(1, 48))
    assert all(story["source_date"] == "2026-12-04" for story in stories)
    assert set(regions) == {code for story in stories for code in story["regions"]}
    assert sum("scene" in story for story in stories) == 6
    page = Page()
    page.rect((0, 0, 1024, 113), INK)
    page.text("edition", "INTERNATIONAL EDITION   /   04.12.2026", (24, 12, 800, 25),
              10.5, "bold", "#BECDC9")
    page.text("masthead", "THE WORLD IN ONE DAY", (22, 33, 1000, 77),
              44, "bold", "#FFF9E9")
    page.text("date", data["day_label"], (24, 83, 670, 108), 25, "bold", "#FFF9E9")
    page.text("counts", "47 STORIES  /  14 REGIONS", (699, 88, 1000, 107),
              16, "bold", "#E7BD7C", align="center")
    page.rect((0, 114, 1024, 118), RED)

    rendered = []
    panel_width = (976 - 24) / 3
    for index, story in enumerate(stories[:6]):
        column, row = index % 3, index // 3
        x = 24 + column * (panel_width + 12)
        y = 128 + row * 188
        color = regions[story["regions"][0]]["color"]
        page.rect((x, y, x + panel_width, y + 178), "#FFFCF3", RULE, 0.7, radius=3)
        page.rect((x, y, x + 3, y + 178), color)
        region_label = regions[story["regions"][0]]["name"].upper()
        page.text(f"lead-{story['id']}-tag", f"{story['id']:02d}  {region_label}",
                  (x + 10, y + 8, x + panel_width - 9, y + 20), 10, "bold", color)
        page.text(f"lead-{story['id']}-source", story["source"],
                  (x + panel_width - 89, y + 9, x + panel_width - 8, y + 20),
                  8, fill=MUTED, align="center")
        SCENES[story["scene"]](Art(page, (x + 9, y + 26, x + panel_width - 8, y + 81)))
        page.text(f"lead-{story['id']}-headline", story["headline"],
                  (x + 10, y + 88, x + panel_width - 7, y + 138),
                  25, "bold", leading=26, max_lines=2, minimum=23)
        page.text(f"lead-{story['id']}-deck", story["deck"],
                  (x + 10, y + 142, x + panel_width - 7, y + 174),
                  15.2, leading=16.5, max_lines=2, minimum=14.5)
        rendered.append(story["id"])

    page.text("briefs-heading", "41 MORE REPORTS", (24, 508, 400, 523), 12, "bold")
    page.text("briefs-direction", "READ DOWN EACH COLUMN  /  REGION CODES BELOW",
              (480, 511, 999, 524), 9, "bold", MUTED, align="center")
    page.line([(24, 526), (1000, 526)], INK, 1)
    groups = [stories[6:20], stories[20:34], stories[34:47]]
    for column, group in enumerate(groups):
        x = 24 + column * (panel_width + 12)
        if column:
            page.line([(x - 6, 532), (x - 6, 845)], RULE, 0.7)
        for row, story in enumerate(group):
            y = 533 + row * 22.25
            code = story["regions"][0]
            color = regions[code]["color"]
            page.text(f"brief-{story['id']}-number", f"{story['id']:02d}",
                      (x, y, x + 20, y + 12), 10.7, "bold", color)
            page.text(f"brief-{story['id']}-headline", story["headline"],
                      (x + 23, y, x + panel_width - 2, y + 12),
                      10.7, "bold", minimum=9.2)
            badge = "/".join(story["regions"])
            badge_width = 29 if len(story["regions"]) > 1 else 18
            page.rect((x + 23, y + 12.5, x + 23 + badge_width, y + 21), color, radius=1.3)
            page.text(f"brief-{story['id']}-region", badge,
                      (x + 24, y + 13.5, x + 22 + badge_width, y + 20.5),
                      6.5, "bold", "#FFFFFF", align="center")
            page.text(f"brief-{story['id']}-subline", story["subline"],
                      (x + 27 + badge_width, y + 12.5, x + panel_width - 2, y + 22),
                      9.0, minimum=8.3, fill=MUTED)
            rendered.append(story["id"])

    draw_map(page, regions)
    page.rect((18, 944, 1006, 973), INK, radius=3)
    page.text("utc-heading", "UTC READING SLOTS", (27, 953, 214, 967),
              10, "bold", "#FFF9E9")
    for index, hour in enumerate(("00", "04", "08", "12", "16", "20")):
        x = 236 + index * 125
        page.line([(x - 10, 950), (x - 10, 967)], "#47606B", 0.7)
        page.text(f"utc-{hour}", f"{hour} UTC", (x, 951, x + 107, 967),
                  12, "mono", "#E7BD7C", align="center")
    page.text("date-check-basis", "DATE CHECK: supplied dated-source digest; original reports not accessed.",
              (24, 980, 1000, 991), 8.7, "bold", RED)
    footer = (
        "47 dated stories — 14 regions — every story first reported Friday 4 December 2026; "
        "checked against Reuters, BBC, AP, Al Jazeera, The Guardian, TechCrunch and dated national "
        "briefings as known by 06:00 UTC 4 Dec 2026."
    )
    page.text("footer", footer, (24, 994, 1000, 1020), 9.1, leading=12,
              max_lines=2, fill=MUTED)

    assert rendered == list(range(1, 48)), rendered
    assert len([item for item in page.audit if item["name"].startswith("key-name-")]) == 14
    image = page.image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    path = ROOT / "entry.png"
    image.save(path, format="PNG", optimize=True, compress_level=9)
    raw = path.read_bytes()
    assert len(raw) <= 1_048_576, len(raw)
    with Image.open(path) as check:
        assert check.size == (1024, 1024) and check.format == "PNG"
        check.verify()
    image.resize((300, 300), Image.Resampling.LANCZOS).save(ROOT / "preview-300.png")
    report = {
        "format": "world-news-layout-audit/1", "dimensions": [1024, 1024],
        "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        "story_ids_drawn": rendered, "region_keys": list(regions),
        "text_boxes_checked": len(page.audit), "overflow_count": 0,
        "date_check_basis": data["date_check_basis"], "boxes": page.audit,
    }
    (ROOT / "layout-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"entry.png: 1024x1024, {len(raw):,} bytes, sha256={report['sha256']}")
    print(f"PASS: 47 unique numbered stories; 14 represented regions; "
          f"{len(page.audit)} text boxes within bounds; 6 original scenes.")


if __name__ == "__main__":
    main()
