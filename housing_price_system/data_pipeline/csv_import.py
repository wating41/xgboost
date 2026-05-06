"""CSV import helpers for communities and transactions.

The importer is intentionally conservative: it validates required columns,
normalizes basic values, and can either dry-run a file or insert rows into
PostgreSQL when a database URL is provided.
"""

from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable


COMMUNITY_REQUIRED_COLUMNS = {
    "community_id",
    "city_id",
    "community_name",
}

TRANSACTION_REQUIRED_COLUMNS = {
    "transaction_id",
    "city_id",
    "source",
    "deal_date",
    "deal_unit_price",
    "area_sqm",
}

CITY_YEARLY_STAT_REQUIRED_COLUMNS = {
    "city_id",
    "stat_year",
}


@dataclass(frozen=True)
class CsvCheckResult:
    path: Path
    row_count: int
    errors: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = [dict(row) for row in reader]
    return headers, rows


def require_columns(headers: Iterable[str], required: set[str]) -> list[str]:
    present = {h.strip() for h in headers}
    return sorted(required - present)


def parse_decimal(value: str | None, field: str, row_no: int, errors: list[str]) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        errors.append(f"row {row_no}: {field} must be numeric, got {value!r}")
        return None


def parse_int(value: str | None, field: str, row_no: int, errors: list[str]) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except ValueError:
        errors.append(f"row {row_no}: {field} must be integer, got {value!r}")
        return None


def parse_bool(value: str | None) -> bool | None:
    if value is None or value == "":
        return None
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y", "有", "是"}:
        return True
    if normalized in {"0", "false", "no", "n", "无", "否"}:
        return False
    return None


def normalize_empty(row: dict[str, str]) -> dict[str, str | None]:
    return {k: (v.strip() if isinstance(v, str) and v.strip() != "" else None) for k, v in row.items()}


def validate_communities(path: Path) -> CsvCheckResult:
    headers, rows = read_csv_rows(path)
    errors: list[str] = []
    missing = require_columns(headers, COMMUNITY_REQUIRED_COLUMNS)
    if missing:
        errors.append(f"missing required columns: {', '.join(missing)}")

    for i, raw in enumerate(rows, start=2):
        row = normalize_empty(raw)
        for col in COMMUNITY_REQUIRED_COLUMNS:
            if not row.get(col):
                errors.append(f"row {i}: {col} is required")
        parse_decimal(row.get("lng"), "lng", i, errors)
        parse_decimal(row.get("lat"), "lat", i, errors)
        parse_int(row.get("build_year"), "build_year", i, errors)

    return CsvCheckResult(path=path, row_count=len(rows), errors=errors)


def validate_transactions(path: Path) -> CsvCheckResult:
    headers, rows = read_csv_rows(path)
    errors: list[str] = []
    missing = require_columns(headers, TRANSACTION_REQUIRED_COLUMNS)
    if missing:
        errors.append(f"missing required columns: {', '.join(missing)}")

    for i, raw in enumerate(rows, start=2):
        row = normalize_empty(raw)
        for col in TRANSACTION_REQUIRED_COLUMNS:
            if not row.get(col):
                errors.append(f"row {i}: {col} is required")
        unit_price = parse_decimal(row.get("deal_unit_price"), "deal_unit_price", i, errors)
        area = parse_decimal(row.get("area_sqm"), "area_sqm", i, errors)
        parse_decimal(row.get("deal_total_price"), "deal_total_price", i, errors)
        parse_int(row.get("room_count"), "room_count", i, errors)
        parse_int(row.get("bathroom_count"), "bathroom_count", i, errors)
        parse_int(row.get("floor_no"), "floor_no", i, errors)
        parse_int(row.get("total_floor"), "total_floor", i, errors)
        parse_int(row.get("build_year"), "build_year", i, errors)
        if unit_price is not None and unit_price <= 0:
            errors.append(f"row {i}: deal_unit_price must be positive")
        if area is not None and area <= 0:
            errors.append(f"row {i}: area_sqm must be positive")

    return CsvCheckResult(path=path, row_count=len(rows), errors=errors)


