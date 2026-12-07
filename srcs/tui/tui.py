"""tui.py - Main file of Outstanding part"""

import srcs.tui.render.render as rdr

if (__name__ == "__main__"):
    content: dict[str, str] = {
        "This is a left content": "left",
        "This content is centered": "center",
        "This one vote Bardella": "right"
    }
    rdr.render_tui(content)
