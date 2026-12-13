
import math


def create_heart(cx, cy, scale, samples=2400):
    points = []

    for i in range(samples):
        t = 2 * math.pi * i / samples

        x = 16 * math.sin(t) ** 3
        y = (
            13 * math.cos(t)
            - 5 * math.cos(2 * t)
            - 2 * math.cos(3 * t)
            - math.cos(4 * t)
        )

        points.append((
            cx + x * scale,
            cy - y * scale
        ))

    return points


def scanline_intervals(polygon, y):
    intersections = []

    for i in range(len(polygon)):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % len(polygon)]

        if (y1 <= y < y2) or (y2 <= y < y1):
            x = x1 + (
                (y - y1) * (x2 - x1) / (y2 - y1)
            )
            intersections.append(x)

    intersections.sort()

    return [
        (intersections[i], intersections[i + 1])
        for i in range(0, len(intersections) - 1, 2)
        if intersections[i + 1] > intersections[i]
    ]


def intersect_intervals(first, second):
    result = []

    for a_left, a_right in first:
        for b_left, b_right in second:
            left = max(a_left, b_left)
            right = min(a_right, b_right)

            if right > left:
                result.append((left, right))

    return sorted(result)


def edge_distance(px, py, polygon):
    minimum = float("inf")

    for i in range(len(polygon)):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % len(polygon)]

        dx = x2 - x1
        dy = y2 - y1

        length_sq = dx * dx + dy * dy

        if length_sq == 0:
            continue

        t = (
            (px - x1) * dx + (py - y1) * dy
        ) / length_sq

        t = max(0.0, min(1.0, t))

        nx = x1 + t * dx
        ny = y1 + t * dy

        distance = math.hypot(px - nx, py - ny)
        minimum = min(minimum, distance)

    return minimum
