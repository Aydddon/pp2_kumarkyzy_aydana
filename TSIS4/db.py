import psycopg2
from psycopg2.extras import RealDictCursor

from database_config import DB_CONFIG


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS players (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS game_sessions (
    id SERIAL PRIMARY KEY,
    player_id INTEGER NOT NULL REFERENCES players(id),
    score INTEGER NOT NULL,
    level_reached INTEGER NOT NULL,
    played_at TIMESTAMP NOT NULL DEFAULT NOW()
);
"""


class LeaderboardDB:
    def __init__(self):
        self.last_error = ""

    def _connect(self):
        return psycopg2.connect(**DB_CONFIG, connect_timeout=3)

    def initialize(self):
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(SCHEMA_SQL)
            self.last_error = ""
            return True
        except Exception as error:
            self.last_error = str(error)
            return False

    def personal_best(self, username):
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT COALESCE(MAX(gs.score), 0)
                        FROM game_sessions gs
                        JOIN players p ON p.id = gs.player_id
                        WHERE p.username = %s
                        """,
                        (username,),
                    )
                    score = cursor.fetchone()[0]

            self.last_error = ""
            return int(score)
        except Exception as error:
            self.last_error = str(error)
            return None

    def save_result(self, username, score, level_reached):
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO players (username)
                        VALUES (%s)
                        ON CONFLICT (username)
                        DO UPDATE SET username = EXCLUDED.username
                        RETURNING id
                        """,
                        (username,),
                    )
                    player_id = cursor.fetchone()[0]

                    cursor.execute(
                        """
                        INSERT INTO game_sessions
                            (player_id, score, level_reached)
                        VALUES (%s, %s, %s)
                        """,
                        (player_id, score, level_reached),
                    )

                    cursor.execute(
                        """
                        SELECT MAX(score)
                        FROM game_sessions
                        WHERE player_id = %s
                        """,
                        (player_id,),
                    )
                    best_score = cursor.fetchone()[0] or 0

            self.last_error = ""
            return int(best_score)
        except Exception as error:
            self.last_error = str(error)
            return None

    def top_scores(self, limit=10):
        try:
            with self._connect() as connection:
                with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(
                        """
                        SELECT
                            p.username,
                            gs.score,
                            gs.level_reached,
                            gs.played_at
                        FROM game_sessions gs
                        JOIN players p ON p.id = gs.player_id
                        ORDER BY
                            gs.score DESC,
                            gs.level_reached DESC,
                            gs.played_at DESC
                        LIMIT %s
                        """,
                        (limit,),
                    )
                    rows = cursor.fetchall()

            self.last_error = ""
            return rows
        except Exception as error:
            self.last_error = str(error)
            return None
        