"""The training programmes themselves, separate from the engine that runs them.

The engine — progression, stalls and equipment substitution — is about
managing load and knows nothing about anybody's
goals. What differs between people is which exercises, in what order, and
what the baseline tests are. That lives here.

Three programmes for now. "general" is the default and suits someone who
wants to keep or build overall strength. "knee" front-loads knee tolerance
work and is for someone whose knees are the limiting factor. "neck" is a
gentle rehab for desk-posture neck and shoulder pain.

Adding a third means adding an entry to PROGRAMS; the engine needs no changes.
"""
from collections import namedtuple

# scheme: iso (hold seconds) | reps (bodyweight reps) | load (double
# progression) | check (nothing to count, it either happened or it did not)
Block = namedtuple("Block", "name scheme sets low high")


# ──────────────────────────────────────────────────────────────────────────
# General
# ──────────────────────────────────────────────────────────────────────────

GENERAL_PHASES = {
    1: {
        "label": "Groundwork",
        "aim": "Learn the patterns and build tolerance before adding load.",
        "themes": {"A": "Squat and push", "B": "Hinge and pull",
                   "C": "Single-leg and core"},
        "days": {
            "A": [
                Block("Wide Leg Squat", "reps", 3, 8, 15),
                Block("Push Up", "reps", 3, 5, 12),
                Block("Glute Bridge", "reps", 3, 10, 20),
                Block("Plank", "iso", 3, 20, 45),
                Block("Standing Calf Raise", "reps", 3, 12, 20),
            ],
            "B": [
                Block("Single Leg Glute Bridge", "reps", 3, 8, 15),
                Block("Prone Y Raise", "reps", 3, 8, 15),
                Block("Bird Dog", "reps", 3, 6, 12),
                Block("Side Plank", "iso", 3, 20, 40),
                Block("Tibialis Raise", "reps", 3, 12, 20),
            ],
            "C": [
                Block("Lunge", "reps", 3, 6, 12),
                Block("Incline Push Up", "reps", 3, 8, 15),
                Block("Side Lying Hip Abduction", "reps", 3, 10, 20),
                Block("Dead Bug", "reps", 3, 6, 12),
                Block("Sit Up", "reps", 3, 8, 15),
            ],
        },
    },
    2: {
        "label": "Build",
        "aim": "Add external load to patterns you can already do well.",
        "themes": {"A": "Squat and push", "B": "Hinge and pull",
                   "C": "Single-leg and core"},
        "days": {
            "A": [
                Block("Goblet Squat", "load", 3, 8, 12),
                Block("Push Up", "reps", 3, 8, 15),
                Block("Dumbbell Row", "load", 3, 8, 12),
                Block("Plank", "iso", 3, 30, 60),
                Block("Standing Calf Raise", "reps", 3, 12, 20),
            ],
            "B": [
                Block("Romanian Deadlift", "load", 3, 8, 12),
                Block("Dumbbell Shoulder Press", "load", 3, 8, 12),
                Block("Glute Bridge", "reps", 3, 12, 20),
                Block("Side Plank", "iso", 3, 30, 45),
                Block("Tibialis Raise", "reps", 3, 15, 20),
            ],
            "C": [
                Block("Split Squat", "load", 3, 6, 10),
                Block("Dumbbell Floor Press", "load", 3, 8, 12),
                Block("Side Lying Hip Abduction", "reps", 3, 12, 20),
                Block("Dead Bug", "reps", 3, 8, 15),
                Block("Bicep Curl", "load", 2, 10, 15),
            ],
        },
    },
    3: {
        "label": "Strength",
        "aim": "Heavier work across the same three patterns.",
        "themes": {"A": "Squat and push", "B": "Hinge and pull",
                   "C": "Single-leg and core"},
        "days": {
            "A": [
                Block("Goblet Squat", "load", 4, 6, 10),
                Block("Dumbbell Floor Press", "load", 3, 8, 12),
                Block("Dumbbell Row", "load", 3, 8, 12),
                Block("Plank", "iso", 3, 45, 75),
                Block("Standing Calf Raise", "reps", 3, 12, 20),
            ],
            "B": [
                Block("Romanian Deadlift", "load", 4, 6, 10),
                Block("Dumbbell Shoulder Press", "load", 3, 8, 12),
                Block("Split Squat", "load", 3, 8, 12),
                Block("Side Plank", "iso", 3, 40, 60),
                Block("Bird Dog", "reps", 3, 8, 12),
            ],
            "C": [
                Block("Box Squat", "load", 3, 8, 12),
                Block("Push Up", "reps", 3, 10, 20),
                Block("Dumbbell Row", "load", 3, 8, 12),
                Block("Side Lying Hip Abduction", "reps", 3, 12, 20),
                Block("Bicep Curl", "load", 2, 10, 15),
            ],
        },
    },
}

