"""
Generate SQLAlchemy ORM models from the PostgreSQL database into ./models.py (repo root).

Requires: sqlacodegen, psycopg2-binary, python-dotenv

  pip install sqlacodegen psycopg2-binary python-dotenv

Run from repo root:

  python gitignored/generate_models.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import urllib.parse
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def main() -> int:
    root = repo_root()
    try:
        from dotenv import load_dotenv
    except ImportError:
        print("Missing dependency: pip install python-dotenv", file=sys.stderr)
        return 1

    env_path = root / ".env"
    if not env_path.is_file():
        print(f"No .env at {env_path}", file=sys.stderr)
        return 1

    load_dotenv(env_path)

    user = os.environ.get("DB_USER")
    password = os.environ.get("DB_PASSWORD", "")
    host = os.environ.get("DB_HOST")
    port = os.environ.get("DB_PORT", "5432")
    name = os.environ.get("DB_NAME")

    missing = [k for k, v in [("DB_USER", user), ("DB_HOST", host), ("DB_NAME", name)] if not v]
    if missing:
        print(f".env is missing: {', '.join(missing)}", file=sys.stderr)
        return 1

    safe_pw = urllib.parse.quote_plus(password)
    db_url = f"postgresql+psycopg2://{user}:{safe_pw}@{host}:{port}/{name}"

    out_file = root / "models.py"

    cmd = [
        sys.executable,
        "-m",
        "sqlacodegen",
        db_url,
        "--outfile",
        str(out_file),
    ]
    print("Running sqlacodegen ->", out_file)
    proc = subprocess.run(cmd, cwd=str(root))
    if proc.returncode != 0:
        return proc.returncode

    _postprocess_models(out_file)
    print(f"Wrote {out_file}")
    return 0


def _postprocess_models(path: Path) -> None:
    """
    sqlacodegen mis-detects trustcenter_branding as joined inheritance from trustcenter_users.
    """
    text = path.read_text(encoding="utf-8")

    old_cls = "class TrustcenterBranding(TrustcenterUsers):"
    if old_cls in text:
        text = text.replace(old_cls, "class TrustcenterBranding(Base):", 1)

        branding_anchor = (
            "    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP(precision=0))\n\n\n"
            "class TrustcenterCompanyControls"
        )
        branding_insert = (
            "    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP(precision=0))\n\n"
            "    user: Mapped['TrustcenterUsers'] = relationship('TrustcenterUsers', "
            "back_populates='trustcenter_branding')\n\n\n"
            "class TrustcenterCompanyControls"
        )
        if "back_populates='trustcenter_branding'" not in text and branding_anchor in text:
            text = text.replace(branding_anchor, branding_insert, 1)

        users_anchor = (
            "    trustcenter_documents: Mapped[list['TrustcenterDocuments']] = relationship("
            "'TrustcenterDocuments', back_populates='user')\n\n\n"
            "class UserRoleOrganizations"
        )
        users_insert = (
            "    trustcenter_documents: Mapped[list['TrustcenterDocuments']] = relationship("
            "'TrustcenterDocuments', back_populates='user')\n"
            "    trustcenter_branding: Mapped[Optional['TrustcenterBranding']] = relationship("
            "'TrustcenterBranding', uselist=False, back_populates='user')\n\n\n"
            "class UserRoleOrganizations"
        )
        if "trustcenter_branding:" not in text and users_anchor in text:
            text = text.replace(users_anchor, users_insert, 1)

    header = '''"""SQLAlchemy ORM models (auto-generated; do not edit by hand).

Regenerate:

    python gitignored/generate_models.py
"""
'''
    if not text.startswith('"""SQLAlchemy ORM models (auto-generated'):
        if text.startswith("from "):
            text = header + text

    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