def validate_city_yearly_stats(path: Path) -> CsvCheckResult:
    headers, rows = read_csv_rows(path)
    errors: list[str] = []
    missing = require_columns(headers, CITY_YEARLY_STAT_REQUIRED_COLUMNS)
    if missing:
        errors.append(f"missing required columns: {', '.join(missing)}")

    numeric_fields = {
        "resident_population",
        "resident_population_delta",
        "births",
        "deaths",
        "natural_population_growth",
        "estimated_net_inflow",
        "estimated_net_inflow_rate",
        "urban_population",
        "urbanization_rate",
        "new_urban_jobs",
        "gdp",
        "gdp_growth_rate",
        "gdp_per_capita",
        "disposable_income",
        "new_home_price_growth_rate",
        "second_hand_home_price_growth_rate",
        "residential_sales_area",
    }

    for i, raw in enumerate(rows, start=2):
        row = normalize_empty(raw)
        for col in CITY_YEARLY_STAT_REQUIRED_COLUMNS:
            if not row.get(col):
                errors.append(f"row {i}: {col} is required")
        parse_int(row.get("stat_year"), "stat_year", i, errors)
        for field in numeric_fields:
            parse_decimal(row.get(field), field, i, errors)

    return CsvCheckResult(path=path, row_count=len(rows), errors=errors)


def import_communities(path: Path, database_url: str) -> int:
    import psycopg

    _, rows = read_csv_rows(path)
    sql = """
        INSERT INTO community (
            community_id, city_id, district_id, area_id, community_name, address,
            lng, lat, geom, build_year, developer, property_company, property_fee,
            plot_ratio, green_ratio, source
        )
        VALUES (
            %(community_id)s, %(city_id)s, %(district_id)s, %(area_id)s, %(community_name)s,
            %(address)s, %(lng)s, %(lat)s,
            CASE
                WHEN %(lng)s IS NULL OR %(lat)s IS NULL THEN NULL
                ELSE ST_SetSRID(ST_MakePoint(%(lng)s::numeric, %(lat)s::numeric), 4326)
            END,
            %(build_year)s, %(developer)s, %(property_company)s, %(property_fee)s,
            %(plot_ratio)s, %(green_ratio)s, %(source)s
        )
        ON CONFLICT (community_id) DO UPDATE SET
            district_id = EXCLUDED.district_id,
            area_id = EXCLUDED.area_id,
            community_name = EXCLUDED.community_name,
            address = EXCLUDED.address,
            lng = EXCLUDED.lng,
            lat = EXCLUDED.lat,
            geom = EXCLUDED.geom,
            build_year = EXCLUDED.build_year,
            developer = EXCLUDED.developer,
            property_company = EXCLUDED.property_company,
            property_fee = EXCLUDED.property_fee,
            plot_ratio = EXCLUDED.plot_ratio,
            green_ratio = EXCLUDED.green_ratio,
            source = EXCLUDED.source,
            updated_at = now()
    """
    payload = [normalize_empty(row) for row in rows]
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, payload)
    return len(payload)


def import_transactions(path: Path, database_url: str) -> int:
    import psycopg

    _, rows = read_csv_rows(path)
    sql = """
        INSERT INTO housing_transaction (
            transaction_id, city_id, community_id, source, source_url, deal_date,
            deal_total_price, deal_unit_price, area_sqm, layout_text, room_count,
            bathroom_count, floor_text, floor_no, total_floor, floor_ratio,
            orientation, decoration, has_elevator, build_year
        )
        VALUES (
            %(transaction_id)s, %(city_id)s, %(community_id)s, %(source)s, %(source_url)s,
            %(deal_date)s, %(deal_total_price)s, %(deal_unit_price)s, %(area_sqm)s,
            %(layout_text)s, %(room_count)s, %(bathroom_count)s, %(floor_text)s,
            %(floor_no)s, %(total_floor)s, %(floor_ratio)s, %(orientation)s,
            %(decoration)s, %(has_elevator)s, %(build_year)s
        )
        ON CONFLICT (transaction_id) DO UPDATE SET
            community_id = EXCLUDED.community_id,
            source_url = EXCLUDED.source_url,
            deal_date = EXCLUDED.deal_date,
            deal_total_price = EXCLUDED.deal_total_price,
            deal_unit_price = EXCLUDED.deal_unit_price,
            area_sqm = EXCLUDED.area_sqm,
            layout_text = EXCLUDED.layout_text,
            room_count = EXCLUDED.room_count,
            bathroom_count = EXCLUDED.bathroom_count,
            floor_text = EXCLUDED.floor_text,
            floor_no = EXCLUDED.floor_no,
            total_floor = EXCLUDED.total_floor,
            floor_ratio = EXCLUDED.floor_ratio,
            orientation = EXCLUDED.orientation,
            decoration = EXCLUDED.decoration,
            has_elevator = EXCLUDED.has_elevator,
            build_year = EXCLUDED.build_year,
            updated_at = now()
    """
    payload = []
    for row in rows:
        normalized = normalize_empty(row)
        normalized["has_elevator"] = parse_bool(normalized.get("has_elevator"))
        payload.append(normalized)
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, payload)
    return len(payload)


