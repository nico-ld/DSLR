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
        case b"\x1b[A" | b"\x1bOA": return ("UP")
        case b"\x1b[B" | b"\x1bOB": return ("DOWN")
        case b"\n" | b"\r":         return ("ENTER")
        case b"" | b"\x04" | b"q":  return ("QUIT")
        case b"\x1b" | b"\x1b[":    return ("QUIT")
        case _: return ("RELOAD")


def ft_input() -> str:
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    user_input: str = ""

    try:
        tty.setcbreak(fd, termios.TCSANOW)

        while (True):
            data: bytes = os.read(fd, 1)

            if (data in (b"", b"\x04", b"\x03", b"\x1b")):
                return ("")
            if (data in (b"\n", b"\r")):
                return (user_input)
            if (data in (b"\x7f", b"\x08")):
                if (user_input):
                    user_input = user_input[:-1]
                    print("\b \b", end="", flush=True)
                continue

            if (data and 32 <= data[0] <= 126):
                char: str = chr(data[0])
                user_input += char
                print(char, end="", flush=True)

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)

def wait_key() -> None:
    print(
        "\n\033[?25h\033[2mPress any key to go back to the menu...\033[0m",
        end="",
        flush=True
    )
    read_key()