GENERAL_MAINTENANCE = [
    Block("Glute Bridge", "reps", 2, 10, 20),
    Block("Plank", "iso", 2, 20, 45),
]

# Submaximal throughout. A one-rep max is the highest-risk thing a programme
# can ask of someone new to lifting, and a rep test gives the same information.
GENERAL_ASSESSMENT = [
    ("Wide Leg Squat", "Max controlled reps, stopping 2 short of failure. Stop at 25.",
     "Sets the starting point for squatting."),
    ("Push Up", "Max reps, stopping 2 short of failure. Drop to your knees rather "
                "than letting the hips sag.", "Baseline for pushing."),
    ("Prone Y Raise", "Max controlled reps, stopping 2 short. Stop at 20.",
     "Baseline for the upper back."),
    ("Single Leg Glute Bridge", "Max controlled reps per side, stopping 2 short.",
     "Baseline for hips and hamstrings."),
    ("Plank", "Hold until form breaks. Stop at 90s.", "Baseline for the core."),
    ("Side Plank", "Hold until the hips drop. Stop at 60s.",
     "Baseline for the sides, which most people are weaker at."),
    ("Wall Sit", "Hold at a comfortable depth. Stop at 60s.",
     "Shows how much your legs tolerate before load is added."),
    ("Standing Calf Raise", "Max controlled reps. Stop at 30.", "Baseline for calves."),
]


# ──────────────────────────────────────────────────────────────────────────
# Knee stability
# ──────────────────────────────────────────────────────────────────────────

