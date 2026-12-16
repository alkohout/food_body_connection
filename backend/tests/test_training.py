"""What the training engine must keep doing.

The engine was rebuilt small because the old one, layered with symptom
responses, deloads, ramp limits and step budgets, still let targets climb
every session. The rule now is one sentence — a step up needs the target
finished in full twice AND a week at that level — and most of what is below
checks that sentence from different angles.

    ./.venv/bin/python tests/test_training.py
    ./.venv/bin/python tests/test_training.py --record   # re-record golden.json
"""
import itertools
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import START, Clock, at, fresh                          # noqa: E402

import app.analysis.training_program as tp                          # noqa: E402
from app.data import programs as P                                  # noqa: E402
from app.data.exercise_library import EFFORT, LIBRARY               # noqa: E402
from app.models.table_class import (                                # noqa: E402
    SetLog, Symptom, SymptomLog, WorkoutSession)

FAILURES = []


def check(name, condition, detail=""):
    if condition:
        print(f"  pass  {name}")
    else:
        FAILURES.append(f"{name}: {detail}")
        print(f"  FAIL  {name}  {detail}")


def build(db, uid, **kw):
    with mock.patch.object(tp, "datetime", Clock):
        return tp.build_session(db, uid, tz_offset=0, **kw)


def log(db, uid, ex, day, values, weight=None, band=None, kind="strength"):
    """One session on `day` containing one set per value for this exercise."""
    when = (START + timedelta(days=day)).replace(hour=8)
    s = WorkoutSession(user_id=uid, date_time=when, session_type=kind,
                       finished_at=when + timedelta(hours=1))
    db.add(s)
    db.flush()
    field = "hold_seconds" if ex.is_isometric else "reps"
    for i, v in enumerate(values):
        db.add(SetLog(user_id=uid, session_id=s.session_id,
                      exercise_id=ex.exercise_id, set_number=i + 1,
                      weight_kg=weight, band_kg=band, **{field: v}))
    db.flush()


def plan_for(db, uid, ex_name, block, day):
    """What the engine prescribes for one exercise on `day`."""
    at(day, hour=12)
    ex = next(e for n, e in _by_name(db, uid).items() if n == ex_name.lower())
    with mock.patch.object(tp, "datetime", Clock):
        hist = tp.History(db, uid)
        profile = db.query(tp.TrainingProfile).filter_by(user_id=uid).first()
        return tp._prescribe(block, ex, hist, tp.achievable_loads(profile),
                             tp.achievable_bands(profile))


def _by_name(db, uid):
    return {e.exercise_name.lower(): e
            for e in db.query(tp.Exercise).filter_by(user_id=uid).all()}


# ── Structure ────────────────────────────────────────────────────────────────

def test_catalogue_is_consistent():
    """Names drift apart when the same thing is written down twice."""
    names = {r[0].strip().lower(): r for r in LIBRARY}
    missing, wrong = [], []
    for focus, prog in P.PROGRAMS.items():
        for ph, spec in prog["phases"].items():
            for day, blocks in spec["days"].items():
                for b in blocks:
                    row = names.get(b.name.strip().lower())
                    if not row:
                        missing.append(f"{focus} p{ph}{day}: {b.name}")
                        continue
                    if b.scheme == "iso" and not row[5]:
                        wrong.append(f"{b.name} iso but not isometric")
                    if b.scheme in ("reps", "load") and row[5]:
                        wrong.append(f"{b.name} {b.scheme} but isometric")
                    if b.low > b.high:
                        wrong.append(f"{b.name} low>high")
    for blocks in list(P.CONDITIONING.values()) + [P.DAILY]:
        for b in blocks:
            if b.name.strip().lower() not in names:
                missing.append(f"conditioning/daily: {b.name}")
    check("every prescribed exercise exists in the library", not missing, str(missing[:3]))
    check("scheme matches the exercise it names", not wrong, str(wrong[:3]))
    unset = [r[0] for r in LIBRARY if r[0] not in EFFORT]
    check("every exercise has an effort value", not unset, str(unset[:5]))


