import argparse

from housing_price_system.data_pipeline.csv_import import main as csv_import_main
from housing_price_system.data_pipeline.geocode_communities import main as geocode_communities_main


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="housing-price-system",
        description="全国房价预测系统本地任务入口",
    )
    subparsers = parser.add_subparsers(dest="command")

    ingest = subparsers.add_parser("ingest", help="导入或采集原始数据")
    ingest_subparsers = ingest.add_subparsers(dest="ingest_command")
    import_csv = ingest_subparsers.add_parser("csv", help="校验或导入小区/成交 CSV")
    import_csv.add_argument("kind", choices=["communities", "transactions", "city-yearly-stats"])
    import_csv.add_argument("path")
    import_csv.add_argument("--database-url")
    import_csv.add_argument("--dry-run", action="store_true")
    geocode = ingest_subparsers.add_parser("geocode-communities", help="使用高德 API 补齐小区坐标")
    geocode.add_argument("--database-url")
    geocode.add_argument("--amap-api-key")
    geocode.add_argument("--city-id", default="610100")
    geocode.add_argument("--limit", type=int, default=20)
    geocode.add_argument("--dry-run", action="store_true")
    geocode.add_argument("--request-interval-seconds", type=float)

    subparsers.add_parser("features", help="生成空间、市场和训练特征")
    subparsers.add_parser("train", help="训练 L3/L4 模型")
    subparsers.add_parser("evaluate", help="评估模型并输出误差分析")
    subparsers.add_parser("serve", help="启动估价 API 服务")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return

    if args.command == "ingest" and args.ingest_command == "csv":
        csv_args = ["csv_import", args.kind, args.path]
        if args.database_url:
            csv_args.extend(["--database-url", args.database_url])
        if args.dry_run:
            csv_args.append("--dry-run")
        import sys

        original_argv = sys.argv
        try:
            sys.argv = csv_args
            csv_import_main()
        finally:
            sys.argv = original_argv
        return

    if args.command == "ingest" and args.ingest_command == "geocode-communities":
        geocode_args = ["geocode_communities"]
        if args.database_url:
            geocode_args.extend(["--database-url", args.database_url])
        if args.amap_api_key:
            geocode_args.extend(["--amap-api-key", args.amap_api_key])
        if args.city_id:
            geocode_args.extend(["--city-id", args.city_id])
        geocode_args.extend(["--limit", str(args.limit)])
        if args.dry_run:
            geocode_args.append("--dry-run")
        if args.request_interval_seconds is not None:
            geocode_args.extend(["--request-interval-seconds", str(args.request_interval_seconds)])
        import sys

        original_argv = sys.argv
        try:
            sys.argv = geocode_args
            geocode_communities_main()
        finally:
            sys.argv = original_argv
        return

    raise SystemExit(
        f"Command '{args.command}' is reserved but not implemented yet. "
        "See housing_price_system/README.md and 全国房价预测系统_TODO.md."
    )


if __name__ == "__main__":
    main()
