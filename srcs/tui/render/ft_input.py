import os
import select
import sys
import termios
import tty


def _read_escape(fd: int) -> str:
    """Read the rest of an escape sequence ("" if it was a lone ESC)"""
    if (not select.select([fd], [], [], 0.05)[0]):
        return ("")
    seq: str = os.read(fd, 1).decode(errors="ignore")
    if (seq in ("[", "O")):
        while (select.select([fd], [], [], 0.05)[0]):
            c: str = os.read(fd, 1).decode(errors="ignore")
            seq += c
            if (c.isalpha() or c == "~"):
                break
    return (seq)


def _write(s: str) -> None:
    sys.stdout.write(s)
    sys.stdout.flush()


def _back(n :int) -> None:
    if (n > 0):
        _write(f"\033[{n}D")



def ft_input(max_len: int = 0) -> str:
    """Single-line editor: returns the text, or "" if cancelled (Esc)"""
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    text: str = ""
    pos: int = 0

    try:
        tty.setcbreak(fd, termios.TCSANOW)

        while (True):
            data: bytes = os.read(fd, 1)

            if (data in (b"", b"\x04")):
                return ("")
            elif (data in (b"\n", b"\r")):
                return (text)

            # Decode the key (escape sequence included) to a name
            key: str = ""
            if (data == b"\x1b"):
                match _read_escape(fd):
                    case (""): return ("")
                    case ("[C" | "OC"): key = "RIGHT"
                    case ("[D" | "OD"): key = "LEFT"
                    case ("[H" | "OH" | "[1~" | "[7~"): key = "HOME"
                    case ("[F" | "OF" | "[4~" | "[8~"): key = "END"
                    case ("[3~"):               key = "DELETE"
            elif (data == b"\x01"):             key = "HOME"   # Ctrl-A
            elif (data == b"\x05"):             key = "END"    # Ctrl-E
            elif (data in (b"\x7f", b"\x08")):  key = "BACKSPACE"
            elif (32 <= data[0] <= 126):        key = chr(data[0])

            # Apply it. Only the part after the cursor is redrawn.
            # (a space erases the removed char: "\033[K" would eat the border)
            if (key == "LEFT" and pos > 0):
                _back(1)
                pos -= 1
            elif (key == "RIGHT" and pos < len(text)):
                _write("\033[C")
                pos += 1
            elif (key == "HOME"):
                _back(pos)
                pos = 0
            elif (key == "END" and pos < len(text)):
                _write(f"\033[{len(text) - pos}C")
                pos = len(text)
            elif (key == "BACKSPACE" and pos > 0):
                text = text[:pos - 1] + text[pos:]
                pos -= 1
                _back(1)
                _write(text[pos:] + " ")
                _back(len(text) - pos + 1)
            elif (key == "DELETE" and pos < len(text)):
                text = text[:pos] + text[pos + 1:]
                _write(text[pos:] + " ")
                _back(len(text) - pos + 1)
            elif (len(key) == 1 and key.isprintable()):
                if (max_len and len(text) >= max_len):
                    continue
                text = text[:pos] + key + text[pos:]
                pos += 1
                _write(text[pos - 1:])
                _back(len(text) - pos)

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
