import os
import sys
import termios
import tty


def read_key() -> str:
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd, termios.TCSANOW)
        data = os.read(fd, 3)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)

    match data:
        case b"\x1b[A" | b"\x1bOA": return ("UP")
        case b"\x1b[B" | b"\x1bOB": return ("DOWN")
        case b"\n" | b"\r":         return ("ENTER")
        case b"" | b"\x04" | b"q":  return ("QUIT")
        case b"\x1b" | b"\x1b[":    return ("QUIT")
        case b"r" | b"R":           return ("RELOAD")
    return ("OTHER")


def wait_key() -> None:
    print(
        "\n\033[?25h\033[2mPress any key to go back to the menu...\033[0m",
        end="",
        flush=True
    )
    read_key()
