"""Command-line entry point for VideoRetrieval."""

import argparse
import json

import config
import retrieval


def main(argv=None):
    parser = argparse.ArgumentParser(description="Tìm và định vị đoạn video.")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--build-index", action="store_true")
    action.add_argument("--query", metavar="VIDEO")
    action.add_argument("--gui", action="store_true")
    parser.add_argument("--video-dir", default=config.VIDEO_DIR)
    parser.add_argument("--top-k", type=int, default=config.TOP_K)
    parser.add_argument("--no-index", action="store_true")
    parser.add_argument("--mode", choices=("original", "similar"), default="original",
                        help="Chế độ truy vấn video gốc hoặc video tương tự")
    args = parser.parse_args(argv)
    try:
        if args.gui:
            import interface

            if not hasattr(interface, "run_gui"):
                raise RuntimeError("Thiếu interface.run_gui")
            interface.run_gui(retrieval.build_index, retrieval.search)
            return
        if args.build_index:
            result = retrieval.build_index(args.video_dir)
        else:
            result = retrieval.search(args.query, args.video_dir, args.top_k,
                                      use_index=not args.no_index, mode=args.mode)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
