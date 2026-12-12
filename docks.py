"""Static shipping docks and infeed equipment, in metres."""


def build_docks(g):
    dark = '#303943'
    steel = '#626e78'
    silver = '#aeb8be'
    white = '#e8eceb'
    yellow = '#f3c52e'
    blue = '#1867a9'
    rubber = '#20272c'

    g.text('SHIPMENTS', (0, -17, 0.025), 1.35, white, face='floor')
    for x in (-16, -8, 0, 8, 16):
        g.box((x, -21.1, 4.00), (5.6, 0.50, .49), dark)
        for sign in (-1,1):
            g.box((x+sign*2.45, -21.1, 1.92), (.70,.5,3.84), dark)
        if abs(x) != 8:
            g.box((x, -21.31, 1.89), (4.25, 0.10, 3.7), white)
            for z in (0.45, 0.82, 1.19, 1.56, 1.93, 2.30, 2.67, 3.04, 3.41):
                g.box((x, -21.38, z), (4.1, 0.035, 0.025), silver)
        else:
            g.box((x, -21.52, 3.58), (4.25,.24,.37), blue)
            g.text('D01' if x<0 else 'D02', (x,-21.66,3.58), .25, white)
        for dx in (-2.35, 2.35):
            g.box((x + dx, -21.45, 1.7), (0.22, 0.35, 3.4), rubber)
            g.box((x + dx, -21.65, 0.55), (0.34, 0.26, 1.1), steel)
            g.box((x + dx * 1.3, -24.1, 0.025), (0.10, 5.4, 0.03), yellow)
        g.box((x, -21.43, 4.15), (5.6, 0.22, 0.18), steel)
        g.box((x + 2.7, -21.45, 3.8), (0.14, 0.22, 0.35), rubber)
        g.cyl((x + 2.7, -21.6, 3.87), 0.08, 0.10, '#edb52b', axis='Y')
        g.cyl((x + 2.7, -21.6, 3.70), 0.08, 0.10, '#e35039', axis='Y')

    # Both trailers face outwards; the second shows cargo through its side.
    for x in (-8, 8):
        g.box((x, -28.1, 0.95), (2.55, 12.2, 0.32), rubber)
        g.box((x, -28.1, 3.65), (2.6, 12.3, 0.16), white)
        for y in (-22.2,-34.1):
            for side in (-1,1):
                g.box((x+side*1.29,y,2.32),(.052,.10,2.61),silver)
        for side in (-1,1):
            g.box((x+side*1.3,-28.1,1.12),(.055,12.15,.065),silver)
            for j in range(12):
                g.box((x+side*1.33,-22.45-j,1.15),(.034,.15,.06),yellow)
        for y in range(-33,-22):
            if x == -8:
                g.box((x+1.31,y,2.33),(.025,.035,2.44),'#0D4F86')
        g.box((x - 1.25, -28.1, 2.3), (0.10, 12.1, 2.6), blue)
        if x == -8:
            g.box((x + 1.25, -28.1, 2.3), (0.10, 12.1, 2.6), blue)
        else:
            for y in (-23.5, -32.5):
                g.box((x + 1.25, y, 2.3), (0.10, 3.0, 2.6), blue)
            g.box((x + 1.25, -28.1, 3.35), (0.10, 6.2, 0.5), blue)
            for y in (-26.4, -28.0, -29.6):
                g.cargo((x, y, 1.12), 0 if y == -28.0 else 1)
        for y in (-23.3, -26.3, -29.3, -32.3):
            g.box((x - 1.31, y, 2.3), (0.04, 0.04, 2.5), silver)
        for y in (-23.8, -25.1, -32.3, -33.5):
            for dx in (-1.24, 1.24):
                g.cyl((x + dx, y, 0.62), 0.50, 0.32, rubber, axis='X')
                g.cyl((x + dx * 1.14, y, 0.62), 0.24, 0.04, silver, axis='X')
        g.box((x, -34.25, 2.1), (2.5, 0.08, 2.3), blue)
        for dx in (-1.0, 1.0):
            g.box((x + dx, -34.32, 1.25), (0.35, 0.05, 0.14), '#e44939')
    # Tractor attached to the left trailer, oriented toward -Y.
    g.box((-8, -36.0, 1.15), (2.45, 3.6, 1.25), white)
    g.box((-8, -36.5, 2.2), (2.45, 2.45, 1.3), white)
    g.box((-8, -37.76, 2.35), (2.05, 0.06, 0.75), '#394c5a')
    g.box((-8, -37.83, 1.15), (2.0, 0.08, 0.42), dark)
    g.box((-8,-36.49,2.99),(2.33,2.31,.32),blue)
    g.box((-8,-37.82,1.68),(2.08,.08,.38),dark)
    for row in range(3):
        g.box((-8,-37.87,1.54+row*.13),(1.90,.025,.026),silver)
    for side in (-1,1):
        g.box((-8+side*1.232,-36.92,2.35),(.042,1.42,.77),'#294154')
        g.box((-8+side*1.29,-37.42,2.10),(.3,.10,.15),dark)
        g.box((-8+side*1.42,-37.42,2.35),(.11,.15,.40),dark)
        g.cyl((-8+side*1.31,-36.6,.58),.27,.055,silver,axis='X')
    for dx in (-1.15, 1.15):
        g.cyl((-8 + dx, -36.6, 0.58), 0.5, 0.3, rubber, axis='X')
        g.box((-8 + dx * 0.78, -37.85, 1.28), (0.32, 0.08, 0.18), '#f4e9bf')

    g.text('INFEED', (51, -19.6, 0.025), 1.2, white, face='floor')
    for x in (42, 46, 50, 54, 58):
        for dx in (-0.7, 0.7):
            g.box((x + dx, -11.415, 0.68), (0.12, 9.17, 0.24), steel)
            for y in (-15.5, -12.5, -9.5, -7.2):
                g.box((x + dx, y, 0.34), (0.12, 0.12, 0.68), dark)
        for i in range(27):
            g.cyl((x, -15.85 + i * 0.34, 0.74), 0.06, 1.28, silver, axis='X')
        if x != 50:
            for dx in (-0.95, 0.95):
                g.box((x + dx, -15.8, 1.7), (0.10, 0.10, 2.0), yellow)
            g.box((x, -15.8, 2.7), (2.0, 0.10, 0.10), yellow)
            g.box((x - 0.95, -15.8, 2.15), (0.22, 0.22, 0.28), dark)
    for x, y, kind in ((42, -10.5, 0), (46, -13.5, 1), (54, -10.5, 1), (58, -13.5, 0)):
        g.cargo((x, y, 0.8), kind)
    for x, y, kind in ((43, -18.2, 0), (56, -18.1, 1), (59, -19.0, 0)):
        g.cargo((x, y, 0.0), kind)

    # Separate entry gates are behind the active conveyor ends.
    for x in (43, 58):
        for dx in (-1.2, 1.2):
            g.box((x + dx, -20.9, 1.3), (0.12, 0.12, 2.6), yellow)
        g.box((x, -20.9, 2.6), (2.5, 0.12, 0.12), yellow)
        g.box((x + 1.2, -20.9, 2.95), (0.16, 0.16, 0.42), rubber)
        g.cyl((x + 1.2, -20.9, 3.22), 0.13, 0.18, '#f4ae21')

    # Parked forklift, forks point toward +Y.
    x, y = 62, -18
    g.box((x, y, 0.55), (1.35, 2.35, 0.7), yellow)
    g.box((x, y - 0.85, 1.05), (1.35, 0.55, 0.65), dark)
    for dx in (-0.72, 0.72):
        for dy in (-0.7, 0.7):
            g.cyl((x + dx, y + dy, 0.35), 0.34, 0.22, rubber, axis='X')
        g.box((x + dx * 0.8, y - 0.1, 1.65), (0.08, 0.08, 1.55), dark)
        g.box((x + dx * 0.8, y + 0.8, 1.65), (0.08, 0.08, 1.55), dark)
        g.box((x + dx * 0.65, y + 1.15, 1.35), (0.10, 0.12, 2.45), steel)
        g.box((x + dx * 0.65, y + 1.8, 0.12), (0.13, 1.35, 0.1), steel)
    g.box((x, y + 0.35, 2.43), (1.3, 1.3, 0.10), dark)
    g.box((x, y - 0.15, 1.0), (0.5, 0.5, 0.15), rubber)