def test_session_invariants():
    """Every day, every kind of session, with and without kit."""
    bad, n = [], 0
    for kit in (("band", "dumbbell", "tube"), ("dumbbell",), ()):
        db, uid, byn = fresh(kit=kit)
        at(31)
        for day, kind in itertools.product(("A", "B", "C"), ("strength", "practice")):
            n += 1
            tag = f"{kit}/{day}/{kind}"
            try:
                r = build(db, uid, day=day, kind=kind)
            except Exception as exc:                        # noqa: BLE001
                bad.append(f"{tag} raised {type(exc).__name__}: {exc}")
                continue
            json.dumps(r, default=str)
            ids = [b["exercise_id"] for b in r["blocks"]]
            if not ids:
                bad.append(f"{tag} empty")
            if len(ids) != len(set(ids)):
                bad.append(f"{tag} duplicate exercise")
            if not any(b["group"] == "pelvic" for b in r["blocks"]):
                bad.append(f"{tag} no pelvic floor")
            for b in r["blocks"]:
                if b["scheme"] == "iso" and not b.get("target_seconds"):
                    bad.append(f"{tag} {b['exercise']} iso with no seconds")
                if b["scheme"] in ("reps", "load") and not b.get("target_reps"):
                    bad.append(f"{tag} {b['exercise']} with no rep target")
        db.close()
    check(f"{n} sessions build and hold their invariants", not bad, str(bad[:3]))


def test_symptoms_do_not_change_the_session():
    """Training no longer reads the symptom log. Skipping is the user's call."""
    db, uid, byn = fresh()
    at(31)
    before = build(db, uid, day="A", kind="strength")
    for name in ("Headache", "Knee pain - left lateral", "Neck pain"):
        sym = Symptom(user_id=uid, symptom_name=name)
        db.add(sym)
        db.flush()
        db.add(SymptomLog(user_id=uid, symptom_id=sym.symptom_id,
                          date_time=Clock._now - timedelta(hours=2),
                          symptom_intensity=3))
    db.flush()
    after = build(db, uid, day="A", kind="strength")
    check("a severe symptom leaves the plan exactly as it was",
          json.dumps(before, default=str) == json.dumps(after, default=str))
    check("the plan carries no symptom fields",
          not {"knee", "limits", "mode", "modes"} & set(after))
    db.close()


def test_rest_day_is_a_rest_day():
    db, uid, byn = fresh()
    at(34)                                   # 5 July 2026 is a Sunday
    r = build(db, uid)
    check("Sunday is a rest day", r["kind"] == "rest", r["kind"])
    check("rest day carries no strength or maintenance work",
          not [b for b in r["blocks"] if b["group"] in ("strength", "maintenance")])
    check("rest day still gets its stretches",
          any(b["group"] == "mobility" for b in r["blocks"]))
    db.close()


def test_walks_land_on_the_calendar():
    db, uid, byn = fresh()
    seen = {}
    for offset in range(28, 35):                  # a full Monday-to-Sunday week
        when = at(offset)
        with mock.patch.object(tp, "datetime", Clock):
            a = tp.aerobic_today(db, uid, 0)
        seen[when.weekday()] = a["exercise"] if a else None
    check("a walk on Monday and Wednesday",
          seen.get(0) == "Brisk Walk" and seen.get(2) == "Brisk Walk")
    check("the long walk on Friday", seen.get(4) == "Long Walk", str(seen.get(4)))
    check("nothing on the other days", all(not seen.get(d) for d in (1, 3, 5, 6)))
    db.close()


def test_phase_follows_the_session_count():
    """It used to need next-day soreness scores too; now it is sessions only."""
    for days, want in ((5, 1), (6, 2), (13, 2), (14, 3)):
        db, uid, byn = fresh(history_days=days)
        got = tp.current_phase(db, uid)["phase"]
        check(f"{days} strength sessions is phase {want}", got == want, str(got))
        db.close()


# ── Progression ──────────────────────────────────────────────────────────────