KNEE_PHASES = {
    1: {
        "label": "Settle",
        "aim": "Calm the knees down and build tolerance without loaded squatting, "
               "while covering the rest of the body with what needs no equipment.",
        "themes": {"A": "Knees, push and core",
                   "B": "Hips, pull and shins",
                   "C": "Single-leg control and pull"},
        "days": {
            # Six rather than five: knee work is the priority but it is not a
            # whole session, and pushing without pulling is how shoulders end
            # up rounded. Everything here needs bodyweight or a light band.
            "A": [
                Block("Spanish Squat", "iso", 3, 20, 45),
                Block("Terminal Knee Extension", "reps", 3, 10, 15),
                Block("Standing Hip Abduction", "reps", 3, 10, 15),
                Block("Push Up", "reps", 3, 5, 12),
                Block("Band Hip Flexion", "reps", 3, 8, 15),
                Block("Plank", "iso", 3, 20, 45),
            ],
            "B": [
                Block("Single Leg Glute Bridge", "reps", 3, 8, 15),
                Block("Lateral Band Walk", "reps", 3, 10, 15),
                Block("Tube Seated Row", "reps", 3, 10, 20),
                Block("Heel Drops", "reps", 3, 10, 20),
                Block("Tibialis Raise", "reps", 3, 12, 20),
                Block("Side Plank", "iso", 3, 20, 40),
            ],
            # Single-leg control, starting well below a step down. Terminal
            # knee extension is already on day A, so this slot goes to the
            # movement that actually needs building.
            "C": [
                Block("Wall Sit", "iso", 3, 20, 45),
                Block("Single Leg Balance", "iso", 3, 10, 30),
                Block("Supported Single Leg Squat", "reps", 3, 5, 12),
                Block("Clamshell", "reps", 3, 10, 20),
                Block("Tube Lat Pulldown", "reps", 3, 10, 20),
                Block("Sit Up", "reps", 3, 8, 15),
            ],
        },
    },
    2: {
        "label": "Load",
        "aim": "Eccentric control and light external load, with pulling matched "
               "to the pushing.",
        "themes": {"A": "Squat, pull and core",
                   "B": "Hinge, press and calves",
                   "C": "Single-leg control, press and pull"},
        "days": {
            "A": [
                Block("Spanish Squat", "iso", 2, 30, 45),
                Block("Goblet Squat", "load", 3, 8, 12),
                Block("Standing Hip Abduction", "reps", 3, 12, 15),
                Block("Dumbbell Row", "load", 3, 8, 12),
                Block("Push Up", "reps", 3, 8, 15),
                Block("Plank", "iso", 3, 30, 60),
            ],
            "B": [
                Block("Romanian Deadlift", "load", 3, 8, 12),
                Block("Single Leg Glute Bridge", "reps", 3, 10, 15),
                Block("Dumbbell Shoulder Press", "load", 3, 8, 12),
                Block("Tube Face Pull", "reps", 3, 12, 20),
                Block("Heel Drops", "reps", 3, 12, 20),
                Block("Side Plank", "iso", 3, 30, 45),
            ],
            "C": [
                Block("Lateral Step Down", "reps", 3, 5, 10),
                Block("Split Squat", "load", 3, 6, 10),
                Block("Dumbbell Floor Press", "load", 3, 8, 12),
                Block("Tube Lat Pulldown", "reps", 3, 12, 20),
                Block("Step Up", "load", 3, 6, 10),
                Block("Dead Bug", "reps", 3, 8, 15),
            ],
        },
    },
    3: {
        "label": "Build",
        "aim": "Heavier and deeper, towards downhill and telemark demands, on a "
               "balanced full-body base.",
        "themes": {"A": "Squat, press and pull",
                   "B": "Hinge, pull and press",
                   "C": "Step-downs, squat and pull"},
        "days": {
            "A": [
                Block("Goblet Squat", "load", 4, 6, 10),
                Block("Split Squat", "load", 3, 8, 12),
                Block("Standing Hip Abduction", "reps", 3, 12, 20),
                Block("Dumbbell Floor Press", "load", 3, 8, 12),
                Block("Farmer's Carry", "load", 3, 2, 4),
                Block("Plank", "iso", 3, 45, 75),
            ],
            "B": [
                Block("Romanian Deadlift", "load", 4, 6, 10),
                Block("Dumbbell Row", "load", 3, 8, 12),
                Block("Dumbbell Shoulder Press", "load", 3, 8, 12),
                Block("Single Leg Glute Bridge", "reps", 3, 12, 20),
                Block("Standing Calf Raise", "reps", 3, 12, 20),
                Block("Side Plank", "iso", 3, 40, 60),
            ],
            "C": [
                Block("Lateral Step Down", "reps", 3, 8, 12),
                Block("Anterior Step Down", "reps", 3, 8, 12),
                Block("Box Squat", "load", 3, 8, 12),
                Block("Tube Lat Pulldown", "reps", 3, 12, 25),
                Block("Bicep Curl", "load", 2, 10, 15),
                Block("Dead Bug", "reps", 3, 10, 20),
            ],
        },
    },
}

KNEE_MAINTENANCE = [
    Block("Terminal Knee Extension", "reps", 2, 10, 15),
    Block("Spanish Squat", "iso", 2, 20, 45),
]

KNEE_ASSESSMENT = [
    ("Spanish Squat", "Hold until form breaks or pain rises above 3/10. Stop at 60s.",
     "Sets the starting hold."),
    ("Wall Sit", "Same, at a depth that stays comfortable. Stop at 60s.",
     "Confirms the pain-free knee angle."),
    ("Terminal Knee Extension", "One set of up to 20 slow reps per leg, lightest band.",
     "Checks the band is light enough."),
    ("Lateral Step Down", "Lowest step you own. Reps until the knee dives inward.",
     "Finds the step height to start from."),
    ("Single Leg Glute Bridge", "Max controlled reps per side, stop 2 short of failure.",
     "Baseline for hip strength, which controls knee tracking."),
    ("Goblet Squat", "One dumbbell, a load you could do about 12 times. Stop 2 reps "
                     "short. Record the load and reps.", "Estimates the working load."),
    ("Push Up", "Max reps, stopping 2 short of failure.", "Baseline upper body."),
    ("Plank", "Hold until form breaks. Stop at 90s.", "Baseline core."),
]


