from pathlib import Path

ROOT = Path(__file__).resolve().parent
VIDEO_DIR = ROOT / "database/videos"
FEATURE_DIR = ROOT / "database/features"
INDEX_DIR = ROOT / "database/index"
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}
SCHEMA_VERSION = 1
SAMPLE_FPS = 2
IMAGE_SIZE = 64
PHASH_SIZE = 32
SHOT_THRESHOLD = 0.5
K = 8
SEED = 42
TOP_K = 5
CANDIDATE_LIMIT = 10
WEIGHTS = {"hsv": 0.4, "lbp": 0.3, "phash": 0.3}
