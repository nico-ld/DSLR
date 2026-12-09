import os
import sys
import termios
import tty


def read_key() -> str:
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd, termios.TCSANOW)
        data: bytes = os.read(fd, 3)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)

    match data:
        case b"\033[A" | b"\033OA": return ("UP")
        case b"\033[B" | b"\033OB": return ("DOWN")
        case b"\033[C" | b"\033OC": return ("RIGHT")
        case b"\033[D" | b"\033OD": return ("LEFT")
        case b"\n" | b"\r":         return ("ENTER")
        case b"" | b"\x04" | b"q":  return ("QUIT")
        case b"\033" | b"\033[":    return ("ESCAPE")
        case _: return ("RELOAD")


def wait_key() -> None:
    print(
        "\n\033[?25h\033[2mPress any key to go back to the menu...\033[0m",
        end="",
        flush=True
    )
    read_key()