def _follow_the_plan(days):
    """Do exactly what is prescribed, every day, and record each target."""
    db, uid, byn = fresh(history_days=0)
    seen = {}
    for d in range(days):
        at(d, hour=8)
        plan = build(db, uid)
        when = Clock._now.replace(tzinfo=timezone.utc)
        s = WorkoutSession(user_id=uid, date_time=when, session_type="strength",
                           finished_at=when)
        db.add(s)
        db.flush()
        for b in plan["blocks"]:
            if b["group"] not in ("strength", "maintenance", "pelvic"):
                continue
            for i in range(b["sets"] * (2 if b["per_side"] else 1)):
                db.add(SetLog(user_id=uid, session_id=s.session_id,
                              exercise_id=b["exercise_id"], set_number=i + 1,
                              reps=b["target_reps"], weight_kg=b["target_weight"],
                              band_kg=b["target_band"],
                              hold_seconds=b["target_seconds"]))
            seen.setdefault(b["exercise"], []).append(
                (d, (b["target_weight"], b["target_band"],
                     b["target_reps"], b["target_seconds"])))
        db.flush()
    db.close()
    return seen


def test_nothing_steps_up_more_than_once_a_week():
    """The bug that started the rebuild: targets climbing every session.

    Holds had no pacing at all and went up 5s every time they came round;
    reps went up every second session. Followed to the letter for eight
    weeks, no exercise may now change target within a week of its last change.
    """
    seen = _follow_the_plan(56)
    too_soon, every_time = [], []
    for name, rows in seen.items():
        last_change = rows[0][0]
        changes = 0
        for (d0, t0), (d1, t1) in zip(rows, rows[1:]):
            if t1 != t0:
                changes += 1
                if d1 - last_change < tp.MIN_DAYS_AT_LEVEL:
                    too_soon.append(f"{name} d{last_change}->d{d1}")
                last_change = d1
        if len(rows) >= 4 and changes >= len(rows) - 1:
            every_time.append(name)
    check("no target changes within 7 days of the last change",
          not too_soon, str(too_soon[:4]))
    check("no exercise changes on every session", not every_time, str(every_time))
    check("but things do progress",
          any(len({t for _, t in rows}) > 2 for rows in seen.values()))
    plank = [t[3] for _, t in seen.get("Plank", [])]
    check("holds are paced too (Plank repeats before it climbs)",
          plank[:2] == [plank[0], plank[0]], str(plank[:6]))


def test_two_completed_sessions_and_a_week_are_both_needed():
    db, uid, byn = fresh(history_days=0)
    ex = byn["Push Up"]
    block = P.Block("Push Up", "reps", 3, 5, 12)
    log(db, uid, ex, 0, [8, 8, 8])
    check("one completed session: repeat",
          plan_for(db, uid, "Push Up", block, 8)["target_reps"] == 8)
    log(db, uid, ex, 1, [8, 8, 8])
    check("two completed sessions but only 2 days: repeat",
          plan_for(db, uid, "Push Up", block, 2)["target_reps"] == 8)
    check("two completed sessions and 7 days: one more rep",
          plan_for(db, uid, "Push Up", block, 7)["target_reps"] == 9)
    db.close()


def test_unfinished_work_repeats():
    """Stopping early, or skipping, never earns a step and never drops one."""
    db, uid, byn = fresh(history_days=0)
    ex = byn["Push Up"]
    block = P.Block("Push Up", "reps", 3, 5, 12)
    log(db, uid, ex, 0, [8, 8, 8])
    log(db, uid, ex, 3, [8, 8, 8])
    log(db, uid, ex, 7, [8, 8])                 # stopped after two sets
    got = plan_for(db, uid, "Push Up", block, 9)
    check("two of three sets: repeat the same target",
          got["target_reps"] == 8, str(got["target_reps"]))
    log(db, uid, ex, 9, [8, 8, 8])
    check("completed again: the earlier completed sessions still count",
          plan_for(db, uid, "Push Up", block, 10)["target_reps"] == 9)

    db2, uid2, byn2 = fresh(history_days=0)
    log(db2, uid2, byn2["Push Up"], 0, [3, 3, 2])
    got = plan_for(db2, uid2, "Push Up", block, 2)
    check("a worse session never earns a harder target",
          got["target_reps"] <= 3, str(got["target_reps"]))
    db.close()
    db2.close()


