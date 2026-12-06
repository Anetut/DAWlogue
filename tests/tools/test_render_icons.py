import struct

from tools.render_icons import pack_ico


def test_an_ico_lists_each_png_and_where_it_starts() -> None:
    pngs = {16: b"small", 256: b"large png"}
    ico = pack_ico(pngs)
    assert struct.unpack_from("<HHH", ico) == (0, 1, 2)
    small = struct.unpack_from("<BBBBHHII", ico, 6)
    large = struct.unpack_from("<BBBBHHII", ico, 22)
    assert small == (16, 16, 0, 0, 1, 32, 5, 38)
    assert large == (0, 0, 0, 0, 1, 32, 9, 43)  # 0 stands for 256
    assert ico[38:43] == b"small"
    assert ico[43:] == b"large png"
