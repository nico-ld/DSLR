"""main.py - Main file of Outstanding part (the Tui)"""

from time import sleep

from srcs.tui.render.tui import Tui


def main() -> None:
    # Create Tui object
    tui: Tui = Tui()

    tui.add_line("This is more left than LFI")
    tui.add_line("This one love black peoples", justify="right")
    tui.add_line("My jokes are tired", justify="center")
    tui.show()

    sleep(0.5)

    tui.content.clear()

    tui.add_line()
    tui.add_line("This is a new TUI", justify="center")
    tui.add_line()
    tui.show()


if (__name__ == "__main__"):
    main()
