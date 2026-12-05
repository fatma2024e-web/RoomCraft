import math


def draw_dda(surface, color, x1, y1, x2, y2):
    """DDA line drawing algorithm."""
    dx = x2 - x1
    dy = y2 - y1

    steps = int(max(abs(dx), abs(dy)))

    if steps == 0:
        px, py = round(x1), round(y1)
        if 0 <= px < surface.get_width() and 0 <= py < surface.get_height():
            surface.set_at((px, py), color)
        return

    x_increment = dx / steps
    y_increment = dy / steps

    x, y = x1, y1

    for _ in range(steps + 1):
        px = round(x)
        py = round(y)

        if 0 <= px < surface.get_width() and 0 <= py < surface.get_height():
            surface.set_at((px, py), color)

        x += x_increment
        y += y_increment


def draw_polygon_outline(surface, color, vertices, thickness=1):
    """Draw the edges of a polygon using DDA (thickness = 1 or more pixels)."""
    n = len(vertices)
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        for ox in range(thickness):
            for oy in range(thickness):
                draw_dda(surface, color, x1 + ox, y1 + oy, x2 + ox, y2 + oy)


def polygon_fill(surface, color, vertices):
    """Scan-line polygon filling algorithm (even-odd rule)."""
    min_y = min(point[1] for point in vertices)
    max_y = max(point[1] for point in vertices)

    n = len(vertices)

    for y in range(int(min_y), int(max_y) + 1):

        # 1) find where the scan line crosses the polygon edges
        intersections = []

        for i in range(n):
            x1, y1 = vertices[i]
            x2, y2 = vertices[(i + 1) % n]

            if y1 == y2:          # horizontal edge
                continue

            if min(y1, y2) <= y < max(y1, y2):
                x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                intersections.append(x)

        intersections.sort()

        # 2) fill between each pair of intersections
        for i in range(0, len(intersections) - 1, 2):
            start_x = math.ceil(intersections[i])
            end_x = math.floor(intersections[i + 1])

            if end_x >= start_x:
                surface.fill(color, (start_x, y, end_x - start_x + 1, 1))


def flood_fill(surface, x, y, new_color):
    """Scan-line Flood Fill (4-connected). Replaces the color found at (x, y)."""
    width, height = surface.get_width(), surface.get_height()

    if not (0 <= x < width and 0 <= y < height):
        return

    new_color = tuple(new_color)[:3]
    target = tuple(surface.get_at((x, y)))[:3]

    if target == new_color:
        return

    def is_target(px, py):
        return tuple(surface.get_at((px, py)))[:3] == target

    stack = [(x, y)]

    while stack:
        sx, sy = stack.pop()

        if not is_target(sx, sy):
            continue

        # expand to the left and right to get the full horizontal span
        left = sx
        while left > 0 and is_target(left - 1, sy):
            left -= 1

        right = sx
        while right < width - 1 and is_target(right + 1, sy):
            right += 1

        for px in range(left, right + 1):
            surface.set_at((px, sy), new_color)

        # look at the rows above and below the span
        for ny in (sy - 1, sy + 1):
            if 0 <= ny < height:
                in_span = False
                for px in range(left, right + 1):
                    if is_target(px, ny):
                        if not in_span:
                            stack.append((px, ny))
                            in_span = True
                    else:
                        in_span = False
