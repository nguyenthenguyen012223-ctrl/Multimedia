"""Tính khoảng cách Hamming giữa hai chuỗi băm cảm nhận pHash."""


def _validate_hash(value, name):
    """Kiểm tra một chuỗi hash chỉ gồm ký tự '0'/'1' và khác rỗng."""
    if not isinstance(value, str):
        raise ValueError(f"{name} phải là chuỗi ký tự.")
    if not value:
        raise ValueError(f"{name} không được rỗng.")
    for ch in value:
        if ch not in ("0", "1"):
            raise ValueError(f"{name} chỉ được chứa ký tự '0' và '1'.")


def hamming_distance(a, b):
    """Tính số vị trí bit khác nhau giữa hai chuỗi pHash cùng độ dài."""
    _validate_hash(a, "Hash thứ nhất")
    _validate_hash(b, "Hash thứ hai")
    if len(a) != len(b):
        raise ValueError("Hai chuỗi hash phải có cùng độ dài.")
    return sum(ch_a != ch_b for ch_a, ch_b in zip(a, b))
