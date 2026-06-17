
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

DB_FILE = Path(__file__).resolve().parent / "typing_scores.db"

@dataclass
class HighScore:
    id: int
    wpm: float
    accuracy: float
    characters: int
    errors: int
    time_taken: float
    duration: int

class ScoreDatabase:
    def __init__(self, db_path: Path = DB_FILE):
        self.db_path = db_path
        self.connection = sqlite3.connect(self.db_path)
        self._create_table()

    def _create_table(self) -> None:
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS high_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                wpm REAL NOT NULL,
                accuracy REAL NOT NULL,
                characters INTEGER NOT NULL,
                errors INTEGER NOT NULL,
                time_taken REAL NOT NULL,
                duration INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.connection.commit()

    def save_score(self, wpm: float, accuracy: float, characters: int, errors: int, time_taken: float, duration: int) -> None:
        cursor = self.connection.cursor()
        cursor.execute(
            "INSERT INTO high_scores (wpm, accuracy, characters, errors, time_taken, duration) VALUES (?, ?, ?, ?, ?, ?)",
            (wpm, accuracy, characters, errors, time_taken, duration),
        )
        self.connection.commit()

    def get_top_scores(self, limit: int = 5) -> List[HighScore]:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT id, wpm, accuracy, characters, errors, time_taken, duration FROM high_scores ORDER BY wpm DESC LIMIT ?",
            (limit,),
        )
        rows = cursor.fetchall()
        return [HighScore(*row) for row in rows]

    def close(self) -> None:
        self.connection.close()
