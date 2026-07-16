from __future__ import annotations

import argparse
from pathlib import Path

from .package import build_packages
from .pipeline import download, prepare


DEFAULT_NODES_URL = "https://map.meshcore.io/api/v1/nodes"
DEFAULT_EUROPE_POLY_URL = "https://download.geofabrik.de/europe.poly"
DEFAULT_GERMANY_POLY_URL = "https://download.geofabrik.de/europe/germany.poly"


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="meshcore-osmand")
    commands = root.add_subparsers(dest="command", required=True)

    fetch = commands.add_parser("fetch", help="Download source data and region polygons")
    fetch.add_argument("--output-dir", type=Path, required=True)
    fetch.add_argument("--nodes-url", default=DEFAULT_NODES_URL)
    fetch.add_argument("--europe-poly-url", default=DEFAULT_EUROPE_POLY_URL)
    fetch.add_argument("--germany-poly-url", default=DEFAULT_GERMANY_POLY_URL)

    convert = commands.add_parser("prepare", help="Validate JSON and write regional OSM files")
    convert.add_argument("--nodes", type=Path, required=True)
    convert.add_argument("--europe-poly", type=Path, required=True)
    convert.add_argument("--germany-poly", type=Path, required=True)
    convert.add_argument("--output-dir", type=Path, required=True)
    convert.add_argument("--manifest", type=Path, required=True)
    convert.add_argument("--minimum-count", type=int, default=100)

    package = commands.add_parser("package", help="Package OBF files and create the OsmAnd plugin")
    package.add_argument("--obf-dir", type=Path, required=True)
    package.add_argument("--output-dir", type=Path, required=True)
    target = package.add_mutually_exclusive_group(required=True)
    target.add_argument("--repository")
    target.add_argument("--base-url")
    package.add_argument("--source-manifest", type=Path, required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "fetch":
        download(args.nodes_url, args.output_dir / "nodes.json", minimum_bytes=10_000)
        download(args.europe_poly_url, args.output_dir / "europe.poly", minimum_bytes=1_000)
        download(args.germany_poly_url, args.output_dir / "germany.poly", minimum_bytes=1_000)
    elif args.command == "prepare":
        prepare(
            args.nodes,
            args.europe_poly,
            args.germany_poly,
            args.output_dir,
            args.manifest,
            minimum_count=args.minimum_count,
        )
    elif args.command == "package":
        build_packages(
            args.obf_dir,
            args.output_dir,
            args.source_manifest,
            repository=args.repository,
            base_url=args.base_url,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
