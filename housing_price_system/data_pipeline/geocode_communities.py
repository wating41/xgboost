"""Geocode communities with missing coordinates through Amap.

The command reads communities from PostgreSQL, calls Amap geocoding, and updates
`community.lng`, `community.lat`, and `community.geom`. Ambiguous or failed
results are written to `geocode_review_queue` for manual review.
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from housing_price_system.data_pipeline.amap_client import AmapClient


@dataclass(frozen=True)
class CommunityToGeocode:
    community_id: str
    city_id: str
    city_name: str
    community_name: str
    address: str | None

    @property
    def query_text(self) -> str:
        if self.address:
            return f"{self.address} {self.community_name}"
        return self.community_name


def parse_location(location: str) -> tuple[Decimal, Decimal]:
    lng_text, lat_text = location.split(",", maxsplit=1)
    return Decimal(lng_text), Decimal(lat_text)


def select_best_candidate(payload: dict[str, Any]) -> dict[str, Any] | None:
    geocodes = payload.get("geocodes") or []
    if not geocodes:
        return None
    candidate = geocodes[0]
    if not candidate.get("location"):
        return None
    return candidate


def fetch_pending_communities(database_url: str, city_id: str, limit: int) -> list[CommunityToGeocode]:
    import psycopg

    sql = """
        SELECT c.community_id, c.city_id, city.city_name, c.community_name, c.address
        FROM community c
        JOIN city ON city.city_id = c.city_id
        WHERE c.city_id = %s
          AND (c.geom IS NULL OR c.lng IS NULL OR c.lat IS NULL)
        ORDER BY c.updated_at ASC, c.community_id ASC
        LIMIT %s
    """
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (city_id, limit))
            rows = cur.fetchall()
    return [
        CommunityToGeocode(
            community_id=row[0],
            city_id=row[1],
            city_name=row[2],
            community_name=row[3],
            address=row[4],
        )
        for row in rows
    ]


def update_community_location(
    database_url: str,
    community_id: str,
    lng: Decimal,
    lat: Decimal,
    raw_payload: dict[str, Any],
) -> None:
    import json

    import psycopg

    sql = """
        UPDATE community
        SET lng = %s,
            lat = %s,
            geom = ST_SetSRID(ST_MakePoint(%s, %s), 4326),
            updated_at = now()
        WHERE community_id = %s
    """
    raw_sql = """
        INSERT INTO geocode_review_queue (
            community_id, query_text, provider, status, candidate_payload, reason
        )
        VALUES (%s, %s, 'amap', 'accepted', %s::jsonb, 'auto_geocoded')
    """
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (lng, lat, lng, lat, community_id))
            cur.execute(
                raw_sql,
                (
                    community_id,
                    f"auto:{community_id}",
                    json.dumps(raw_payload, ensure_ascii=False),
                ),
            )


def enqueue_review(
    database_url: str,
    community: CommunityToGeocode,
    payload: dict[str, Any] | None,
    reason: str,
) -> None:
    import json

    import psycopg

    sql = """
        INSERT INTO geocode_review_queue (
            community_id, city_id, query_text, provider, status, candidate_payload, reason
        )
        VALUES (%s, %s, %s, 'amap', 'pending', %s::jsonb, %s)
    """
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                sql,
                (
                    community.community_id,
                    community.city_id,
                    community.query_text,
                    json.dumps(payload or {}, ensure_ascii=False),
                    reason,
                ),
            )


def geocode_communities(
    database_url: str,
    api_key: str,
    city_id: str,
    limit: int,
    dry_run: bool,
    request_interval_seconds: float,
) -> None:
    client = AmapClient(api_key=api_key, request_interval_seconds=request_interval_seconds)
    communities = fetch_pending_communities(database_url, city_id=city_id, limit=limit)
    print(f"pending communities: {len(communities)}")

    success = 0
    review = 0
    for community in communities:
        payload = client.geocode(community.query_text, city=community.city_name)
        candidate = select_best_candidate(payload)
        if not candidate:
            review += 1
            print(f"review: {community.community_id} no_candidate")
            if not dry_run:
                enqueue_review(database_url, community, payload, "no_candidate")
            continue

        lng, lat = parse_location(candidate["location"])
        success += 1
        print(f"ok: {community.community_id} {lng},{lat} {candidate.get('formatted_address', '')}")
        if not dry_run:
            update_community_location(database_url, community.community_id, lng, lat, candidate)

    print(f"success: {success}")
    print(f"review: {review}")
    print(f"dry_run: {dry_run}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Geocode communities with missing coordinates.")
    parser.add_argument("--database-url", default=os.getenv("DATABASE_URL"))
    parser.add_argument("--amap-api-key", default=os.getenv("AMAP_API_KEY"))
    parser.add_argument("--city-id", default="610100")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--request-interval-seconds",
        type=float,
        default=float(os.getenv("AMAP_REQUEST_INTERVAL_SECONDS", "0.25")),
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if not args.database_url:
        raise SystemExit("DATABASE_URL is required.")
    if not args.amap_api_key:
        raise SystemExit("AMAP_API_KEY is required.")
    geocode_communities(
        database_url=args.database_url,
        api_key=args.amap_api_key,
        city_id=args.city_id,
        limit=args.limit,
        dry_run=args.dry_run,
        request_interval_seconds=args.request_interval_seconds,
    )


if __name__ == "__main__":
    main()