def test_a_layoff_repeats_rather_than_steps():
    db, uid, byn = fresh(history_days=0)
    ex = byn["Push Up"]
    block = P.Block("Push Up", "reps", 3, 5, 12)
    log(db, uid, ex, 0, [8, 8, 8])
    log(db, uid, ex, 3, [8, 8, 8])
    got = plan_for(db, uid, "Push Up", block, 30)
    check("back after four weeks: same again", got["target_reps"] == 8,
          str(got["target_reps"]))
    check("and it says when it was last done", "27 days ago" in got["why"], got["why"])
    db.close()


def test_holds_step_five_seconds_and_stop_at_the_top():
    db, uid, byn = fresh(history_days=0)
    ex = byn["Plank"]
    block = P.Block("Plank", "iso", 3, 20, 45)
    log(db, uid, ex, 0, [30, 30, 30])
    log(db, uid, ex, 3, [30, 30, 30])
    check("+5s once due", plan_for(db, uid, "Plank", block, 7)["target_seconds"] == 35)
    db2, uid2, byn2 = fresh(history_days=0)
    log(db2, uid2, byn2["Plank"], 0, [45, 45, 45])
    log(db2, uid2, byn2["Plank"], 3, [45, 45, 45])
    check("never past the top of the range",
          plan_for(db2, uid2, "Plank", block, 7)["target_seconds"] == 45)
    db.close()
    db2.close()


def test_top_of_range_moves_to_the_next_weight():
    db, uid, byn = fresh(history_days=0)
    ex = byn["Goblet Squat"]
    block = P.Block("Goblet Squat", "load", 3, 8, 12)
    log(db, uid, ex, 0, [12, 12, 12], weight=2.5)
    log(db, uid, ex, 3, [12, 12, 12], weight=2.5)
    got = plan_for(db, uid, "Goblet Squat", block, 7)
    check("next buildable weight, reps back to the bottom",
          got["target_weight"] == 5.0 and got["target_reps"] == 8, str(got))
    check("a jump that large starts one set short", got["sets"] == 2, str(got["sets"]))

    # The short first session at the new weight is not a completed session,
    # so it cannot count towards the next step.
    log(db, uid, ex, 7, [8, 8], weight=5.0)
    got = plan_for(db, uid, "Goblet Squat", block, 10)
    check("then the full sets at the same target",
          got["target_weight"] == 5.0 and got["target_reps"] == 8 and got["sets"] == 3,
          str(got))
    db.close()


def test_a_load_has_to_weigh_something():
    """With no bar recorded the lightest rung was 0kg, and repeats pinned it."""
    db, uid, byn = fresh(history_days=0)
    profile = db.query(tp.TrainingProfile).filter_by(user_id=uid).first()
    check("0kg is never a load", 0.0 not in tp.achievable_loads(profile))
    log(db, uid, byn["Goblet Squat"], 0, [8, 8, 8], weight=0.0)
    got = plan_for(db, uid, "Goblet Squat", P.Block("Goblet Squat", "load", 3, 8, 12), 2)
    check("a set logged at 0kg reads as the lightest real load",
          got["target_weight"] == tp.achievable_loads(profile)[0], str(got["target_weight"]))
    db.close()


def test_bands_progress_only_where_they_resist():
    db, uid, byn = fresh(history_days=0)
    block = P.Block("Standing Hip Abduction", "reps", 3, 10, 15)
    ex = byn["Standing Hip Abduction"]
    log(db, uid, ex, 0, [15] * 6, band=7.5)
    log(db, uid, ex, 3, [15] * 6, band=7.5)
    got = plan_for(db, uid, "Standing Hip Abduction", block, 7)
    check("a resisting band moves up and reps reset",
          got["target_band"] == 15.0 and got["target_reps"] == 10, str(got))

    iso = P.Block("Spanish Squat", "iso", 3, 20, 45)
    sq = byn["Spanish Squat"]
    log(db, uid, sq, 0, [45, 45, 45], band=50.0)
    log(db, uid, sq, 3, [45, 45, 45], band=50.0)
    got = plan_for(db, uid, "Spanish Squat", iso, 7)
    check("an assisting band is never stepped", got["target_band"] == 50.0, str(got))
    db.close()


