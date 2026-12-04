import struct
import zlib


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def encode_png(width, height, pixels, proof_id):
    stride = width * 3
    compressor = zlib.compressobj(level=6)
    body = bytearray()
    for y in range(height):
        body.extend(compressor.compress(b"\0" + pixels[y * stride:(y + 1) * stride]))
    body.extend(compressor.flush())
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"".join((b"\x89PNG\r\n\x1a\n", chunk(b"IHDR", header),
                     chunk(b"tEXt", b"Levelweft\0" + proof_id.encode("ascii")), chunk(b"IDAT", body),
                     chunk(b"IEND", b"")))