def import_city_yearly_stats(path: Path, database_url: str) -> int:
    import psycopg

    _, rows = read_csv_rows(path)
    sql = """
        INSERT INTO city_yearly_stat (
            city_id, stat_year, resident_population, resident_population_delta,
            births, deaths, natural_population_growth, estimated_net_inflow,
            estimated_net_inflow_rate, urban_population, urbanization_rate,
            new_urban_jobs, gdp, gdp_growth_rate, gdp_per_capita,
            disposable_income, new_home_price_growth_rate,
            second_hand_home_price_growth_rate, residential_sales_area,
            source, source_url, published_date
        )
        VALUES (
            %(city_id)s, %(stat_year)s, %(resident_population)s,
            %(resident_population_delta)s, %(births)s, %(deaths)s,
            %(natural_population_growth)s, %(estimated_net_inflow)s,
            %(estimated_net_inflow_rate)s, %(urban_population)s,
            %(urbanization_rate)s, %(new_urban_jobs)s, %(gdp)s,
            %(gdp_growth_rate)s, %(gdp_per_capita)s, %(disposable_income)s,
            %(new_home_price_growth_rate)s, %(second_hand_home_price_growth_rate)s,
            %(residential_sales_area)s, %(source)s, %(source_url)s,
            %(published_date)s
        )
        ON CONFLICT (city_id, stat_year) DO UPDATE SET
            resident_population = EXCLUDED.resident_population,
            resident_population_delta = EXCLUDED.resident_population_delta,
            births = EXCLUDED.births,
            deaths = EXCLUDED.deaths,
            natural_population_growth = EXCLUDED.natural_population_growth,
            estimated_net_inflow = EXCLUDED.estimated_net_inflow,
            estimated_net_inflow_rate = EXCLUDED.estimated_net_inflow_rate,
            urban_population = EXCLUDED.urban_population,
            urbanization_rate = EXCLUDED.urbanization_rate,
            new_urban_jobs = EXCLUDED.new_urban_jobs,
            gdp = EXCLUDED.gdp,
            gdp_growth_rate = EXCLUDED.gdp_growth_rate,
            gdp_per_capita = EXCLUDED.gdp_per_capita,
            disposable_income = EXCLUDED.disposable_income,
            new_home_price_growth_rate = EXCLUDED.new_home_price_growth_rate,
            second_hand_home_price_growth_rate = EXCLUDED.second_hand_home_price_growth_rate,
            residential_sales_area = EXCLUDED.residential_sales_area,
            source = EXCLUDED.source,
            source_url = EXCLUDED.source_url,
            published_date = EXCLUDED.published_date,
            updated_at = now()
    """
    payload = [normalize_empty(row) for row in rows]
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, payload)
    return len(payload)


def print_check(result: CsvCheckResult) -> None:
    print(f"path: {result.path}")
    print(f"rows: {result.row_count}")
    print(f"status: {'ok' if result.ok else 'failed'}")
    for error in result.errors[:50]:
        print(f"- {error}")
    if len(result.errors) > 50:
        print(f"... {len(result.errors) - 50} more errors")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate or import housing CSV files.")
    parser.add_argument("kind", choices=["communities", "transactions", "city-yearly-stats"])
    parser.add_argument("path", type=Path)
    parser.add_argument("--database-url", default=os.getenv("DATABASE_URL"))
    parser.add_argument("--dry-run", action="store_true", help="Validate only; do not write to DB.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.kind == "communities":
        result = validate_communities(args.path)
    elif args.kind == "transactions":
        result = validate_transactions(args.path)
    else:
        result = validate_city_yearly_stats(args.path)

    print_check(result)
    if not result.ok:
        raise SystemExit(1)
    if args.dry_run:
        return
    if not args.database_url:
        raise SystemExit("DATABASE_URL is required unless --dry-run is set.")

    if args.kind == "communities":
        count = import_communities(args.path, args.database_url)
    elif args.kind == "transactions":
        count = import_transactions(args.path, args.database_url)
    else:
        count = import_city_yearly_stats(args.path, args.database_url)
    print(f"imported: {count}")


if __name__ == "__main__":
    main()