def test_a_stall_drops_back_then_swaps():
    db, uid, byn = fresh(history_days=0)
    block = P.Block("Push Up", "reps", 3, 5, 12)
    ex = byn["Push Up"]
    for d in (0, 3, 6):
        log(db, uid, ex, d, [10, 10, 7])
    got = plan_for(db, uid, "Push Up", block, 8)
    check("three failed attempts: drop back about a quarter",
          got["target_reps"] == 7, str(got["target_reps"]))

    db2, uid2, byn2 = fresh(history_days=0)
    for d in (0, 3, 6):
        log(db2, uid2, byn2["Push Up"], d, [5, 5, 3])
    at(8)
    r = build(db2, uid2, day="A", kind="strength")
    names = [b["exercise"] for b in r["blocks"]]
    check("stuck at the floor: swapped for the easier version",
          "Incline Push Up" in names and "Push Up" not in names, str(names))
    swapped = next(b for b in r["blocks"] if b["exercise"] == "Incline Push Up")
    check("and it says so once", bool(swapped.get("notice")))

    db3, uid3, byn3 = fresh(history_days=0)
    for d in (0, 3, 6):
        log(db3, uid3, byn3["Push Up"], d, [10, 7])       # stopped early each time
    got = plan_for(db3, uid3, "Push Up", block, 8)
    check("stopping early is never a stall", got["target_reps"] == 10,
          str(got["target_reps"]))
    db.close()
    db2.close()
    db3.close()


def test_pelvic_floor_is_a_daily_dose():
    db, uid, byn = fresh(history_days=0)
    block = P.DAILY[0]
    ex = byn["Pelvic Floor Training"]
    for d in range(0, 21, 1):
        log(db, uid, ex, d, [block.high] * block.sets)
    at(22)
    with mock.patch.object(tp, "datetime", Clock):
        got = tp._prescribe(block, ex, tp.History(db, uid), [], [], fixed_dose=True)
    check("it neither climbs nor drops",
          got["target_seconds"] == block.high and got["sets"] == block.sets, str(got))
    db.close()


def test_the_kick_prep_survives_a_practice_day():
    from app.data.stretches import routine_for, KICK_PREP
    practice_only = {"core": ["Pelvic Floor Training"]}
    got = [s["name"] for s in routine_for("before", practice_only, kicks=True)]
    check("the leg swings are prescribed on a practice-only day",
          all(n in got for n in KICK_PREP), str(got))
    quiet = [s["name"] for s in routine_for("before", practice_only, kicks=False)]
    check("someone who does not kick is not given them",
          not any(n in quiet for n in KICK_PREP), str(quiet))


def test_stretch_routine_is_not_prescribed_twice():
    """Without bands, Band Hip Flexion substitutes to a stretch."""
    db, uid, byn = fresh(kit=("dumbbell",))
    at(31)
    r = build(db, uid, day="A", kind="strength")
    names = [b["exercise"] for b in r["blocks"]]
    check("no exercise appears twice without bands",
          len(names) == len(set(names)),
          str([n for n in names if names.count(n) > 1][:3]))
    db.close()


