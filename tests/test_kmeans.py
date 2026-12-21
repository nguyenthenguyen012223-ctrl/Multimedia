"""Kiểm thử đơn vị cho algorithms/kmeans.py."""

import json
import math
import unittest

from algorithms.kmeans import (
    build_keyframe_vector,
    build_video_index,
    kmeans,
    l2_normalize,
    select_candidates,
)


def _make_frame(hsv_head, lbp_head):
    hsv = list(hsv_head) + [0.0] * (72 - len(hsv_head))
    lbp = list(lbp_head) + [0.0] * (256 - len(lbp_head))
    return {"frame_index": 0, "timestamp": 0.0, "hsv": hsv, "lbp": lbp, "phash": "0" * 64}


class KMeansAlgorithmTests(unittest.TestCase):
    def test_l2_normalize_and_keyframe_vector(self):
        self.assertEqual(l2_normalize([0.0, 0.0, 0.0]), [0.0, 0.0, 0.0])
        unit = l2_normalize([3.0, 4.0])
        self.assertAlmostEqual(unit[0], 0.6)
        self.assertAlmostEqual(unit[1], 0.8)
        self.assertAlmostEqual(math.sqrt(sum(x * x for x in unit)), 1.0)

        frame_a = _make_frame([1.0, 0.0], [2.0, 0.0])
        frame_b = _make_frame([5.0, 0.0], [10.0, 0.0])
        vec_a = build_keyframe_vector(frame_a)
        vec_b = build_keyframe_vector(frame_b)
        self.assertEqual(len(vec_a), 328)
        self.assertEqual(vec_a, vec_b)

    def test_invalid_k_and_vectors(self):
        vectors = [[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]]
        for bad_k in (0, -1, 4, True, 1.5, "2"):
            with self.subTest(k=bad_k), self.assertRaises(ValueError):
                kmeans(vectors, bad_k)

        for bad_vectors in ([], [[]], [[1.0, 2.0], [1.0]], [[float("nan"), 0.0]], [[float("inf"), 0.0]]):
            with self.subTest(vectors=bad_vectors), self.assertRaises(ValueError):
                kmeans(bad_vectors, 1)

        with self.assertRaises(ValueError):
            kmeans(vectors, 2, max_iter=0)

    def test_seed_reproducibility_and_well_separated_clusters(self):
        vectors = [
            [0.0, 0.0],
            [0.1, -0.1],
            [-0.1, 0.1],
            [10.0, 10.0],
            [10.1, 9.9],
            [9.9, 10.1],
        ]
        res1 = kmeans(vectors, k=2, seed=42, max_iter=30)
        res2 = kmeans(vectors, k=2, seed=42, max_iter=30)
        self.assertEqual(res1, res2)
        self.assertEqual(len(res1["centroids"]), 2)
        self.assertEqual(len(set(res1["labels"][:3])), 1)
        self.assertEqual(len(set(res1["labels"][3:])), 1)
        self.assertNotEqual(res1["labels"][0], res1["labels"][3])

    def test_empty_cluster_handling(self):
        # Nhiều điểm trùng nhau ở [0, 0] dễ tạo cụm rỗng khi khởi tạo ngẫu nhiên.
        vectors = [
            [0.0, 0.0],
            [0.0, 0.0],
            [0.0, 0.0],
            [0.0, 0.0],
            [5.0, 5.0],
            [10.0, 10.0],
        ]
        result = kmeans(vectors, k=3, seed=42, max_iter=30)
        self.assertEqual(len(result["centroids"]), 3)
        self.assertEqual(set(result["labels"]), {0, 1, 2})

    def test_video_index_json_roundtrip_and_candidate_selection(self):
        sources = {
            "v_alpha.mp4": {
                "video_id": "v_alpha.mp4",
                "frames": [
                    _make_frame([1.0, 0.0], [1.0, 0.0]),
                    # Frame không phải keyframe mang đặc trưng khác hẳn để kiểm tra không bị dùng fit.
                    _make_frame([0.0, 1.0], [0.0, 1.0]),
                ],
                "keyframe_indices": [0],
                "duration": 2.0,
                "schema_version": 1,
            },
            "v_beta.mp4": {
                "video_id": "v_beta.mp4",
                "frames": [_make_frame([1.0, 0.0], [1.0, 0.0])],
                "keyframe_indices": [0],
                "duration": 2.0,
                "schema_version": 1,
            },
            "v_gamma.mp4": {
                "video_id": "v_gamma.mp4",
                "frames": [_make_frame([0.0, 1.0], [0.0, 1.0])],
                "keyframe_indices": [0],
                "duration": 2.0,
                "schema_version": 1,
            },
            "v_delta.mp4": {
                "video_id": "v_delta.mp4",
                "frames": [_make_frame([0.0, 0.0, 1.0], [0.0, 0.0, 1.0])],
                "keyframe_indices": [0],
                "duration": 2.0,
                "schema_version": 1,
            },
        }

        index = build_video_index(sources, k=3, seed=42)
        reloaded = json.loads(json.dumps(index))

        query = {
            "frames": [
                _make_frame([1.0, 0.0], [1.0, 0.0]),
                _make_frame([1.0, 0.0], [1.0, 0.0]),
            ],
            "keyframe_indices": [0, 1],
        }
        # v_alpha và v_beta cùng khớp 2 lần, hòa điểm xếp theo video_id tăng dần; sau đó bù từ kho.
        candidates = select_candidates(query, reloaded, limit=4)
        self.assertEqual(candidates[:2], ["v_alpha.mp4", "v_beta.mp4"])
        self.assertEqual(len(candidates), 4)
        self.assertEqual(set(candidates), set(sources.keys()))

        # Chỉ chọn đúng 2 ứng viên hàng đầu khi limit=2.
        self.assertEqual(select_candidates(query, reloaded, limit=2), ["v_alpha.mp4", "v_beta.mp4"])

    def test_select_candidates_validation(self):
        with self.assertRaises(ValueError):
            build_video_index({}, k=2)
        index = {"centroids": [[1.0, 0.0]], "postings": {"0": ["a.mp4"]}}
        query = {"frames": [_make_frame([1.0], [1.0])], "keyframe_indices": [0]}
        with self.assertRaises(ValueError):
            select_candidates(query, index, limit=0)
        with self.assertRaises(ValueError):
            select_candidates(query, index, limit=1)


if __name__ == "__main__":
    unittest.main()
