"""Rules that decide what to train today.

Deliberately small. An earlier version of this file responded to symptoms,
morning-after scores, set pain, weekly volume ramps, deload weeks and a
programme-wide budget of load increases. Each rule was reasonable alone, but
together they interacted in ways nobody could predict, and the one thing that
mattered — how fast a target goes up — kept going wrong underneath them.

What is left:

  * One progression rule for every exercise (see PROGRESSION below).
  * If something was not finished, it repeats. Skipping an exercise simply
    means it is not logged, so next time it picks up where it left off.
  * A target failed three sessions running drops back, or swaps to an easier
    version of the movement.
  * Kit you do not have is swapped for a bodyweight equivalent or left out.

Nothing here reads the symptom log. How you feel on the day is yours to act
on: skip what you do not want to do and say so in the session note.
"""
import json
import logging
from datetime import datetime, timedelta

from app.analysis.data_tools import local_date as _local_date
from app.data.programs import (
    ASSIST_BANDS, Block, CONDITIONING, DAILY, DEFAULT_FOCUS, PRACTICE, PROGRAMS,
)
from app.data.stretches import (
    KICK_PREP, LADDER_NAMES, LADDER_NOTE, routine_for, scheme_for_seconds,
)
from app.models.table_class import (
    Exercise, PracticeItem, TrainingProfile, SetLog, WorkoutSession,
)

logger = logging.getLogger(__name__)


# ── Progression ──────────────────────────────────────────────────────────────
#
# An exercise moves up one step only when BOTH are true:
#
#   1. the current target has been completed in full — every set, at the
#      target — in at least COMPLETED_TO_STEP sessions at that level, and
#   2. at least MIN_DAYS_AT_LEVEL days have passed since that level was first
#      prescribed.
#
# So nothing can go up more than once a week, whatever the rotation or
# training frequency. One step is:
#
#   reps   +1 rep, up to the top of the range; a resisting band then moves to
#          the next band and the reps go back to the bottom of the range
#   load   +1 rep, up to the top of the range; then the next buildable weight
#          and the reps go back to the bottom of the range
#   hold   +HOLD_STEP seconds, up to the top of the range
#
# Coming back after a long gap repeats rather than steps, so a layoff never
# ends with an increase.
COMPLETED_TO_STEP = 2
MIN_DAYS_AT_LEVEL = 7
HOLD_STEP = 5
LAYOFF_DAYS = 14

# Three attempts at the identical target without completing it means the
# target is too hard. It drops back by this much, or — if it cannot drop any
# further — the exercise is swapped for an easier version of the same movement.
STALL_SESSIONS = 3
STALL_FACTOR = 0.75
REPS_FLOOR = 5
SECONDS_FLOOR = 10

# A single max effort is not a working set, so working sets after an
# assessment start at about three quarters of it.
ASSESSMENT_FACTOR = 0.75

# The plates cannot make a small jump at the light end — 2.5kg to 5kg is the
# whole load again — so the first session at a much heavier weight is one set
# shorter. It counts as incomplete, so the full-set sessions that follow are
# the ones that earn the next step.
BIG_STEP_PCT = 0.15

MIN_EXERCISES_FOR_CREDIT = 3   # exercises needed for a session to count
REST_WEEKDAY = 6               # Sunday, in Python's Monday-is-0 numbering
DAY_ORDER = ["A", "B", "C"]
PHASE_2_AT = 6                 # strength sessions done
PHASE_3_AT = 14

# Its own session type, so the phase count does not see it as strength work.
AEROBIC_SESSION = "aerobic"
# A measurement, not a workout: working sets are derived from it.
ASSESSMENT_SESSION = "assessment"

# Plates assumed when a user has not recorded their own.
DEFAULT_PLATES = {3.0: 8, 2.5: 4, 1.25: 4}


# ── Programme selection ──────────────────────────────────────────────────────

def user_focus(db, user_id) -> str:
    """Which programme this user follows. Unknown values fall back to default."""
    p = db.query(TrainingProfile).filter(TrainingProfile.user_id == user_id).first()
    focus = getattr(p, "focus", None) or DEFAULT_FOCUS
    return focus if focus in PROGRAMS else DEFAULT_FOCUS


def unlocked_programs(profile) -> set:
    """Private programmes this account may use, kept on the profile."""
    unlocked = set()
    if profile is not None and profile.equipment_json:
        try:
            data = json.loads(profile.equipment_json)
            if isinstance(data.get("programs"), list):
                unlocked = {str(x) for x in data["programs"]}
        except (ValueError, TypeError):
            pass
    # Whatever is already selected stays selectable.
    current = getattr(profile, "focus", None)
    if current:
        unlocked.add(current)
    return unlocked


def visible_programs(profile) -> dict:
    unlocked = unlocked_programs(profile)
    return {
        key: spec for key, spec in PROGRAMS.items()
        if not spec.get("private") or key in unlocked
    }


