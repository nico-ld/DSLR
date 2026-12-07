"""tui.py - Main file of Outstanding part"""

import srcs.tui.render.render as rdr

if (__name__ == "__main__"):
    hello: str = "Hello world"
    rdr.write_line(hello)

    print(hello[:5])
