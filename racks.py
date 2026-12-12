"""Static rack storage and conveyor geometry for the warehouse scene."""

from math import atan2, degrees, hypot


STEEL = '#263744'
EDGE = '#3E505E'
BRACE = '#4B5F6C'
ORANGE = '#CE692D'
SAFETY = '#E1AB46'
FRAME = '#39474C'
METAL = '#7F9296'


def build_racks(g):
    for aisle in range(1, 15):
        x = (aisle - 7.5) * 5
        _rack(g, x, -1)
        _rack(g, x, 1)
        _sign(g, x, aisle)
        _conveyor(g, x + 0.78, 1, -5.17, 6)
        _conveyor(g, x - 0.78, -1, -11, -6.83)
        _conveyor(g, x - 0.78, -1, -5.17, 6)

    _stock_outer_rows(g)
    for aisle in range(1, 14):
        _stock_back_to_back(g, aisle)


def _rack(g, aisle_x, side):
    front = aisle_x + side * 1.55
    back = aisle_x + side * 2.44
    x = (front + back) / 2

    for y in range(6, 27, 4):
        for upright in (front, back):
            g.box((upright, y, 7), (0.12, 0.13, 14), STEEL)
            g.box((upright, y, 0.035), (0.14, 0.21, 0.07), METAL)
        g.box((front, y, 0.21), (0.128, 0.18, 0.30), SAFETY)
        for z in (0.30, 3.35, 6.35, 9.35, 12.35, 13.78):
            g.box((x, y, z), (0.88, 0.075, 0.075), BRACE)

    diagonal_yaw = degrees(atan2(3.8, back - front))
    diagonal_length = hypot(3.8, back - front)
    for y in range(8, 25, 4):
        g.box((x, y, 13.78), (diagonal_length, 0.045, 0.065), BRACE, yaw=diagonal_yaw)
        g.box((x, y, 13.70), (diagonal_length, 0.045, 0.065), BRACE, yaw=-diagonal_yaw)
        for tier in range(9):
            z = 0.4 + 1.5 * tier
            for rail in (front, back):
                g.box((rail, y, z - 0.07), (0.105, 3.86, 0.14), ORANGE)
                for end in (y - 1.88, y + 1.88):
                    g.box((rail, end, z - 0.07), (0.113, 0.13, 0.165), EDGE)
            for offset in (-1.60, -0.80, 0, 0.80, 1.60):
                g.box((x, y + offset, z - 0.035), (0.86, 0.11, 0.07), EDGE)
            if tier % 3 == 2:
                g.box((x, y, z - 0.18), (diagonal_length, 0.038, 0.045), BRACE, yaw=diagonal_yaw)


def _stock_outer_rows(g):
    for x, side in ((-32.5, -1), (32.5, 1)):
        for bay, y in enumerate(range(7, 26, 2)):
            for tier in range(9):
                if (bay + 3 * tier + side) % 5 < 2:
                    continue
                if side == 1 and y == 13 and tier == 4:
                    continue
                g.cargo((x + side * 2.10, y, 0.4 + 1.5 * tier), (bay + tier) % 2)


def _stock_back_to_back(g, aisle):
    left = (aisle - 7.5) * 5 + 2.10
    right = (aisle + 1 - 7.5) * 5 - 2.10
    for bay, y in enumerate(range(8, 25, 4)):
        for tier in range(9):
            if y == 12 and tier == 4:
                # Keep the retrieval face and the shared space immediately behind it empty.
                positions = ((right, 11),)
            elif (aisle + bay + 2 * tier) % 5 < 2:
                # Shared rack depth permits three staggered pallets across a four-meter bay.
                outer, middle = (left, right) if (aisle + tier) % 2 else (right, left)
                positions = ((outer, y - 1.30), (middle, y), (outer, y + 1.30))
            else:
                positions = ((left, y - 1), (right, y + 1))
            for slot, (x, center_y) in enumerate(positions):
                g.cargo((x, center_y, 0.4 + 1.5 * tier), (aisle + bay + tier + slot) % 2)


def _sign(g, x, aisle):
    g.box((x, 5.12, 4.3), (1.58, 0.14, 1.85), '#F2F2ED')
    for side in (-1, 1):
        end = x + side * .68
        g.box((end, 5.5, 4.3), (0.08, 0.75, 1.66), EDGE)
        g.box((x+side*1.10, 5.92, 4.3), (1.00, 0.12, 0.12), EDGE)
    g.text('CRANE', (x, 5.036, 4.88), 0.23, '#17232D')
    g.text(str(aisle), (x, 5.036, 4.05), 0.91, '#17232D')


def _conveyor(g, x, outside, start, end):
    length = end - start
    center = (start + end) / 2
    g.box((x, center, 0.66), (0.96, length, 0.11), '#252C2E')
    for side in (-1, 1):
        rail = x + side * 0.54
        g.box((rail, center, 0.70), (0.075, length, 0.20), FRAME)
        g.box((rail, center, 0.773), (0.081, length, 0.025), METAL)

    rollers = int(length / 0.28)
    for index in range(rollers):
        y = start + (index + 0.5) * length / rollers
        g.cyl((x, y, 0.728), 0.072, 1.01, METAL, axis='X')

    fence_x = x + outside * 0.68
    for z in (0.32, 0.59, 0.86, 1.14):
        g.box((fence_x, center, z), (0.043, length, 0.033), SAFETY if z > 1 else FRAME)
    supports = int(length / 2) + 1
    for index in range(supports + 1):
        y = start + 0.12 + index * (length - 0.24) / supports
        g.box((x, y, 0.29), (1.10, 0.075, 0.07), FRAME)
        for side in (-1, 1):
            leg = x + side * 0.50
            g.box((leg, y, 0.32), (0.075, 0.075, 0.64), FRAME)
            g.box((leg, y, 0.025), (0.15, 0.13, 0.05), METAL)
        g.box((fence_x, y, 0.57), (0.075, 0.08, 1.14), SAFETY)
        g.box((fence_x, y, 0.028), (0.15, 0.15, 0.055), FRAME)

    g.box((x, start + 0.10, 0.56), (1.16, 0.15, 0.09), SAFETY)
    g.box((x, end - 0.10, 0.56), (1.16, 0.15, 0.09), SAFETY)
