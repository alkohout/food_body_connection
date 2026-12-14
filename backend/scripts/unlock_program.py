"""Unlock a private training programme for one account, and optionally select it.

Private programmes ("knee", "neck") are hidden from everyone until unlocked
for an account. Unlocking makes the programme appear under Setup, and choosing
it there starts it. --select starts it immediately instead.

Starting a programme records the moment it began. The neck programme counts
its phases from then and restarts the upper-body exercises from the bottom of
their range, so start it on the day you actually begin.

Safe to re-run. Unlocking twice changes nothing. --select on the programme
already selected leaves its start date alone.

    ./.venv/bin/python scripts/unlock_program.py <email or user_id> neck [--select]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from app.analysis.training_program import (                    # noqa: E402
    programme_start, record_programme_start, unlocked_programs)
from app.data.programs import PROGRAMS                         # noqa: E402
from app.database import SessionLocal                          # noqa: E402
from app.models.table_class import TrainingProfile, User       # noqa: E402


def main(argv) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    who, focus = args[0].strip(), args[1]
    if focus not in PROGRAMS:
        print(f"Unknown programme {focus!r}. Known: {', '.join(PROGRAMS)}")
        return 2

    db = SessionLocal()
    try:
        if "@" in who:
            user = next((u for u in db.query(User).all()
                         if (u.email or "").strip().lower() == who.lower()), None)
        elif who.isdigit():
            user = db.query(User).filter(User.user_id == int(who)).first()
        else:
            user = None
        if user is None:
            print(f"No account for {who!r}.")
            return 1
        user_id = user.user_id
        p = db.query(TrainingProfile).filter(
            TrainingProfile.user_id == user_id).first()
        if p is None:
            p = TrainingProfile(user_id=user_id)
            db.add(p)

        data = {}
        if p.equipment_json:
            try:
                data = json.loads(p.equipment_json)
            except ValueError:
                print("equipment_json is unreadable; refusing to overwrite it.")
                return 1
        listed = data.get("programs") if isinstance(data.get("programs"), list) else []
        if focus not in listed:
            data["programs"] = listed + [focus]
            p.equipment_json = json.dumps(data)
            print(f"Unlocked {focus} for user {user_id}.")
        else:
            print(f"{focus} was already unlocked for user {user_id}.")

        if "--select" in argv:
            if p.focus != focus:
                record_programme_start(p, focus)
                p.focus = focus
                print(f"Selected {focus}; it starts now.")
            else:
                print(f"{focus} was already selected; start date left alone.")
        db.commit()

        db.refresh(p)
        print(f"Now: focus={p.focus}, unlocked={sorted(unlocked_programs(p))}, "
              f"{focus} started={programme_start(p, focus)}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
