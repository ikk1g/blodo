# The name column (icons left out) down to the foot of the view, seen in the pictures of each program.
for _p, _r in {"blodo": (256, 125, 500, 615), "dolphin": (230, 114, 500, 626), "nautilus": (322, 96, 420, 644), "thunar": (198, 131, 420, 609),
               "nemo": (192, 136, 500, 604), "pcmanfm-qt": (185, 184, 450, 556), "cosmic": (358, 120, 500, 620)}.items():
    NAMES[_p, "list"] = _r
    # The strip at the right edge, where a scroll bar is or fades: the same for all.
    BARS[_p, "list"] = BARS[_p, "search"] = BARS[_p, "photos"] = (1258, 90, 22, 710)
