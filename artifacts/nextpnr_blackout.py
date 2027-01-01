"""Auto-generated: reserve defective NAND2 sites before placement."""
BEL_FORMAT = "X{col}Y{row}_NAND2"  # must match the architecture's bel names
DEAD_SITES = [(0, 3), (0, 4), (0, 5), (0, 8), (0, 11), (0, 13), (1, 3), (1, 11), (2, 2), (2, 5), (2, 11), (3, 0), (3, 3), (3, 4), (3, 6), (3, 7), (4, 2), (4, 5), (4, 11), (4, 12), (4, 13), (5, 0), (5, 1), (5, 5), (5, 11), (5, 12), (5, 13), (6, 1), (6, 3), (6, 7), (6, 9), (6, 12), (6, 13), (7, 3), (7, 4), (7, 6), (7, 7), (7, 8), (7, 11), (7, 12), (8, 1), (8, 2), (8, 6), (8, 8), (8, 9), (8, 13), (9, 0), (9, 5), (9, 6), (9, 7), (9, 8), (9, 9), (9, 10), (9, 12), (9, 13), (10, 4), (10, 6), (10, 7), (10, 9), (10, 13), (11, 1), (11, 6), (11, 7), (11, 11), (11, 12), (11, 13), (12, 3), (12, 5), (12, 10), (12, 12), (13, 0), (13, 1), (13, 2), (13, 3), (13, 4), (13, 5), (13, 6), (13, 8), (13, 11), (13, 12), (13, 13)]  # (row, col)


def blackout_dead_sites(ctx):
    known = set(ctx.getBels())
    for row, col in DEAD_SITES:
        bel = BEL_FORMAT.format(row=row, col=col)
        if bel not in known:
            raise RuntimeError("defect map names unknown bel " + bel)
        cell = ctx.createCell("DEFECT_" + bel, ctx.getBelType(bel))
        ctx.bindBel(bel, cell, STRENGTH_LOCKED)


if "ctx" in globals():  # nextpnr injects ctx and STRENGTH_LOCKED
    blackout_dead_sites(ctx)