def program(focus: str) -> dict:
    return PROGRAMS.get(focus, PROGRAMS[DEFAULT_FOCUS])


def programme_start(profile, focus):
    """When this programme was last chosen, or None if that was never recorded.

    Only programmes marked "phases_from_start" or "restart_targets" use it. A
    rehab programme has to start at its own beginning, not at wherever months
    of other training have got to.
    """
    started = _equipment(profile).get("started")
    if not isinstance(started, dict) or not started.get(focus):
        return None
    try:
        return _naive(datetime.fromisoformat(str(started[focus])))
    except ValueError:
        return None


def record_programme_start(profile, focus, when=None):
    """Note on the profile that `focus` starts now. Caller commits."""
    data = _equipment(profile)
    started = data.get("started") if isinstance(data.get("started"), dict) else {}
    started[focus] = (when or datetime.utcnow()).replace(microsecond=0).isoformat()
    data["started"] = started
    profile.equipment_json = json.dumps(data)


def due_of_pair(db, user_id, first_id, second_id):
    """Of two exercises done in turn, whichever was not done last."""
    rows = (
        db.query(SetLog, WorkoutSession)
        .join(WorkoutSession, SetLog.session_id == WorkoutSession.session_id)
        .filter(SetLog.user_id == user_id,
                SetLog.exercise_id.in_([first_id, second_id]))
        .all()
    )
    seen = [(s.date_time, st.set_id, st.exercise_id)
            for st, s in rows if s.date_time]
    if not seen:
        return first_id
    last = max(seen)[2]
    return second_id if last == first_id else first_id


# ── Equipment ────────────────────────────────────────────────────────────────

def _equipment(profile) -> dict:
    if profile is None or not profile.equipment_json:
        return {}
    try:
        data = json.loads(profile.equipment_json)
        return data if isinstance(data, dict) else {}
    except (ValueError, TypeError):
        logger.warning("equipment_json unreadable; using defaults")
        return {}


