from dataclasses import dataclass


_SIDE_WIDTH_RATIO = {
    "bed": 0.85,
    "sofa": 0.90,
    "desk": 0.48,
    "chair": 0.90,
    "bookcase": 0.48,
    "wardrobe": 0.48,
    "plant": 1.0,
}


@dataclass
class Furniture:
    kind: str
    x: int
    y: int
    width: int
    height: int
    rotation: int = 0
    base_width: int = 0
    base_height: int = 0

    def __post_init__(self):
        if self.base_width == 0:
            self.base_width = self.width
        if self.base_height == 0:
            self.base_height = self.height

    def rotate_90(self):
        """Rotate 90 degrees around the item's vertical center axis (Y-axis)."""
        cx = self.x + self.width / 2
        cy = self.y + self.height / 2
        bottom_y = self.y + self.height

        self.rotation = (self.rotation + 90) % 360
        kind_lower = self.kind.lower()

        if kind_lower in ("carpet", "rug"):
            if self.rotation % 180 == 0:
                self.width, self.height = self.base_width, self.base_height
            else:
                self.width = max(40, round(self.base_width * 0.42))
                self.height = max(40, round(self.base_height * 1.6))
            self.x = round(cx - self.width / 2)
            self.y = round(cy - self.height / 2)
        else:
            ratio = _SIDE_WIDTH_RATIO.get(kind_lower, 0.7)
            if self.rotation % 180 == 0:
                self.width = self.base_width
            else:
                self.width = max(24, round(self.base_width * ratio))
            self.height = self.base_height
            self.x = round(cx - self.width / 2)
            self.y = bottom_y - self.height


INITIAL_FURNITURE_LAYOUT = [
    ("Carpet", 340, 420, 321, 61),
    ("Bed", 220, 306, 195, 124),
    ("Sofa", 149, 379, 122, 111),
    ("Desk", 448, 320, 135, 103),
    ("Chair", 497, 374, 46, 67),
    ("Bookcase", 600, 260, 65, 90),
    ("Wardrobe", 675, 230, 65, 120),
    ("Plant", 785, 413, 42, 67),
]


def create_initial_furniture():
    """Return a fresh copy of the original default furniture in the room."""
    return [
        Furniture(kind, x, y, width, height, 0)
        for kind, x, y, width, height in INITIAL_FURNITURE_LAYOUT
    ]



FURNITURE_CATALOG = {
    "Bed": (195, 124),
    "Desk": (135, 103),
    "Chair": (46, 67),
    "Sofa": (122, 111),
    "Wardrobe": (65, 120),
}


def create_furniture(kind, x, y):
    if kind not in FURNITURE_CATALOG:
        raise ValueError(f"Unknown furniture type: {kind}")

    width, height = FURNITURE_CATALOG[kind]
    return Furniture(kind, x, y, width, height)        
        