def test_an_interrupted_session_can_be_picked_up():
    import app.api.routes.training as routes
    from app.models.table_class import User
    db, uid, byn = fresh(history_days=3, broad_history=False)
    user = db.query(User).first()
    check("nothing open to begin with",
          routes.open_session(db=db, current_user=user)["session"] is None)

    started = routes.create_session(routes.SessionCreate(session_type="strength"),
                                    db=db, current_user=user)
    sid = started["session_id"]
    for n in (1, 2):
        routes.add_set(sid, routes.SetCreate(
            exercise_id=byn["Push Up"].exercise_id, set_number=n, reps=8),
            db=db, current_user=user)
    found = routes.open_session(db=db, current_user=user)["session"]
    check("a reload recovers the open session and its sets",
          found is not None and found["session_id"] == sid and len(found["sets"]) == 2)

    routes.finish_session(sid, routes.SessionFinish(
        session_type="strength", session_note="Skipped the squats, knee niggly"),
        db=db, current_user=user)
    check("a finished session is not offered again",
          routes.open_session(db=db, current_user=user)["session"] is None)
    row = db.query(WorkoutSession).filter(WorkoutSession.session_id == sid).first()
    check("finishing stamps the session closed and keeps the note",
          row.finished_at is not None and row.session_note.startswith("Skipped"))

    a = routes.create_session(routes.SessionCreate(session_type="assessment"),
                              db=db, current_user=user)
    routes.finish_session(a["session_id"], routes.SessionFinish(session_type="strength"),
                          db=db, current_user=user)
    kept = db.query(WorkoutSession).filter(
        WorkoutSession.session_id == a["session_id"]).first()
    check("an assessment cannot be reclassified by finishing it",
          kept.session_type == "assessment", kept.session_type)

    db.add(WorkoutSession(user_id=uid, session_type="strength",
                          date_time=datetime.now(timezone.utc) - timedelta(hours=30)))
    db.commit()
    check("a long-abandoned session is not offered",
          routes.open_session(db=db, current_user=user)["session"] is None)
    db.close()


# ── Golden snapshot ──────────────────────────────────────────────────────────
#
# What the engine says for a fixed history, so an unintended change shows up.
# Re-record deliberately, and only when the output is meant to change.

GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden.json")

FIELDS = ("exercise", "prescription", "scheme", "sets", "target_reps",
          "target_seconds", "target_weight", "target_band", "per_side", "group",
          "slot", "why", "notice")


# ── The neck programme ───────────────────────────────────────────────────────

def _switch_to_neck(db, uid, day):
    profile = db.query(tp.TrainingProfile).filter_by(user_id=uid).first()
    tp.record_programme_start(profile, "neck", when=at(day, hour=6))
    profile.focus = "neck"
    db.flush()


def _session_with(db, uid, byn, day, names):
    when = (START + timedelta(days=day)).replace(hour=8)
    s = WorkoutSession(user_id=uid, date_time=when, session_type="strength",
                       finished_at=when + timedelta(hours=1))
    db.add(s)
    db.flush()
    for name in names:
        db.add(SetLog(user_id=uid, session_id=s.session_id,
                      exercise_id=byn[name].exercise_id, set_number=1,
                      reps=10, hold_seconds=20))
    db.flush()


def test_neck_phases_count_from_its_start():
    """Thirty sessions of knee work must not land a rehab in phase 3."""
    db, uid, byn = fresh(history_days=30)
    check("thirty knee sessions is phase 3 on the knee programme",
          tp.current_phase(db, uid)["phase"] == 3)
    _switch_to_neck(db, uid, 30)
    check("switching to the neck programme starts at phase 1",
          tp.current_phase(db, uid)["phase"] == 1)
    for d in range(31, 37):
        _session_with(db, uid, byn, d, ["Chin Tuck", "Wall Slide", "Heel Drops"])
    check("six sessions after the switch is phase 2",
          tp.current_phase(db, uid)["phase"] == 2)
    db.close()


def test_neck_restarts_the_upper_body_and_not_the_legs():
    db, uid, byn = fresh(history_days=30)
    _switch_to_neck(db, uid, 30)
    for d in range(31, 37):
        _session_with(db, uid, byn, d, ["Chin Tuck", "Wall Slide", "Heel Drops"])
    at(37)
    plan = {b["exercise"]: b for b in build(db, uid, day="A", kind="strength")["blocks"]}
    row = plan.get("Tube Seated Row")
    check("a row logged before the switch restarts at the bottom",
          row is not None and row["target_reps"] == 10 and "Restarted" in row["why"],
          str(row and (row["target_reps"], row["why"])))
    squat = plan.get("Goblet Squat")
    check("the legs keep their history",
          squat is not None and "Restarted" not in squat["why"]
          and "First time" not in squat["why"],
          str(squat and squat["why"]))
    db.close()


