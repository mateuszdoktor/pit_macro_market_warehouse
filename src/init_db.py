import logging
import os

import psycopg
from dotenv import load_dotenv
from psycopg.errors import Error

from config import BASE_DIR

logger = logging.getLogger(__name__)

load_dotenv(dotenv_path=BASE_DIR / ".env")

SQL_DIR = BASE_DIR / "sql"
SQL_SEED_DIR = SQL_DIR / "seed"
SQL_DDL_DIR = SQL_DIR / "ddl"
SQL_DDL_RAW_DIR = SQL_DIR / "ddl" / "01_raw"
SQL_DDL_CORE_DIR = SQL_DIR / "ddl" / "02_core"

DIRS = [SQL_DDL_DIR, SQL_DDL_RAW_DIR, SQL_DDL_CORE_DIR, SQL_SEED_DIR]


def init_db():
    db_url = os.environ["DB_PSYCOPG_URL"]

    with psycopg.connect(db_url) as conn, conn.cursor() as cur:
        for sql_dir in DIRS:
            scripts = list(sql_dir.glob("*.sql"))
            sorted_scripts = sorted(scripts)
            logger.info("Running SQL directory: %s", sql_dir.relative_to(BASE_DIR))
            for script in sorted_scripts:
                try:
                    sql = script.read_text(encoding="UTF-8")
                    cur.execute(sql)
                except Error:
                    logger.exception("Failed to process script: %s", script.name)
                    raise
                else:
                    logger.info("Processed script: %s", script.name)

        conn.commit()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
