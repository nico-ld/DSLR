"""main.py - Main file of Outstanding part (the Tui)"""

from srcs.tui.render.tui import Tui


def main() -> None:
    # Create Tui object
    tui: Tui = Tui()

    tui.add_static_line("This is more left than LFI")
    tui.add_static_line("This one love black peoples", justify="right")
    tui.add_static_line("My jokes are tired", justify="center")

    tui.show()


if (__name__ == "__main__"):
    main()
