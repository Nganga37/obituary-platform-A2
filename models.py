from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Obituary(db.Model):
    __tablename__ = "obituaries"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)
    date_of_death = db.Column(db.Date, nullable=True)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=False)
    submission_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False)

    def excerpt(self, length: int = 160) -> str:
        text = " ".join(self.content.split())
        return text if len(text) <= length else text[: length - 1].rstrip() + "…"

    def age_at_death(self):
        if not self.date_of_birth or not self.date_of_death:
            return None
        d = self.date_of_death
        b = self.date_of_birth
        return d.year - b.year - ((d.month, d.day) < (b.month, b.day))

    def __repr__(self):
        return f"<Obituary {self.id} {self.name!r}>"