# ──────────────────────────────────────────────────────────────────────────
# Neck and shoulders
# ──────────────────────────────────────────────────────────────────────────
#
# For desk posture that has flared up: head forward, shoulders rounded, stiff
# and sore across the neck and the tops of the shoulders. The usual picture
# behind that is two groups gone quiet and two doing too much. The deep neck
# flexors, at the front of the neck, are meant to hold the head over the
# shoulders. The muscles between and below the shoulder blades (lower and
# middle trapezius, serratus) are meant to hold the blades flat and back. When
# they are quiet, the upper trapezius, the levator scapulae and the chest take
# over. So the order here is to wake the quiet ones with light work first, and
# bring back the heavier upper-body work only on top of that.
#
# The same shape as the knee programme. The injured area gets the first
# exercises of each day, and the rest of the body carries on so that the
# tramping and bone work are not lost while the neck settles.
#
# What is out, and why:
#   * Overhead pressing and the farmer's carry. Both load the upper trapezius
#     hard, and that is the muscle that is already overworking. They come back
#     when you switch back to the knee programme.
#   * Dumbbell work for the legs in phase 1. Holding dumbbells loads the
#     shoulders too. Phase 1 legs are bodyweight or banded, and the dumbbells
#     return in phase 2. Both step-downs stay in from the start: downhill
#     control is what a tramp asks most of the knees, and it needs nothing in
#     the hands.
#   * Push ups and the dumbbell row until phase 3. Pushing starts at the wall.
#   * Sit ups and the front plank. A sit up pulls the head forward, which is
#     the posture being undone, and a plank holds the head up against gravity
#     with the shoulders carrying the body. Core work is still in every day,
#     as the dead bug, the bird dog or (from phase 2) the side plank: all done
#     with the head supported or in line.
#
# The upper-body exercises restart from the bottom of their range when the
# programme starts (see "restart_targets"). The engine would otherwise pick
# them up at the level last logged, and that level is the one that caused the
# flare. Leg exercises keep their history.
#
# Phases count from the day the programme was chosen ("phases_from_start"),
# not from every session ever done. Otherwise someone with months of history
# would start this programme in phase 3.

