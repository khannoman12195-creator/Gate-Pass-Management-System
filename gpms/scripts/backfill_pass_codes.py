"""
Backfill numeric pass_code for approved passes and regenerate QR images.
Run from project root with your Flask env configured, e.g.:

Windows PowerShell:
$env:FLASK_ENV="development";
py -3.12 -m gpms.scripts.backfill_pass_codes

This script:
- Finds GatePass rows with status='approved' and pass_code IS NULL
- Generates a unique 6-digit numeric code for each
- Calls the existing `generate_qr_code` function to recreate the QR image (so it includes PASS_CODE)
- Commits updates to the database

Be sure you have a backup or run in a dev environment first.
"""

from gpms.app import create_app
from gpms.models import db, GatePass
from gpms.routes.admin_routes import generate_qr_code
import random
import time


def generate_unique_pass_code(length: int = 6) -> str:
    attempts = 0
    while attempts < 200:
        code = ''.join(str(random.randint(0, 9)) for _ in range(length))
        if not GatePass.query.filter_by(pass_code=code).first():
            return code
        attempts += 1
    # fallback
    return str(int(time.time()))[-length:]


def main():
    app = create_app()
    with app.app_context():
        passes = GatePass.query.filter(GatePass.status == 'approved', GatePass.pass_code == None).all()
        print(f"Found {len(passes)} approved passes without pass_code.")
        if not passes:
            return

        processed = 0
        for p in passes:
            try:
                p.pass_code = generate_unique_pass_code()
                # regenerate QR image (function will save file and set qr_code_path)
                generate_qr_code(p)
                db.session.add(p)
                processed += 1
                print(f"→ Updated pass id={p.id} pass_code={p.pass_code}")
            except Exception as e:
                print(f"✗ Failed to process pass id={p.id}: {e}")

        db.session.commit()
        print(f"Done. Processed {processed} passes.")


if __name__ == '__main__':
    main()
