import functools
import http.server
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def make_icon_png(path: str, size: int) -> None:
    w, h = size, size
    scale = size / 128.0
    rows = []
    for y in range(h):
        row = bytearray([0])
        sy = y / scale
        for x in range(w):
            sx = x / scale
            r, g, b, a = 12, 15, 28, 255
            if sx < 40 and sy < 40:
                if (int(sx // 10) + int(sy // 10)) % 2 == 0:
                    r, g, b = 241, 245, 249
                else:
                    r, g, b = 30, 41, 59
            if 52 <= sx <= 76 and 28 <= sy <= 104:
                r, g, b = 220, 38, 38
            if 32 <= sx <= 96 and 86 <= sy <= 98:
                r, g, b = 239, 68, 68
            if 28 <= sx <= 100 and 24 <= sy <= 34:
                r, g, b = 248, 250, 252
            if 58 <= sx <= 70 and 50 <= sy <= 68:
                r, g, b = 250, 204, 21
            if (34 <= sx <= 48 or 80 <= sx <= 94) and (36 <= sy <= 52 or 72 <= sy <= 90):
                r, g, b = 15, 23, 42
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def ensure_icons() -> None:
    make_icon_png(os.path.join(ROOT, "icon.png"), 128)
    make_icon_png(os.path.join(ROOT, "icon-192.png"), 192)
    make_icon_png(os.path.join(ROOT, "icon-512.png"), 512)


def main() -> None:
    ensure_icons()
    handler = functools.partial(NoCacheHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8793), handler)
    print("F1 Drift 3D server listening on http://0.0.0.0:8793/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