NECK_PHASES = {
    1: {
        "label": "Settle",
        "aim": "Wake up the deep neck muscles and the ones between the "
               "shoulder blades with light, slow work, and take the heavy "
               "pushing and pulling away while the neck calms down. Legs "
               "carry on without dumbbells.",
        "themes": {"A": "Neck, serratus and legs",
                   "B": "Neck, rotator cuff and step-downs",
                   "C": "Neck holds, shoulder blades and legs"},
        "days": {
            "A": [
                Block("Supine Chin Nod", "iso", 3, 10, 30),
                Block("Wall Push Up Plus", "reps", 3, 8, 15),
                Block("Prone T Raise", "reps", 3, 8, 15),
                Block("Spanish Squat", "iso", 3, 30, 45),
                Block("Anterior Step Down", "reps", 3, 8, 12),
                Block("Single Leg Glute Bridge", "reps", 3, 10, 15),
                Block("Dead Bug", "reps", 3, 8, 15),
            ],
            "B": [
                Block("Chin Tuck", "reps", 3, 8, 15),
                Block("Side Lying External Rotation", "reps", 3, 10, 20),
                Block("Wall Slide", "reps", 3, 8, 15),
                Block("Lateral Step Down", "reps", 3, 5, 10),
                Block("Heel Drops", "reps", 3, 12, 20),
                Block("Bird Dog", "reps", 3, 8, 12),
            ],
            "C": [
                Block("Neck Isometric Holds", "iso", 2, 5, 15),
                Block("Band Pull Apart", "reps", 3, 10, 20),
                Block("Dead Bug", "reps", 3, 8, 15),
                Block("Wall Sit", "iso", 3, 30, 45),
                Block("Standing Hip Abduction", "reps", 3, 12, 15),
                Block("Standing Calf Raise", "reps", 3, 12, 20),
            ],
        },
    },
    2: {
        "label": "Rebuild",
        "aim": "Build endurance in the neck, and bring the rows and face pulls "
               "back light, from the bottom of the range rather than where "
               "you left them. The dumbbells return for the legs.",
        "themes": {"A": "Neck endurance, row and squat",
                   "B": "Neck, upper back and hinge",
                   "C": "Neck holds, face pull and step-downs"},
        "days": {
            "A": [
                Block("Chin Tuck Head Lift", "iso", 3, 5, 20),
                Block("Tube Seated Row", "reps", 3, 10, 20),
                Block("Incline Push Up", "reps", 3, 8, 15),
                Block("Goblet Squat", "load", 3, 8, 12),
                Block("Spanish Squat", "iso", 2, 30, 45),
                Block("Dead Bug", "reps", 3, 8, 15),
            ],
            "B": [
                Block("Chin Tuck", "reps", 3, 10, 15),
                Block("Prone Y Raise", "reps", 3, 8, 15),
                Block("Side Lying External Rotation", "reps", 3, 12, 20),
                Block("Romanian Deadlift", "load", 3, 8, 12),
                Block("Single Leg Glute Bridge", "reps", 3, 10, 15),
                Block("Heel Drops", "reps", 3, 12, 20),
                Block("Bird Dog", "reps", 3, 8, 12),
            ],
            "C": [
                Block("Neck Isometric Holds", "iso", 2, 10, 20),
                Block("Tube Face Pull", "reps", 3, 12, 20),
                Block("Wall Slide", "reps", 3, 10, 15),
                Block("Lateral Step Down", "reps", 3, 8, 12),
                Block("Step Up", "load", 3, 6, 10),
                Block("Side Plank", "iso", 3, 20, 40),
            ],
        },
    },
    3: {
        "label": "Return",
        "aim": "Back towards a full programme. Push ups, the dumbbell row and "
               "the pulldown return, all restarted light, and the neck and "
               "shoulder-blade work stays in as the base.",
        "themes": {"A": "Neck, push, row and squat",
                   "B": "Upper back, row and hinge",
                   "C": "Neck holds, pulldown and step-downs"},
        "days": {
            "A": [
                Block("Chin Tuck Head Lift", "iso", 3, 10, 30),
                Block("Push Up", "reps", 3, 5, 12),
                Block("Tube Seated Row", "reps", 3, 12, 20),
                Block("Goblet Squat", "load", 4, 6, 10),
                Block("Split Squat", "load", 3, 8, 12),
                Block("Dead Bug", "reps", 3, 10, 20),
            ],
            "B": [
                Block("Prone Y Raise", "reps", 3, 10, 15),
                Block("Dumbbell Row", "load", 3, 8, 12),
                Block("Side Lying External Rotation", "reps", 3, 12, 20),
                Block("Romanian Deadlift", "load", 4, 6, 10),
                Block("Single Leg Glute Bridge", "reps", 3, 12, 20),
                Block("Standing Calf Raise", "reps", 3, 12, 20),
                Block("Bird Dog", "reps", 3, 10, 15),
            ],
            "C": [
                Block("Neck Isometric Holds", "iso", 2, 15, 30),
                Block("Tube Lat Pulldown", "reps", 3, 10, 20),
                Block("Tube Face Pull", "reps", 3, 12, 20),
                Block("Lateral Step Down", "reps", 3, 8, 12),
                Block("Anterior Step Down", "reps", 3, 8, 12),
                Block("Side Plank", "iso", 3, 30, 45),
            ],
        },
    },
}

# Practice days get the two things that answer to frequency more than to
# effort: the chin tuck, which is also the one to do at the desk, and the
# wall slide.
NECK_MAINTENANCE = [
    Block("Chin Tuck", "reps", 2, 8, 15),
    Block("Wall Slide", "reps", 2, 8, 15),
]

# Gentle throughout. A max test is exactly the wrong thing for an irritated
# neck, so each one stops at the first sign of the wrong muscles taking over.
NECK_ASSESSMENT = [
    ("Supine Chin Nod", "Hold the nod until the cords at the sides of the "
                        "throat start to stand out. Stop at 30s.",
     "Sets the starting hold for the deep neck muscles."),
    ("Prone T Raise", "Slow reps, stopping as soon as the tops of the "
                      "shoulders tighten. Stop at 15.",
     "Baseline for the middle of the upper back."),
    ("Wall Slide", "Slow reps, stopping when the shoulders start to hike "
                   "towards the ears. Stop at 15.",
     "Baseline for shoulder-blade control overhead."),
    ("Side Lying External Rotation", "No weight, per side. Stop at 20.",
     "Baseline for the rotator cuff."),
]

# Pinned into every routine (see stretches.routine_for). One before, to free
# the upper back; three after, for the muscles that take over.
NECK_STRETCHES = ("Thoracic Extension Over a Chair", "Upper Trapezius Stretch",
                  "Levator Scapulae Stretch", "Doorway Chest Stretch")


# ──────────────────────────────────────────────────────────────────────────

