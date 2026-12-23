"""Build local silent test clips. OpenCV only decodes source frames."""

import cv2, json, math, struct
from pathlib import Path


def u(*args):
    return struct.pack(">" + "I" * len(args), *args)


def box(tag, data):
    return u(8 + len(data)) + tag + data


def ue(n):
    value = bin(n + 1)[2:]
    return "0" * (len(value) - 1) + value


def pack(bits):
    bits += "0" * (-len(bits) % 8)
    return int(bits, 2).to_bytes(len(bits) // 8, "big")


def avcc(w, h):
    """Baseline AVC decoder parameters for 16-pixel macroblocks."""
    sps = bytes([103, 66, 192, 30]) + pack(
        ue(0)
        + ue(0)
        + ue(2)
        + ue(1)
        + "0"
        + ue(w // 16 - 1)
        + ue(h // 16 - 1)
        + "11001"
    )
    pps = bytes([104]) + pack("11001110001110001")
    return box(
        b"avcC",
        bytes([1, 66, 192, 30, 255, 225, 0, len(sps)])
        + sps
        + bytes([1, 0, len(pps)])
        + pps,
    )


def pcm(frame, w, h, j):
    """Encode one independent I_PCM picture using limited-range YCbCr 4:2:0."""
    height, width, _ = frame.shape
    raw = memoryview(frame).cast("B")
    columns = [3 * (x * width // w) for x in range(w)]
    rows = [(y * height // h) * width * 3 for y in range(h)]
    out = bytearray(pack("1" + ue(2) + "1" + "0000" + ue(j % 2) + "001" + ue(25)))
    for top in range(0, h, 16):
        for left in range(0, w, 16):
            if top or left:
                out.extend(pack(ue(25)))
            cb = bytearray()
            cr = bytearray()
            for y in range(top, top + 16):
                off = rows[y]
                for x in range(left, left + 16):
                    i = off + columns[x]
                    b, g, r = raw[i], raw[i + 1], raw[i + 2]
                    out.append(16 + ((66 * r + 129 * g + 25 * b + 128) >> 8))
                    if not (x % 2 or y % 2):
                        cb.append(128 + ((-38 * r - 74 * g + 112 * b + 128) >> 8))
                        cr.append(128 + ((112 * r - 94 * g - 18 * b + 128) >> 8))
            out.extend(cb)
            out.extend(cr)
    out.append(128)
    return u(len(out) + 1) + bytes([101]) + out


def movie(w, h, sizes, offsets, duration):
    """MP4 sample table with one sample per chunk and a shortened final frame."""
    matrix = u(65536, 0, 0, 0, 65536, 0, 0, 0, 1 << 30)
    mvhd = box(
        b"mvhd",
        u(0, 0, 0, 1000000, duration, 65536, 1 << 24, 0, 0) + matrix + bytes(24) + u(2),
    )
    tkhd = box(
        b"tkhd", u(7, 0, 0, 1, 0, duration, 0, 0, 0, 0) + matrix + u(w << 16, h << 16)
    )
    mdhd = box(b"mdhd", u(0, 0, 0, 1000000, duration, 0x55C40000))
    hdlr = box(b"hdlr", u(0, 0) + b"vide" + bytes(13))
    vmhd = box(b"vmhd", u(1, 0, 0))
    dinf = box(b"dinf", box(b"dref", u(0, 1) + box(b"url ", u(1))))
    entry = box(
        b"avc1",
        u(0, 1, 0, 0, 0, 0, (w << 16) + h, 72 << 16, 72 << 16, 0)
        + bytes.fromhex("0001")
        + bytes(32)
        + bytes.fromhex("0018ffff")
        + avcc(w, h),
    )
    n = len(sizes)
    stbl = box(b"stsd", u(0, 1) + entry) + box(
        b"stts", u(0, 2, n - 1, 125000, 1, duration - (n - 1) * 125000)
    )
    stbl += (
        box(b"stsc", u(0, 1, 1, 1, 1))
        + box(b"stsz", u(0, 0, n, *sizes))
        + box(b"stco", u(0, n, *offsets))
    )
    return box(
        b"moov",
        mvhd
        + box(
            b"trak",
            tkhd
            + box(
                b"mdia", mdhd + hdlr + box(b"minf", vmhd + dinf + box(b"stbl", stbl))
            ),
        ),
    )


def is_valid_clip(path):
    """Kiểm tra tệp clip đã tồn tại có mở và đọc được ít nhất một khung hình không."""
    target = Path(path)
    if not target.is_file() or target.stat().st_size == 0:
        return False
    cap = cv2.VideoCapture(str(target))
    try:
        if not cap.isOpened():
            return False
        if int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) < 1:
            return False
        ok, _ = cap.read()
        return bool(ok)
    finally:
        cap.release()


def make(item, source_dir=Path("database/videos"), query_dir=Path("data/queries")):
    for key in ("source", "query"):
        name = Path(item[key])
        if name.name != item[key] or name.suffix.lower() != ".mp4":
            raise ValueError("Expected an MP4 filename")
    dest = Path(query_dir) / item["query"]
    if dest.exists():
        if is_valid_clip(dest):
            return
        raise ValueError(
            f"Clip truy vấn đã tồn tại nhưng rỗng hoặc hỏng, hãy kiểm tra hoặc xóa để tạo lại: {dest}"
        )
    src = Path(source_dir) / item["source"]
    if not src.is_file():
        raise FileNotFoundError(f"Không tìm thấy video nguồn: {src}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.mp4")
    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        cap.release()
        raise ValueError(f"Không thể mở video nguồn: {src}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    start = item["start_time"]
    duration = round((item["end_time"] - start) * 1000000)
    count = (duration + 124999) // 125000
    if not math.isfinite(fps) or fps < 8 or count < 2 or start < 0:
        cap.release()
        raise ValueError("Invalid clip interval or input FPS")
    idx = round(start * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    try:
        with tmp.open("wb") as f:
            f.write(box(b"ftyp", b"isom" + u(512) + b"isomiso2avc1"))
            pos = f.tell()
            f.write(box(b"mdat", b""))
            sizes, offsets = [], []
            for j in range(count):
                target = round((start + j / 8) * fps)
                while idx < target:
                    if not cap.grab():
                        raise ValueError("Early EOF")
                    idx += 1
                ok, frame = cap.read()
                if not ok:
                    raise ValueError("Cannot decode frame")
                idx += 1
                height, width, _ = frame.shape
                w, h = (320, 192) if width > height else (192, 320)
                data = pcm(frame, w, h, j)
                offsets.append(f.tell())
                sizes.append(len(data))
                f.write(data)
            end = f.tell()
            f.seek(pos)
            f.write(u(end - pos))
            f.seek(end)
            f.write(movie(w, h, sizes, offsets, duration))
    finally:
        cap.release()
    check = cv2.VideoCapture(str(tmp))
    try:
        if not check.isOpened() or int(check.get(cv2.CAP_PROP_FRAME_COUNT)) != count:
            raise ValueError("Unexpected frame count")
        if not all(check.read()[0] for _ in range(count)):
            raise ValueError("Incomplete clip")
    finally:
        check.release()
    tmp.rename(dest)
    print(dest, count, flush=True)


if __name__ == "__main__":
    for item in json.loads(
        Path("data/ground_truth.json").read_text(encoding="utf-8-sig")
    ):
        make(item)
