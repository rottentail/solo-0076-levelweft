from html import escape


def coord(value):
    return f"{value:.8f}".rstrip("0").rstrip(".")


def path_data(path):
    points = path.points[:-1] if path.closed else path.points
    moves = " ".join(f"{coord(x)},{coord(y)}" for x, y in points)
    return f"M{moves}{' Z' if path.closed else ''}"


def draw_svg(plan, title, proof_id):
    w, h = plan.width, plan.height
    rect = plan.projection.aperture
    clip = (f'<rect x="{coord(rect.left)}" y="{coord(rect.top)}" '
            f'width="{coord(rect.width)}" height="{coord(rect.height)}"/>')
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
            f'<title>{escape(title)}</title>', f'<desc>等纹图版 {proof_id}</desc>',
            f'<defs><clipPath id="aperture">{clip}</clipPath></defs>',
            f'<rect width="{w}" height="{h}" fill="{plan.paper}"/>',
            '<g clip-path="url(#aperture)" fill="none" stroke-linejoin="round" stroke-linecap="round">']
    for i, level in enumerate(plan.levels):
        if level.paths:
            commands = " ".join(map(path_data, level.paths))
            body.append(f'<path data-level="{i}" stroke="{level.color}" stroke-width="{coord(level.width)}" d="{commands}"/>')
    return "\n".join([*body, "</g>", "</svg>", ""])