PROGRAMS = {
    "general": {
        "label": "General strength",
        "blurb": "Balanced full-body work for keeping or building overall strength.",
        "phases": GENERAL_PHASES,
        "maintenance": GENERAL_MAINTENANCE,
        "assessment": GENERAL_ASSESSMENT,
    },
    "knee": {
        "label": "Knee stability",
        "blurb": "Knee tolerance and control first, on a full-body base. Includes "
                 "a tai chi and kung fu practice around each session.",
        # Not offered to everyone: it carries someone's personal martial
        # practice, which would be baffling to anyone else. Visible only to
        # accounts it has been unlocked for.
        "private": True,
        "phases": KNEE_PHASES,
        "maintenance": KNEE_MAINTENANCE,
        "assessment": KNEE_ASSESSMENT,
    },
    "neck": {
        "label": "Neck and shoulders",
        "blurb": "Gentle rehab for desk posture: deep neck and shoulder-blade "
                 "work first, upper-body loads restarted light, legs carrying "
                 "on. Phases count from the day you choose it.",
        # Not private, unlike the knee programme: nothing in it is anyone's
        # personal practice, so it is offered in Setup to every account.
        # Choosing it changes no one's training but the chooser's.
        "phases": NECK_PHASES,
        "maintenance": NECK_MAINTENANCE,
        "assessment": NECK_ASSESSMENT,
        "phases_from_start": True,
        "restart_targets": {"upper"},
        "stretch_pins": NECK_STRETCHES,
        "stretch_pin_why": "In every session for the neck and shoulders.",
    },
}

# Aerobic work, which the programme had none of. The guidelines ask for
# 150-300 minutes a week of moderate effort, and strength sets do not count
# towards it however hard they feel.
#
# Keyed by day so it lands where it costs least: nothing on the heaviest knee
# day, the graded walk on the single-leg day, and an easy one on the rest day —
# a walk is not a rest from anything, and it is the day with room for it.
#
# Effort is judged by breath, never by pulse. On a beta-blocker a heart-rate
# target is either unreachable or is reached at a genuinely unsafe effort.
# Keyed by weekday, not by the A/B/C rotation. The rotation counts sessions,
# so it drifts against the calendar — and an aerobic session you cannot plan a
# week ahead is one that does not happen.
#
# Two short walks and one long one rather than a walk most days. The
# guidelines ask for 150-300 minutes a week and say nothing about how many
# days that is spread over, and for someone whose goal is a day on the hill
# the shape matters more than the total: a tramp is hours on your feet, and
# five half-hour walks never get near that. The long one also carries the pack
# progression, which is the honest way to add load for tramping.
#
# Monday, Wednesday, Friday. Monday-is-0, as Python counts weekdays.
CONDITIONING = {
    0: [Block("Brisk Walk", "check", 1, 25, 30)],
    2: [Block("Brisk Walk", "check", 1, 25, 30)],
    4: [Block("Long Walk", "check", 1, 60, 120)],
}

# Done every day, including rest days. Pelvic floor training answers to
# frequency rather than to load — the guidance is daily, and it takes two
# minutes — so it does not belong in the A/B/C rotation where it would come
# round every third day.
DAILY = [Block("Pelvic Floor Training", "iso", 3, 6, 10)]

DEFAULT_FOCUS = "general"

# Exercises where the band holds you up rather than fighting you. In a Spanish
# squat it is anchored behind and pulls the knees back so you can lean into it
# with vertical shins; a band too light will not hold the lean and the position
# collapses. So heavier is easier there, and progressing to a stiffer band —
# which is right for a pull-apart or a hip abduction — would be backwards.
ASSIST_BANDS = {"spanish squat", "single leg squat"}

# What bookends a session when the user has not built their own routine. A
# starting point only: practice is personal — tai chi, yoga, a warm-up walk —
# and lives in the practice_item table, not in a programme. Appending one
# person's martial routine to everybody's session was never right.
PRACTICE = {
    "general": {
        "before": [],
        "after": [Block("Stretches", "check", 1, 0, 0)],
    },
    "knee": {
        "before": [],
        "after": [Block("Stretches", "check", 1, 0, 0)],
    },
    "neck": {
        "before": [Block("Mobility Warm-Up", "check", 1, 0, 0)],
        "after": [Block("Stretches", "check", 1, 0, 0)],
    },
}
