"""
Obituary Platform — Flask application
Routes: submission form, submit handler, listing (with pagination),
individual obituary detail page (SEO + Open Graph + schema.org),
XML sitemap, and robots.txt.
"""
import os
import re
import unicodedata
from datetime import datetime, date

from flask import (
    Flask, render_template, request, redirect, url_for, flash,
    abort, Response, jsonify
)
from sqlalchemy.exc import IntegrityError

from models import db, Obituary

PER_PAGE = 10


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # Default: zero-setup SQLite file. Set DATABASE_URL to point at
    # MySQL/Postgres instead, e.g.
    # mysql+pymysql://user:password@localhost/obituary_platform
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "obituary_platform.db")
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.template_filter("longdate")
    def longdate(value):
        """'July 22, 2026' — without relying on the platform-specific
        %-d (Linux/macOS) vs %#d (Windows) strftime flags."""
        if not value:
            return ""
        return f"{value.strftime('%B')} {value.day}, {value.strftime('%Y')}"

    register_routes(app)
    return app


def slugify(name: str, dob: date, dod: date) -> str:
    """name-YYYY -> unique-ified with a numeric suffix if needed."""
    base = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    base = re.sub(r"[^\w\s-]", "", base).strip().lower()
    base = re.sub(r"[\s_-]+", "-", base)
    year = dod.year if dod else (dob.year if dob else "")
    return f"{base}-{year}" if year else base


def unique_slug(name: str, dob: date, dod: date) -> str:
    base = slugify(name, dob, dod)
    candidate = base
    n = 2
    while Obituary.query.filter_by(slug=candidate).first() is not None:
        candidate = f"{base}-{n}"
        n += 1
    return candidate


def parse_date(value: str, field_label: str):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise ValueError(f"{field_label} must be a valid date (YYYY-MM-DD).")


def register_routes(app: Flask):

    @app.get("/")
    def home():
        return redirect(url_for("view_obituaries"))

    # ---- Task 3: submission form ----
    @app.get("/submit")
    def obituary_form():
        return render_template("obituary_form.html", errors=None, form_data={})

    # ---- Task 4: handle submission ----
    @app.post("/submit_obituary")
    def submit_obituary():
        form = request.form
        errors = []

        name = (form.get("name") or "").strip()
        author = (form.get("author") or "").strip()
        content = (form.get("content") or "").strip()
        dob_raw = form.get("date_of_birth")
        dod_raw = form.get("date_of_death")

        if not name or len(name) > 100:
            errors.append("Name is required and must be under 100 characters.")
        if not author or len(author) > 100:
            errors.append("Author is required and must be under 100 characters.")
        if not content:
            errors.append("Obituary content is required.")

        dob = dod = None
        try:
            dob = parse_date(dob_raw, "Date of birth")
        except ValueError as e:
            errors.append(str(e))
        try:
            dod = parse_date(dod_raw, "Date of death")
        except ValueError as e:
            errors.append(str(e))

        if dob and dod and dob > dod:
            errors.append("Date of birth cannot be after date of death.")

        if errors:
            return render_template(
                "obituary_form.html", errors=errors, form_data=form.to_dict()
            ), 400

        try:
            slug = unique_slug(name, dob, dod)
            obituary = Obituary(
                name=name,
                date_of_birth=dob,
                date_of_death=dod,
                content=content,
                author=author,
                slug=slug,
            )
            db.session.add(obituary)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            errors.append("A database error occurred while saving. Please try again.")
            return render_template(
                "obituary_form.html", errors=errors, form_data=form.to_dict()
            ), 500
        except Exception:
            db.session.rollback()
            errors.append("An unexpected error occurred. Please try again.")
            return render_template(
                "obituary_form.html", errors=errors, form_data=form.to_dict()
            ), 500

        flash(f'Obituary for "{obituary.name}" was submitted successfully.', "success")
        return redirect(url_for("obituary_detail", slug=obituary.slug))

    # ---- Task 5: retrieval / listing with pagination ----
    @app.get("/obituaries")
    def view_obituaries():
        page = request.args.get("page", 1, type=int)
        page = max(page, 1)
        pagination = Obituary.query.order_by(Obituary.submission_date.desc()).paginate(
            page=page, per_page=PER_PAGE, error_out=False
        )
        return render_template("view_obituaries.html", pagination=pagination)

    # ---- individual obituary page: SEO + OG + schema.org (Task 6) ----
    @app.get("/obituaries/<slug>")
    def obituary_detail(slug):
        obituary = Obituary.query.filter_by(slug=slug).first()
        if obituary is None:
            abort(404)
        return render_template("obituary_detail.html", obituary=obituary)

    # ---- Task 6: XML sitemap ----
    @app.get("/sitemap.xml")
    def sitemap():
        obituaries = Obituary.query.order_by(Obituary.submission_date.desc()).all()
        pages = [{
            "loc": url_for("view_obituaries", _external=True),
            "lastmod": date.today().isoformat(),
        }]
        for o in obituaries:
            pages.append({
                "loc": url_for("obituary_detail", slug=o.slug, _external=True),
                "lastmod": (o.submission_date.date() if o.submission_date else date.today()).isoformat(),
            })
        xml = render_template("sitemap.xml", pages=pages)
        return Response(xml, mimetype="application/xml")

    @app.get("/robots.txt")
    def robots():
        lines = [
            "User-agent: *",
            "Allow: /",
            f"Sitemap: {url_for('sitemap', _external=True)}",
        ]
        return Response("\n".join(lines), mimetype="text/plain")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
