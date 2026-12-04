from math import ceil, floor

from .errors import InputError
from .geometry import point_distance_squared
from .ink import rgb
from .png import encode_png
from .strokes import intersects

_OFFSETS = ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75))
_MAX_CANDIDATE_PIXELS = 2_000_000


def stamps(a, b, radius, aperture, size):
    # Subdivide long diagonals so that a near-edge crop doesn't scan a huge rectangle.
    start, end = a, b
    count = max(1, ceil(max(abs(end[0] - start[0]), abs(end[1] - start[1])) / 12))
    for i in range(count):
        t = (i + 1) / count
        point = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if intersects(start, point, radius, aperture):
            x_start = max(0, floor(max(aperture.left, min(start[0], point[0]) - radius)))
            x_end = min(size[0], ceil(min(aperture.right, max(start[0], point[0]) + radius)))
            y_start = max(0, floor(max(aperture.top, min(start[1], point[1]) - radius)))
            y_end = min(size[1], ceil(min(aperture.bottom, max(start[1], point[1]) + radius)))
            if x_end > x_start and y_end > y_start:
                yield (x_start, x_end, y_start, y_end)
        start = point


def draw_png(plan, proof_id):
    w, h = plan.width, plan.height
    rect = plan.projection.aperture
    paper = rgb(plan.paper)
    work = 0
    # Each sparse entry holds four opaque RGB samples. Levels overwrite sampled ink in draw order.
    samples = {}
    paper_samples = bytearray(paper * 4)
    for level in plan.levels:
        radius = level.width / 2
        limit_squared = radius * radius
        paint = bytes(rgb(level.color))
        for path in level.paths:
            for a, b in zip(path.points, path.points[1:]):
                for x0, x1, y0, y1 in stamps(a, b, radius, rect, (w, h)):
                    work += (x1 - x0) * (y1 - y0)
                    if work > _MAX_CANDIDATE_PIXELS:
                        raise InputError("sheet", "位图落墨计算超出预算，请减小取景尺寸、画幅或线宽。")
                    for y in range(y0, y1):
                        for x in range(x0, x1):
                            for i, (dx, dy) in enumerate(_OFFSETS):
                                px, py = x + dx, y + dy
                                if not rect.contains(px, py):
                                    continue
                                if point_distance_squared(px, py, *a, *b) <= limit_squared:
                                    address = y * w + x
                                    if address not in samples:
                                        samples[address] = paper_samples.copy()
                                    samples[address][i * 3:i * 3 + 3] = paint
    pixels = bytearray(bytes(paper) * (w * h))
    for address, values in samples.items():
        for channel in range(3):
            pixels[address * 3 + channel] = (sum(values[channel::3]) + 2) // 4
    return encode_png(w, h, pixels, proof_id)
