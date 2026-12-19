"""Lưu trữ JSON nguyên tử và quản lý chữ ký cache đặc trưng/chỉ mục."""

import hashlib
import json
import os
import tempfile
from pathlib import Path


def load_json(path):
    """Đọc tệp JSON và bảo đảm dữ liệu gốc là dict."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp JSON: {target}")
    try:
        content = target.read_text(encoding="utf-8")
        data = json.loads(content)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Tệp JSON không hợp lệ ({target}): {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Nội dung JSON phải là dict: {target}")
    return data


def save_json(path, record):
    """Ghi dict ra JSON theo cơ chế nguyên tử qua tệp tạm rồi os.replace."""
    if not isinstance(record, dict):
        raise ValueError("Dữ liệu ghi JSON phải là dict.")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            json.dump(record, handle, ensure_ascii=False, allow_nan=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def file_sha256(path, chunk_size=65536):
    """Tính mã băm SHA-256 của tệp để kiểm tra toàn vẹn nội dung."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp: {target}")
    digest = hashlib.sha256()
    with target.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def file_fingerprint(path, include_hash=False):
    """Tạo dấu vân tay tệp gồm kích thước, thời gian sửa đổi và tùy chọn SHA-256."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp: {target}")
    stat = target.stat()
    info = {
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
    }
    if include_hash:
        info["sha256"] = file_sha256(target)
    return info


def build_cache_signature(schema_version, feature_params, file_fingerprints):
    """Tạo chữ ký cache từ phiên bản schema, tham số đặc trưng và dấu vân tay nguồn."""
    return {
        "schema_version": schema_version,
        "feature_params": feature_params,
        "files": file_fingerprints,
    }


def load_cache_if_valid(path, expected_signature):
    """Đọc dữ liệu cache nếu tồn tại và khớp chữ ký; trả về None nếu cũ hoặc lỗi."""
    try:
        record = load_json(path)
    except (FileNotFoundError, ValueError):
        return None
    if record.get("signature") != expected_signature:
        return None
    if "data" not in record:
        return None
    return record["data"]


def save_cache(path, signature, data):
    """Lưu dữ liệu cache kèm chữ ký xác thực bằng ghi nguyên tử."""
    save_json(path, {"signature": signature, "data": data})
