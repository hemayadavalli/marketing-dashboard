"""
Sets up SQLite database: loads 3 platform CSVs and creates a unified_ads table.
Run once before starting the Dash app.
"""

import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent / "ads_data.db"
DATA_DIR = Path(__file__).parent


def load_csv(conn: sqlite3.Connection, csv_file: str, table_name: str) -> None:
    df = pd.read_csv(DATA_DIR / csv_file)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    print(f"  Loaded {len(df):,} rows into [{table_name}]")


def create_unified_table(conn: sqlite3.Connection) -> None:
    conn.execute("DROP TABLE IF EXISTS unified_ads")
    conn.execute("""
        CREATE TABLE unified_ads AS

        -- Facebook Ads
        SELECT
            date,
            'Facebook' AS platform,
            campaign_id,
            campaign_name,
            ad_set_id      AS ad_group_id,
            ad_set_name    AS ad_group_name,
            impressions,
            clicks,
            spend,
            conversions,
            video_views,
            ROUND(CAST(clicks AS REAL) / NULLIF(impressions, 0), 6) AS ctr,
            ROUND(spend / NULLIF(clicks, 0), 4)                     AS cpc,
            NULL  AS conversion_value,
            engagement_rate,
            reach,
            frequency,
            NULL  AS likes,
            NULL  AS shares,
            NULL  AS comments,
            NULL  AS video_watch_25,
            NULL  AS video_watch_50,
            NULL  AS video_watch_75,
            NULL  AS video_watch_100
        FROM facebook_ads

        UNION ALL

        -- Google Ads
        SELECT
            date,
            'Google' AS platform,
            campaign_id,
            campaign_name,
            ad_group_id,
            ad_group_name,
            impressions,
            clicks,
            cost           AS spend,
            conversions,
            NULL           AS video_views,
            ctr,
            avg_cpc        AS cpc,
            conversion_value,
            NULL           AS engagement_rate,
            NULL           AS reach,
            NULL           AS frequency,
            NULL           AS likes,
            NULL           AS shares,
            NULL           AS comments,
            NULL           AS video_watch_25,
            NULL           AS video_watch_50,
            NULL           AS video_watch_75,
            NULL           AS video_watch_100
        FROM google_ads

        UNION ALL

        -- TikTok Ads
        SELECT
            date,
            'TikTok' AS platform,
            campaign_id,
            campaign_name,
            adgroup_id     AS ad_group_id,
            adgroup_name   AS ad_group_name,
            impressions,
            clicks,
            cost           AS spend,
            conversions,
            video_views,
            ROUND(CAST(clicks AS REAL) / NULLIF(impressions, 0), 6) AS ctr,
            ROUND(cost / NULLIF(clicks, 0), 4)                      AS cpc,
            NULL           AS conversion_value,
            NULL           AS engagement_rate,
            NULL           AS reach,
            NULL           AS frequency,
            likes,
            shares,
            comments,
            video_watch_25,
            video_watch_50,
            video_watch_75,
            video_watch_100
        FROM tiktok_ads
    """)

    count = conn.execute("SELECT COUNT(*) FROM unified_ads").fetchone()[0]
    print(f"  Created [unified_ads] with {count:,} rows")


def main() -> None:
    print(f"Building SQLite database at: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)

    print("Loading platform tables...")
    load_csv(conn, "01_facebook_ads.csv", "facebook_ads")
    load_csv(conn, "02_google_ads.csv",   "google_ads")
    load_csv(conn, "03_tiktok_ads.csv",   "tiktok_ads")

    print("Creating unified table...")
    create_unified_table(conn)

    conn.commit()
    conn.close()
    print("Done.")


if __name__ == "__main__":
    main()