def achievable_loads(profile) -> list[float]:
    """Every dumbbell weight that can be built from the plates owned.

    Plates load symmetrically across two dumbbells, so they are consumed in
    fours: a pair per dumbbell, one on each end.
    """
    bar = profile.dumbbell_bar_kg if profile and profile.dumbbell_bar_kg is not None else 0.0
    plates = dict(DEFAULT_PLATES)
    data = _equipment(profile)
    if isinstance(data.get("plates"), dict) and data["plates"]:
        try:
            plates = {float(k): int(v) for k, v in data["plates"].items()}
        except (ValueError, TypeError):
            pass

    pairs = []
    for weight, count in plates.items():
        pairs += [weight * 2] * (count // 2 // 2)
    totals = {0.0}
    for p in pairs:
        totals |= {t + p for t in totals}
    # A load has to weigh something: an empty plastic bar is not a rung.
    return sorted(w for w in (round(bar + t, 2) for t in totals) if w > 0)


def achievable_bands(profile) -> list[float]:
    """Band resistances owned, lightest first."""
    bands = _equipment(profile).get("bands")
    if isinstance(bands, list) and bands:
        try:
            return sorted({float(b) for b in bands})
        except (ValueError, TypeError):
            pass
    return []


def _next_load(current, loads, up=True):
    """The next buildable load above or below the current one."""
    if not loads:
        return current
    if current is None:
        return loads[0]
    if up:
        higher = [w for w in loads if w > current + 1e-6]
        return higher[0] if higher else current
    lower = [w for w in loads if w < current - 1e-6]
    return lower[-1] if lower else loads[0]


# Needs nothing, so it is never something to own.
ALWAYS_AVAILABLE = {"bodyweight", "none"}


def available_equipment(profile) -> set | None:
    """What the user has. None means no restriction — assume everything."""
    owned = _equipment(profile).get("available")
    if not isinstance(owned, list):
        return None
    return {str(x) for x in owned} | ALWAYS_AVAILABLE


def strength_spacing(profile) -> str:
    """"alternate" (a day between strength sessions) or "daily"."""
    value = _equipment(profile).get("strength_spacing")
    return value if value in ("alternate", "daily") else "alternate"


# Stand-ins for kit that is not there. Not easier, just equipment-free. Anything
# with no honest equivalent is left out rather than replaced with something
# unrelated.
TRAVEL_SUBSTITUTES = {
    "goblet squat": ("Wide Leg Squat", "reps", 8, 15),
    "box squat": ("Wide Leg Squat", "reps", 8, 15),
    "split squat": ("Lunge", "reps", 6, 12),
    "single leg squat": ("Lunge", "reps", 6, 12),
    "romanian deadlift": ("Single Leg Glute Bridge", "reps", 8, 15),
    "spanish squat": ("Wall Sit", "iso", 20, 45),
    "terminal knee extension": ("Quad Set", "iso", 10, 30),
    "standing hip abduction": ("Side Lying Hip Abduction", "reps", 10, 20),
    "clamshell": ("Clamshell", "reps", 10, 20),
    "lateral band walk": ("Side Lying Hip Abduction", "reps", 10, 20),
    "dumbbell shoulder press": ("Pike Push Up", "reps", 5, 12),
    "dumbbell floor press": ("Push Up", "reps", 8, 15),
    "band pull apart": ("Prone Y Raise", "reps", 8, 15),
    "standing calf raise": ("Standing Calf Raise", "reps", 12, 20),
    "tube seated row": ("Dumbbell Row", "load", 8, 12),
    "tube single arm row": ("Dumbbell Row", "load", 8, 12),
    "tube face pull": ("Band Pull Apart", "reps", 12, 20),
    "band hip flexion": ("Active Straight-Leg Raise Hold", "iso", 8, 15),
}


def _equipment_swap(name, equipment, by_name, available):
    """Replace an exercise needing kit that is not there. None means drop it."""
    if available is None or equipment in available:
        return "keep"
    spec = TRAVEL_SUBSTITUTES.get(name.strip().lower())
    if spec is None:
        return None
    sub_name, scheme, low, high = spec
    ex = by_name.get(sub_name.strip().lower())
    if ex is None or ex.equipment not in available:
        return None
    return Block(sub_name, scheme, 3, low, high), ex


# Easier versions of the same movement, hardest first. Used only once a target
# has stalled and cannot drop any further.
REGRESSIONS = {
    "goblet squat": [("Box Squat", "load", 8, 12),
                     ("Wide Leg Squat", "reps", 8, 15),
                     ("Spanish Squat", "iso", 20, 45)],
    "box squat": [("Wide Leg Squat", "reps", 8, 15),
                  ("Spanish Squat", "iso", 20, 45)],
    "wide leg squat": [("Spanish Squat", "iso", 20, 45),
                       ("Wall Sit", "iso", 20, 45)],
    "split squat": [("Lunge", "reps", 6, 12),
                    ("Wide Leg Squat", "reps", 8, 15)],
    "lunge": [("Wide Leg Squat", "reps", 8, 15)],
    "single leg squat": [("Split Squat", "load", 6, 10),
                         ("Wide Leg Squat", "reps", 8, 15)],
    "anterior step down": [("Lateral Step Down", "reps", 5, 10),
                           ("Supported Single Leg Squat", "reps", 5, 12),
                           ("Single Leg Balance", "iso", 10, 30),
                           ("Spanish Squat", "iso", 20, 45)],
    "lateral step down": [("Supported Single Leg Squat", "reps", 5, 12),
                          ("Single Leg Balance", "iso", 10, 30),
                          ("Spanish Squat", "iso", 20, 45)],
    "supported single leg squat": [("Single Leg Balance", "iso", 10, 30),
                                   ("Spanish Squat", "iso", 20, 45)],
    "single leg balance": [("Spanish Squat", "iso", 20, 45)],
    "spanish squat": [("Wall Sit", "iso", 20, 45)],
    "push up": [("Incline Push Up", "reps", 5, 12)],
    "romanian deadlift": [("Single Leg Glute Bridge", "reps", 8, 15)],
    "tricep dip": [("Incline Push Up", "reps", 5, 12)],
}


# ── History ──────────────────────────────────────────────────────────────────

class History:
    """Every logged set for one person, read once and grouped by exercise.

    `forget_before` and `forget_ids` leave out what those exercises logged
    before a date, so they restart from the bottom of their range. A rehab
    programme uses this so the injured area does not pick up at the level that
    hurt it. `restarted` names the exercises that had something left out.
    """

    def __init__(self, db, user_id, forget_before=None, forget_ids=()):
        rows = (
            db.query(SetLog, WorkoutSession)
            .join(WorkoutSession, SetLog.session_id == WorkoutSession.session_id)
            .filter(SetLog.user_id == user_id).all()
        )
        self.by_exercise, self.by_session = {}, {}
        self.restarted = set()
        for st, s in rows:
            if not s.date_time:
                continue
            if (forget_before is not None and st.exercise_id in forget_ids
                    and _naive(s.date_time) < forget_before):
                self.restarted.add(st.exercise_id)
                continue
            self.by_exercise.setdefault(st.exercise_id, []).append((st, s))
            self.by_session.setdefault(st.session_id, []).append(st)

    def sets_of(self, session):
        return self.by_session.get(session.session_id, [])

    def sessions_for(self, exercise_id, scheme):
        """One summary per session that included this exercise, oldest first.

        `top` is the best set and stands for what was being aimed at — the
        runner pre-fills the target, so the best set is the target unless more
        was done. `weakest` is the worst set; when it falls short of `top`, the
        target was not completed.
        """
        field = "hold_seconds" if scheme == "iso" else "reps"
        grouped = {}
        for st, s in self.by_exercise.get(exercise_id, []):
            grouped.setdefault(s.session_id, (s, []))[1].append(st)
        out = []
        for s, sets in grouped.values():
            vals = [getattr(x, field) or 0 for x in sets]
            weights = [x.weight_kg for x in sets if x.weight_kg is not None]
            bands = [x.band_kg for x in sets if x.band_kg is not None]
            out.append({
                "when": s.date_time,
                "assessment": s.session_type == ASSESSMENT_SESSION,
                "n_sets": len(sets),
                "top": max(vals) if vals else 0,
                "weakest": min(vals) if vals else 0,
                "weight": max(weights) if weights else None,
                "band": max(bands) if bands else None,
            })
        out.sort(key=lambda r: r["when"])
        return out


def _naive(dt):
    return dt.replace(tzinfo=None) if dt is not None and dt.tzinfo else dt


def _level(r):
    """What a session was aimed at. A change in any part is a new level."""
    return (r["weight"], r["band"], r["top"])


def _is_complete(r, expected_sets):
    return r["n_sets"] >= expected_sets and r["weakest"] >= r["top"]


def progress_state(sessions, expected_sets, now=None):
    """How the current level is going: is a step due, or has it stalled?

    Pure — takes the session summaries from History.sessions_for — so the
    whole progression rule can be read, and tested, in one place.
    """
    now = now or datetime.utcnow()
    last = sessions[-1]

    # Back through the sessions while the level is unchanged.
    run = []
    for r in reversed(sessions):
        if _level(r) != _level(last):
            break
        run.append(r)
    completed = sum(1 for r in run if _is_complete(r, expected_sets))
    first_at_level = _naive(run[-1]["when"])
    days_at_level = (now - first_at_level).days
    days_since_last = (now - _naive(last["when"])).days

    last_complete = _is_complete(last, expected_sets)
    ready = (last_complete
             and completed >= COMPLETED_TO_STEP
             and days_at_level >= MIN_DAYS_AT_LEVEL
             and days_since_last <= LAYOFF_DAYS)

    # Stalled: the last STALL_SESSIONS attempts at this level all fell short
    # on a set that was actually attempted. Stopping early — fewer sets — is a
    # choice, not a failure, and never counts towards a stall.
    tries = run[:STALL_SESSIONS]
    stalled = (len(tries) == STALL_SESSIONS
               and all(r["n_sets"] >= expected_sets and r["weakest"] < r["top"]
                       for r in tries))

    if ready:
        why = ""
    elif not last_complete:
        why = "not finished last time"
    elif days_since_last > LAYOFF_DAYS:
        why = f"first time back in {days_since_last} days"
    elif completed < COMPLETED_TO_STEP:
        why = f"{completed} of {COMPLETED_TO_STEP} completed sessions at this level"
    else:
        why = (f"{days_at_level} of {MIN_DAYS_AT_LEVEL} days at this level")
    return {"ready": ready, "stalled": stalled, "why": why,
            "complete": last_complete, "days_since_last": days_since_last}


def _stalled(hist, exercise_id, scheme, expected_sets):
    sessions = hist.sessions_for(exercise_id, scheme)
    return bool(sessions) and progress_state(sessions, expected_sets)["stalled"]


def _substitute(hist, name, by_name):
    """The easiest-first alternative the user owns and is not also stuck on."""
    for sub_name, scheme, low, high in REGRESSIONS.get(name.strip().lower(), []):
        ex = by_name.get(sub_name.strip().lower())
        if ex is None:
            continue
        if _stalled(hist, ex.exercise_id, scheme, 3 * (2 if ex.is_unilateral else 1)):
            continue
        return Block(sub_name, scheme, 3, low, high), ex
    return None


def _band_for(ex, weight, bands, last_band):
    """Which band to offer, for any exercise that uses one."""
    if ex.equipment != "band" or not bands:
        return None
    if last_band is not None:
        return last_band
    # Where the band holds you up, a stiffer one is easier, so start stiffest.
    if (ex.exercise_name or "").strip().lower() in ASSIST_BANDS:
        return bands[-1]
    return weight if weight is not None else bands[0]


# ── One exercise ─────────────────────────────────────────────────────────────

def _prescribe(block, ex, hist, loads, bands, fixed_dose=False):
    """Turn one template block plus history into a concrete instruction."""
    sets = block.sets
    expected = block.sets * (2 if ex.is_unilateral else 1)
    sessions = (hist.sessions_for(ex.exercise_id, block.scheme)
                if block.scheme != "check" else [])
    last = sessions[-1] if sessions else None
    state = progress_state(sessions, expected) if sessions else None

    target, weight, band, why = None, None, None, ""
    exhausted = False

    assists = (ex.exercise_name or "").strip().lower() in ASSIST_BANDS
    resists = bool(bands) and ex.equipment == "band" and not assists
    last_band = last["band"] if last else None

    if block.scheme == "check":
        if (ex.category or "") == "conditioning":
            detail = (f"{block.low}-{block.high} min" if block.high else "Get it done")
            why = "Judge it by breath, not by pulse."
        else:
            detail = "Practise it"
            why = ""

    elif fixed_dose:
        # Pelvic floor work answers to frequency, not to load: a full-length
        # hold every day, which neither climbs nor drops.
        target = block.high or block.low
        detail = f"{sets} x {target}s hold"
        why = "A daily dose — the same every day."

    else:
        top = min(last["top"], block.high) if last else 0
        if last and last["weight"] is not None:
            weight = last["weight"]
            # A load logged below the lightest buildable one reads as that one.
            if loads and weight < loads[0]:
                weight = loads[0]

        if last is None:
            target = block.low
            if block.scheme == "load":
                weight = loads[0] if loads else None
            why = ("Restarted with this programme — from the bottom of the "
                   "range, not where you left it."
                   if ex.exercise_id in hist.restarted
                   else "First time — start at the bottom of the range.")

        elif last["assessment"]:
            if block.scheme == "load":
                target = block.low
                why = (f"From your assessment at {weight}kg: starting at the "
                       f"bottom of the range at that load.")
            else:
                target = max(1, min(int(last["top"] * ASSESSMENT_FACTOR), block.high))
                unit = "s" if block.scheme == "iso" else ""
                why = (f"From your assessment ({last['top']}{unit}): working sets "
                       f"start at about three quarters of it.")

        elif state["stalled"]:
            if block.scheme == "load":
                weight_down = _next_load(weight, loads, up=False)
                if weight_down == weight:
                    exhausted = True
                target, weight = block.low, weight_down
                why = (f"Not finished in {STALL_SESSIONS} sessions running — "
                       f"back a weight to build up again.")
            else:
                floor = SECONDS_FLOOR if block.scheme == "iso" else REPS_FLOOR
                target = max(floor, int(last["top"] * STALL_FACTOR))
                if target >= last["top"]:
                    exhausted = True
                    target = last["top"]
                why = (f"Not finished in {STALL_SESSIONS} sessions running — "
                       f"dropping back to build up again.")

        elif not state["ready"]:
            # Repeat. If the last attempt fell short, repeat that same target;
            # no point asking for more than was aimed at.
            target = max(top, 1)
            why = f"Same again — {state['why']}."

        else:
            target, weight, band, why = _step_up(block, top, weight, last_band,
                                                 loads, bands, resists)
            if (block.scheme == "load" and weight and last["weight"]
                    and (weight - last["weight"]) / last["weight"] > BIG_STEP_PCT
                    and sets > 1):
                sets -= 1
                why += f" A big jump, so {sets} sets this first time."

        unit = "s hold" if block.scheme == "iso" else " reps"
        detail = f"{sets} x {target}{unit}"
        if ex.is_unilateral:
            detail += " each side"
        if block.scheme == "load" and weight is not None:
            detail += f" @ {weight}kg per dumbbell"

        if last is not None and state and state["days_since_last"] >= 8:
            why = f"{why} Last done {state['days_since_last']} days ago."

    if band is None:
        band = _band_for(ex, weight if resists else None, bands, last_band)
        if band is None and resists:
            band = bands[0]

    return {
        "exercise_id": ex.exercise_id,
        "exercise": ex.exercise_name,
        "target": ex.target,
        "equipment": ex.equipment,
        "scheme": block.scheme,
        "prescription": detail,
        "why": why.strip(),
        "form_cues": ex.form_cues,
        "video_url": ex.video_url,
        "sets": sets,
        "target_reps": target if block.scheme in ("reps", "load") else None,
        "target_seconds": target if block.scheme == "iso" else None,
        "target_weight": weight if block.scheme == "load" else None,
        "target_band": band,
        "per_side": bool(ex.is_unilateral),
        "exhausted": exhausted,
    }


def _step_up(block, top, weight, last_band, loads, bands, resists):
    """One step up. Returns (target, weight, band, why)."""
    if block.scheme == "iso":
        if top >= block.high:
            return block.high, None, None, f"At the top of the range ({block.high}s) — hold here."
        target = min(block.high, top + HOLD_STEP)
        return target, None, None, f"Done in full twice over a week — up to {target}s."

    if top < block.high:
        return top + 1, weight, None, f"Done in full twice over a week — one more rep."

    # At the top of the range: the next weight or band, reps back to the bottom.
    if block.scheme == "load":
        heavier = _next_load(weight, loads, up=True)
        if heavier is not None and weight is not None and heavier > weight:
            return (block.low, heavier, None,
                    f"Top of the range done in full twice over a week — up to "
                    f"{heavier}kg, reps back to {block.low}.")
        return block.high, weight, None, "Top of the range at your heaviest weight — hold here."

    if resists:
        heavier = _next_load(last_band, bands, up=True)
        if heavier is not None and last_band is not None and heavier > last_band:
            return (block.low, None, heavier,
                    f"Top of the range done in full twice over a week — up to "
                    f"the {heavier}kg band, reps back to {block.low}.")
    return block.high, None, None, "At the top of the range — hold here and slow the tempo."


# ── Phase and day ────────────────────────────────────────────────────────────

def _substantial(sets, names_by_id, strength_names) -> bool:
    covered = {names_by_id[st.exercise_id].strip().lower()
               for st in sets if st.exercise_id in names_by_id}
    return len(covered & strength_names) >= MIN_EXERCISES_FOR_CREDIT


def current_phase(db, user_id, focus=None, hist=None) -> dict:
    """Which phase, by the number of strength sessions done."""
    hist = hist or History(db, user_id)
    focus = focus or user_focus(db, user_id)
    prog = program(focus)
    phases = prog["phases"]
    since = None
    if prog.get("phases_from_start"):
        since = programme_start(db.query(TrainingProfile).filter(
            TrainingProfile.user_id == user_id).first(), focus)
    strength_names = {
        b.name.strip().lower()
        for prog in PROGRAMS.values()
        for spec in prog["phases"].values()
        for day in spec["days"].values()
        for b in day
    }
    names_by_id = {e.exercise_id: e.exercise_name for e in
                   db.query(Exercise).filter(Exercise.user_id == user_id).all()}
    done = sum(
        1 for s in db.query(WorkoutSession).filter(
            WorkoutSession.user_id == user_id,
            WorkoutSession.session_type == "strength").all()
        if (since is None or (s.date_time and _naive(s.date_time) >= since))
        and _substantial(hist.sets_of(s), names_by_id, strength_names)
    )
    phase = 3 if done >= PHASE_3_AT else 2 if done >= PHASE_2_AT else 1
    if phase == 3:
        to_advance = "already at the top phase"
    else:
        remaining = (PHASE_2_AT if phase == 1 else PHASE_3_AT) - done
        to_advance = (f"{remaining} more strength session"
                      f"{'' if remaining == 1 else 's'} "
                      f"({MIN_EXERCISES_FOR_CREDIT}+ exercises to count)")
    return {"phase": phase, "label": phases[phase]["label"],
            "aim": phases[phase]["aim"], "sessions_done": done,
            "to_advance": to_advance}


def choose_kind(db, user_id, tz_offset) -> dict:
    """Strength today, or practice and the maintenance work?"""
    today = (datetime.utcnow() - timedelta(minutes=tz_offset)).date()
    if today.weekday() == REST_WEEKDAY:
        return {"kind": "rest",
                "why": "Rest day — your own practice and stretching only."}

    profile = db.query(TrainingProfile).filter(
        TrainingProfile.user_id == user_id).first()
    if strength_spacing(profile) == "daily":
        return {"kind": "strength",
                "why": "Training every day, with the emphasis rotating."}

    last = None
    for s in db.query(WorkoutSession).filter(
            WorkoutSession.user_id == user_id,
            WorkoutSession.session_type == "strength").all():
        if s.date_time:
            d = _local_date(s.date_time, tz_offset)
            if last is None or d > last:
                last = d
    if last is None:
        return {"kind": "strength", "why": "No strength session logged yet — start here."}
    gap = (today - last).days
    if gap >= 2:
        return {"kind": "strength", "why": f"Last strength session was {gap} days ago."}
    return {"kind": "practice",
            "why": "Strength was " + ("today" if gap == 0 else "yesterday")
                   + " — today is practice plus maintenance."}


# ── Stretches ────────────────────────────────────────────────────────────────

def _expand_mobility(db, user_id, blocks, templates, by_id, by_name,
                     pin=(), pin_why=None):
    """Turn each "Stretches" placeholder into the stretches it stands for."""
    by_target = {}
    for item in blocks:
        if item.get("group") == "practice":
            continue
        ex = by_id.get(item["exercise_id"])
        if ex is not None and ex.target:
            by_target.setdefault(ex.target, []).append(item["exercise"])

    # Pin the kick ladder for someone whose programme includes kicking.
    kicks = any(any(w in block.name.lower() for w in ("side kick", "kung fu"))
                for block, _, _ in templates)
    rotation = db.query(WorkoutSession).filter(
        WorkoutSession.user_id == user_id).count()

    expanded = []
    for item in blocks:
        ex = by_id.get(item["exercise_id"])
        if (ex is None or ex.category != "mobility"
                or item.get("group") != "practice"):
            expanded.append(item)
            continue
        slot = item.get("slot") or "after"
        routine = routine_for(slot, by_target, kicks=kicks, rotation=rotation,
                              pin=pin, pin_why=pin_why)

        steps = []
        for s in routine:
            sx = by_name.get(s["name"].strip().lower())
            if sx is None:
                continue
            scheme = scheme_for_seconds(s["seconds"])
            rounds = s.get("sets", 1)
            if scheme == "iso":
                detail = (f"{rounds} x {s['seconds']}s hold" if rounds > 1
                          else f"{s['seconds']}s hold")
                if s["per_side"]:
                    detail += " each side"
            else:
                detail = "Work through it" + (" each side" if s["per_side"] else "")
            steps.append({
                "exercise_id": sx.exercise_id, "exercise": sx.exercise_name,
                "target": sx.target, "equipment": sx.equipment,
                "scheme": scheme, "prescription": detail, "why": s["why"],
                "form_cues": s["cues"], "video_url": s["video_url"] or sx.video_url,
                "sets": rounds, "target_reps": None,
                "target_seconds": s["seconds"] or None,
                "target_weight": None, "target_band": None,
                "per_side": s["per_side"],
                "group": "mobility", "slot": slot,
            })

        if steps:
            if slot == "after" and any(s["name"] in LADDER_NAMES for s in routine):
                steps[-1]["routine_note"] = LADDER_NOTE
            expanded.extend(steps)
        else:
            # Nothing in the library to point at yet: keep it as a named list.
            item["routine"] = routine
            item["routine_note"] = LADDER_NOTE if kicks and slot == "after" else None
            expanded.append(item)
    return expanded


# ── The session ──────────────────────────────────────────────────────────────

def _prescribe_blocks(hist, templates, by_name, by_id, loads, bands, available):
    """Every template as an instruction. Returns (blocks, missing, dropped)."""
    blocks, missing, dropped, used_ids = [], [], [], set()
    for block, group, slot in templates:
        ex = by_name.get(block.name.strip().lower())
        if ex is None:
            missing.append(block.name)
            continue

        swapped_from = None
        swap = _equipment_swap(block.name, ex.equipment, by_name, available)
        if swap is None:
            dropped.append(ex.exercise_name)
            continue
        if swap != "keep":
            swapped_from = block.name
            block, ex = swap
        if ex.exercise_id in used_ids:
            continue

        item = _prescribe(block, ex, hist, loads, bands,
                          fixed_dose=(group == "pelvic"))

        if item.pop("exhausted", False):
            sub = _substitute(hist, block.name, by_name)
            if sub is None:
                item["why"] += (" No easier version of this is in your library — "
                                "skip it or swap it for something you can finish.")
            elif sub[1].exercise_id not in used_ids:
                sub_block, sub_ex = sub
                was = ex.exercise_name
                first_time = not hist.sessions_for(sub_ex.exercise_id, sub_block.scheme)
                item = _prescribe(sub_block, sub_ex, hist, loads, bands)
                item.pop("exhausted", None)
                item["substituted_from"] = was
                item["notice"] = (
                    f"{was} has not been finished in {STALL_SESSIONS} sessions "
                    f"running, so it has been swapped for {sub_ex.exercise_name} — "
                    f"the same movement, made easier."
                ) if first_time else None
                item["why"] = f"Replacing {was}. {item['why']}".strip()

        used_ids.add(item["exercise_id"])
        item["group"] = group
        item["slot"] = slot
        if swapped_from and item["exercise"] != swapped_from:
            item["equipment_substitute"] = swapped_from
            item["why"] = (f"Standing in for {swapped_from}, which needs kit you "
                           f"have not marked as available. {item['why']}").strip()
        blocks.append(item)
    return blocks, missing, dropped


def _notes(profile, missing, dropped):
    notes = []
    if profile is None or profile.dumbbell_bar_kg is None:
        notes.append("Weigh a bare dumbbell bar and save it in Setup — every "
                     "load assumes the bar is included.")
    if missing:
        notes.append("Not in your library yet: " + ", ".join(missing) + ".")
    if dropped:
        notes.append("Left out because nothing you have can stand in for: "
                     + ", ".join(sorted(set(dropped))) + ".")
    return notes


def _practice_templates(db, user_id, focus):
    """The user's own routine, or the programme default if they have none."""
    rows = db.query(PracticeItem).filter(PracticeItem.user_id == user_id).all()
    if not rows:
        return PRACTICE.get(focus, PRACTICE[DEFAULT_FOCUS]), None
    practice, due_form = {"before": [], "after": []}, None
    for item in sorted(rows, key=lambda i: (i.position, i.practice_item_id)):
        if item.exercise is None:
            continue
        name = item.exercise.exercise_name
        if item.alternates_with_id and item.alternate is not None:
            due_id = due_of_pair(db, user_id, item.exercise_id, item.alternates_with_id)
            name = (item.exercise.exercise_name if due_id == item.exercise_id
                    else item.alternate.exercise_name)
            due_form = name
        practice.setdefault(item.slot, []).append(
            Block(name, item.scheme, item.sets, item.low, item.high))
    return practice, due_form


def build_session(db, user_id, day=None, tz_offset=0, kind=None) -> dict:
    """The whole prescription for the next session."""
    focus = user_focus(db, user_id)
    prog = program(focus)
    profile = db.query(TrainingProfile).filter(
        TrainingProfile.user_id == user_id).first()
    loads = achievable_loads(profile)
    bands = achievable_bands(profile)
    available = available_equipment(profile)

    by_name = {
        e.exercise_name.strip().lower(): e
        for e in db.query(Exercise).filter(
            Exercise.user_id == user_id, Exercise.is_archived.is_(False)).all()
    }
    by_id = {e.exercise_id: e for e in by_name.values()}

    restart = prog.get("restart_targets") or set()
    start = programme_start(profile, focus) if restart else None
    hist = History(db, user_id, forget_before=start,
                   forget_ids={i for i, e in by_id.items() if e.target in restart})
    phase = current_phase(db, user_id, focus, hist)

    if day not in DAY_ORDER:
        day = DAY_ORDER[phase["sessions_done"] % len(DAY_ORDER)]

    decision = ({"kind": kind, "why": "Chosen by you."}
                if kind in ("strength", "practice")
                else choose_kind(db, user_id, tz_offset))

    practice, due_form = _practice_templates(db, user_id, focus)
    spec = prog["phases"][phase["phase"]]
    if decision["kind"] == "strength":
        middle = [(b, "strength") for b in spec["days"][day]]
        theme = spec["themes"][day]
    elif decision["kind"] == "rest":
        middle = []
        theme = "Rest day — a walk, practice and stretching"
    else:
        middle = [(b, "maintenance") for b in prog["maintenance"]]
        theme = "Practice and maintenance"
    middle += [(b, "pelvic") for b in DAILY]

    templates = [(b, "practice", "before") for b in practice["before"]]
    templates += [(b, g, None) for b, g in middle]
    templates += [(b, "practice", "after") for b in practice["after"]]

    blocks, missing, dropped = _prescribe_blocks(
        hist, templates, by_name, by_id, loads, bands, available)
    blocks = _expand_mobility(db, user_id, blocks, templates, by_id, by_name,
                              pin=prog.get("stretch_pins", ()),
                              pin_why=prog.get("stretch_pin_why"))

    return {
        "day": day,
        "phase": phase,
        "blocks": blocks,
        "notes": _notes(profile, missing, dropped),
        "achievable_loads": loads,
        "bands": bands,
        "tai_chi_form_due": due_form,
        "available_equipment": sorted(available) if available else None,
        "focus": focus,
        "focus_label": prog["label"],
        "kind": decision["kind"],
        "kind_why": decision["why"],
        "theme": theme,
    }


# ── Walks and the fortnight ahead ────────────────────────────────────────────

def aerobic_today(db, user_id, tz_offset=0):
    """The walk scheduled for today, and whether it has been done."""
    today = (datetime.utcnow() - timedelta(minutes=tz_offset)).date()
    blocks = CONDITIONING.get(today.weekday(), [])
    if not blocks:
        return None
    block = blocks[0]

    ex = next((e for e in db.query(Exercise).filter(
        Exercise.user_id == user_id, Exercise.is_archived.is_(False)).all()
        if (e.exercise_name or "").strip().lower() == block.name.strip().lower()), None)
    done = next((s for s in db.query(WorkoutSession).filter(
        WorkoutSession.user_id == user_id,
        WorkoutSession.session_type == AEROBIC_SESSION).all()
        if s.date_time and _local_date(s.date_time, tz_offset) == today), None)

    return {
        "exercise": block.name,
        "exercise_id": ex.exercise_id if ex else None,
        "low": block.low, "high": block.high,
        "prescription": f"{block.low}-{block.high} min",
        "form_cues": ex.form_cues if ex else None,
        "why": "Judge it by breath, not by pulse.",
        "done": bool(done),
        "logged_minutes": done.duration_min if done else None,
        "session_id": done.session_id if done else None,
    }


def upcoming(db, user_id, days=14, tz_offset=0):
    """What the next fortnight is shaped like, so it can be planned around."""
    focus = user_focus(db, user_id)
    prog = program(focus)
    phase = current_phase(db, user_id, focus)
    spacing = strength_spacing(db.query(TrainingProfile).filter(
        TrainingProfile.user_id == user_id).first())
    today = (datetime.utcnow() - timedelta(minutes=tz_offset)).date()

    done = phase["sessions_done"]
    out = []
    for offset in range(days):
        when = today + timedelta(days=offset)
        row = {"date": when.isoformat(), "weekday": when.strftime("%a"),
               "today": offset == 0}
        if when.weekday() == REST_WEEKDAY:
            row.update(kind="rest", day=None,
                       theme="Rest day — a walk, practice and stretching")
        elif spacing != "daily" and offset and out and out[-1]["kind"] == "strength":
            row.update(kind="practice", day=None, theme="Practice and maintenance")
        else:
            letter = DAY_ORDER[done % len(DAY_ORDER)]
            done += 1
            row.update(kind="strength", day=letter,
                       theme=prog["phases"][phase["phase"]]["themes"][letter])
        cond = CONDITIONING.get(when.weekday(), [])
        row["aerobic"] = (f"{cond[0].name} — {cond[0].low}-{cond[0].high} min"
                          if cond else None)
        out.append(row)

    return {"days": out, "phase": phase["phase"], "phase_label": phase["label"],
            "focus": focus,
            "caveat": "A projection, not a promise. The rotation counts "
                      "sessions rather than dates, so a skipped day shifts "
                      "everything after it."}