def test_neck_stretches_are_in_every_session():
    db, uid, byn = fresh(history_days=30)
    _switch_to_neck(db, uid, 30)
    missing = []
    for day, kind in itertools.product(("A", "B", "C"), ("strength", "practice")):
        at(31)
        names = {b["exercise"] for b in build(db, uid, day=day, kind=kind)["blocks"]}
        for want in P.NECK_STRETCHES:
            if want not in names:
                missing.append(f"{day}/{kind}: {want}")
    check("the neck stretches are pinned into every routine", not missing,
          str(missing[:3]))
    db.close()


def test_every_neck_day_has_core_work():
    """It shipped with a day A that had none."""
    core = {r[0].lower() for r in LIBRARY if r[2] == "core"}
    bare = [f"p{ph}{day}" for ph, spec in P.NECK_PHASES.items()
            for day, blocks in spec["days"].items()
            if not any(b.name.lower() in core for b in blocks)]
    check("every neck day trains the core", not bare, str(bare))


def test_neck_sessions_hold_their_invariants():
    bad = []
    for kit in (("band", "dumbbell", "tube"), ()):
        db, uid, byn = fresh(kit=kit, history_days=30)
        _switch_to_neck(db, uid, 30)
        for extra in (0, 6, 14):
            for d in range(extra):
                _session_with(db, uid, byn, 31 + d,
                              ["Chin Tuck", "Wall Slide", "Heel Drops"])
            at(31 + extra)
            for day in ("A", "B", "C"):
                r = build(db, uid, day=day, kind="strength")
                ids = [b["exercise_id"] for b in r["blocks"]]
                if len(ids) != len(set(ids)):
                    bad.append(f"{kit}/{extra}/{day} duplicate")
                if not any(b["group"] == "strength" for b in r["blocks"]):
                    bad.append(f"{kit}/{extra}/{day} no strength work")
        db.close()
    check("neck sessions build without duplicates in every phase", not bad,
          str(bad[:3]))


def _snapshot():
    out = {}
    db, uid, byn = fresh()
    # 28 is a Monday, 31 a Thursday, 34 a Sunday.
    for offset, day, kind in itertools.product(
            (28, 31, 34), ("A", "B", "C"), ("strength", "practice")):
        at(offset)
        r = build(db, uid, day=day, kind=kind)
        out[f"d{offset}|{day}|{kind}"] = {
            "kind": r["kind"], "theme": r["theme"], "phase": r["phase"]["phase"],
            "notes": r["notes"],
            "blocks": [{f: b.get(f) for f in FIELDS} for b in r["blocks"]],
        }
    db.close()
    return out


def test_golden_snapshot():
    now = _snapshot()
    if not os.path.exists(GOLDEN):
        check("golden snapshot exists", False, "run with --record")
        return
    was = json.load(open(GOLDEN, encoding="utf-8"))
    diffs = []
    for key in sorted(set(was) | set(now)):
        if key not in was:
            diffs.append(f"new case {key}")
        elif key not in now:
            diffs.append(f"missing case {key}")
        elif was[key] != now[key]:
            diffs.append(f"{key} changed")
    check(f"{len(now)} recorded sessions unchanged", not diffs, str(diffs[:5]))


if __name__ == "__main__":
    if "--record" in sys.argv:
        json.dump(_snapshot(), open(GOLDEN, "w", encoding="utf-8"), indent=1)
        print(f"recorded {GOLDEN}")
        sys.exit(0)
    for fn in [v for k, v in sorted(globals().items()) if k.startswith("test_")]:
        print(f"\n{fn.__name__}")
        fn()
    print("\n" + ("=" * 60))
    if FAILURES:
        print(f"{len(FAILURES)} FAILED")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    print("all checks passed")
