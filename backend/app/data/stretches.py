"""The stretch routine that sits behind the single "Stretches" practice item.

One checkbox called "Stretches" is not a prescription — it is a reminder to do
something unspecified, and what gets done under it drifts to whatever is
comfortable. This turns it into a named list that follows the session that was
actually just done, and that carries the two things a kicker needs.

Three ideas shape what is here.

Static holds go after, dynamic work goes before. A long hold before lifting
measurably drops force output for a while afterwards, so the pre-session slot
gets movement that raises temperature and range without the holds, and the
holds go at the end where they cost nothing.

Passive range is not kick height. Almost everyone can be pushed into more hip
flexion than they can produce on their own, and a kick is unassisted — so
range that has only ever been reached with a strap or a wall does not show up
in a kick. Every ladder here therefore ends with an unassisted hold at the new
end range. That last step is the one that moves a kick, and it is the one
normally left out.

Knee-safe by construction. The classic openers for kicking — hurdler sit,
frog, forced side splits, deep pigeon on a loaded shin — all work by putting
the knee somewhere it does not want to go, and the medial knee takes it. None
of them are in this file. Where a stretch has a knee-loading version and a
knee-quiet one, only the knee-quiet one is here, so nothing needs remembering
mid-routine.

Columns: name, when, targets, seconds, per_side, floor, knee_load, cues, url

`when`     before | after — dynamic prep, or a static hold.
`targets`  the exercise `target` values this follows: knee hip core upper
           posterior calf. Empty means it fits any day.
`floor`    needs lying or kneeling, so it drops out on a no-floor day.
`knee_load`the knee is bent under load or at end range, so it is swapped out
           while a knee is sore.

url is None throughout, deliberately. The exercise library only carries links
that have been opened and confirmed, because a dead link on a form guide is
exactly where someone gets hurt, and a plausible-looking URL is worse than no
URL. These get filled in the same way, once checked.
"""
from collections import namedtuple

Stretch = namedtuple(
    "Stretch", "name when targets seconds per_side floor knee_load cues url")


# ──────────────────────────────────────────────────────────────────────────
# Before: raise temperature and range without the holds
# ──────────────────────────────────────────────────────────────────────────

BEFORE = [
    Stretch("Leg Swings, Front and Back", "before", ("hip", "posterior", "knee"),
            0, True, False, False,
            "Hold a wall. Swing one leg forward and back, small at first and "
            "letting the height come up over 10-15 swings. Do not throw it to "
            "the top — a cold hamstring snapped at the end of a swing is the "
            "single most common way this goes wrong.", None),
    Stretch("Leg Swings, Across and Out", "before", ("hip",),
            0, True, False, False,
            "Face the wall. Swing one leg across the body and back out to the "
            "side, 10-15 each. Keep the hips square and let the leg do the "
            "travelling — this is the side kick's warm-up.", None),
    Stretch("Ankle Rock-Overs", "before", ("knee", "calf"),
            0, True, False, False,
            "Front foot flat, drive that knee forward past the toes and back, "
            "10-15 times. The heel must stay down. A stiff ankle is often what "
            "makes a squat or a step-down feel like a knee problem.", None),
    Stretch("Hip Circles", "before", ("hip", "knee"),
            0, True, False, False,
            "Stand tall, lift one knee to hip height and draw a slow circle "
            "with it, 8 each way. Control the whole circle rather than "
            "swinging through the easy part.", None),
    Stretch("Cossack Shifts", "before", ("hip", "knee"),
            0, False, False, True,
            "Wide stance, shift your weight over one bent leg with the other "
            "straight, then back. Stay high — this is a warm-up, and going "
            "deep here is where the inner knee complains.", None),
    Stretch("Shoulder Pass-Throughs", "before", ("upper",),
            0, False, False, False,
            "A belt or towel held wide, arms straight, up over the head and "
            "behind, 10 slow passes. Widen your grip until it goes without a "
            "shrug.", None),
    Stretch("Cat-Cow", "before", ("core", "upper", "posterior"),
            0, False, True, False,
            "On hands and knees, arch and round the spine slowly, 8-10 times, "
            "breathing with it.", None),
    Stretch("Thoracic Extension Over a Chair", "before", ("upper",),
            0, False, False, False,
            "Sit on a chair whose back reaches your shoulder blades. Hands "
            "behind the head supporting it, elbows forward. Lean back over the "
            "top of the chair, letting the upper back bend rather than the "
            "lower back, then come back up. 8-10 slow reps. A stiff upper back "
            "is what pushes the head forward, and no amount of neck work fixes "
            "that on its own.", None),
]


# ──────────────────────────────────────────────────────────────────────────
# After: the holds
# ──────────────────────────────────────────────────────────────────────────

AFTER = [
    Stretch("Supine Hamstring Stretch", "after", ("posterior", "hip", "knee"),
            40, True, True, False,
            "On your back, a belt round the foot, other leg flat. Raise the "
            "leg to the first real resistance, not to pain, and let it soften. "
            "Keep a slight bend at the knee if the back of the knee is the "
            "part that complains — the belly of the hamstring is the target, "
            "not the tendon.", None),
    Stretch("Standing Hamstring Stretch", "after", ("posterior", "hip", "knee"),
            40, True, False, False,
            "Heel on a low step, leg straight, toes up. Hinge forward from the "
            "hip with a flat back until the hamstring loads — rounding the "
            "back gives the feeling without the length. The floor-free stand-in "
            "for the supine version.", None),
    Stretch("Half-Kneeling Hip Flexor Stretch", "after", ("hip", "knee", "core"),
            40, True, True, True,
            "Something soft under the down knee. Tuck the tailbone under and "
            "squeeze that glute first, then lean forward only until you feel "
            "the front of the hip. The stretch comes from the tuck; leaning "
            "without it just bends the lower back.", None),
    Stretch("Standing Adductor Rock-Back", "after", ("hip",),
            40, True, False, False,
            "One leg out straight to the side, foot flat and toes forward, "
            "sink your weight back over the bent leg. The straight leg's knee "
            "stays locked and unloaded — that is what keeps this off the "
            "inner knee, which the frog and the side split do not.", None),
    Stretch("Supine Figure-4", "after", ("hip", "posterior"),
            40, True, True, False,
            "On your back, ankle across the opposite thigh, pull that thigh in "
            "towards you. This is the glute stretch pigeon gives you, without "
            "asking a bent knee to take your weight.", None),
    Stretch("90/90 Hip Rotation Hold", "after", ("hip",),
            35, True, True, False,
            "Sit with both knees at right angles, one leg in front, one out to "
            "the side. Lean gently over the front shin. Both knees stay at 90 "
            "degrees — never fold the back foot under you.", None),
    Stretch("Side-Lying Quad Stretch", "after", ("knee",),
            35, True, True, True,
            "Lie on your side, heel drawn towards the backside, knee stacked "
            "under the hip. Push the hip forward rather than pulling the heel "
            "harder — pulling is what grinds the kneecap.", None),
    Stretch("Standing Calf Stretch", "after", ("calf", "knee"),
            35, True, False, False,
            "Back leg straight and heel down for 30 seconds, then bend that "
            "knee and hold again. Two muscles, two positions — the bent-knee "
            "one is the one that matters for going downhill.", None),
    Stretch("Doorway Chest Stretch", "after", ("upper",),
            35, True, False, False,
            "Forearm on the frame, elbow at shoulder height, turn away from "
            "the arm. Stand tall rather than leaning through it.", None),
    Stretch("Upper Trapezius Stretch", "after", ("upper",),
            30, True, False, False,
            "Sitting tall, hold the edge of the chair with one hand so that "
            "shoulder stays down. Tip the ear towards the other shoulder until "
            "the side of the neck pulls gently. The other hand may rest on "
            "the head for its weight only. Do not pull. Breathe out and let it "
            "settle. Stop if it sends anything down the arm.", None),
    Stretch("Levator Scapulae Stretch", "after", ("upper",),
            30, True, False, False,
            "Sitting tall, hold the chair with one hand. Turn the head 45 "
            "degrees away from that side and look down towards the opposite "
            "pocket until the back corner of the neck pulls. This is the "
            "muscle that runs from the neck to the top corner of the shoulder "
            "blade, where desk stiffness usually sits. Gentle, and no pulling "
            "with the hand.", None),
    Stretch("Child's Pose with Side Reach", "after", ("upper", "core"),
            35, True, True, False,
            "Sit back onto the heels, arms long, then walk both hands round to "
            "one side to open the ribs. Sit on a cushion if the knees object.",
            None),
    Stretch("Supine Spinal Twist", "after", ("core", "posterior"),
            35, True, True, False,
            "On your back, knees stacked and dropped to one side, opposite "
            "shoulder staying down. Breathe out and let it settle.", None),
]


# ──────────────────────────────────────────────────────────────────────────
# The kick ladders
# ──────────────────────────────────────────────────────────────────────────
#
# Three steps in a fixed order, and the order is the method rather than a
# preference. Hold to find the range, contract-relax to gain a little more,
# then lift into what was gained with nothing helping. Skipping the third step
# is why people stretch for months and kick the same height: the nervous
# system will not let you actively enter a range it has no strength in, so
# passive range that is never loaded is quietly discarded.
#
# Height also does not come only from the kicking leg. The pelvis has to tilt
# and the standing hip has to extend, so a locked-down lower back caps a front
# kick regardless of hamstring length, and a standing foot that will not turn
# out caps a side kick the same way.

AXE_LADDER = [
    Stretch("Hamstring Contract-Relax", "after", (), 6, True, True, False,
            "Belt round the ball of the foot with the ankle relaxed, not "
            "hauled back — a dorsiflexed ankle turns this into a calf stretch "
            "and stops short of the hamstring. Leg up to the first "
            "resistance. Press the leg down into the belt at about a third of "
            "your strength for the six seconds on the clock, breathing out. "
            "Then relax and take up the slack before the next round. Never "
            "press into pain.", None),
    Stretch("Active Straight-Leg Raise Hold", "after", (), 8, True, True, False,
            "Belt off, other leg flat, and let the foot hang relaxed or gently "
            "pointed — do not pull the toes back. With the toes back the calf "
            "runs out of length before the hamstring does and caps the raise, "
            "which is also the wrong ankle for a kick. Lift the leg as high as "
            "it will go on its own and hold for the count. It will be well "
            "below where the belt took you; that gap is the whole problem.",
            None),
    Stretch("Straight-Knee Calf Stretch", "after", (), 40, True, False, False,
            "Hands on a wall, back leg straight, heel driven down. The knee "
            "must stay locked — bending it slackens the gastrocnemius and the "
            "stretch moves to the soleus underneath, which is not the one "
            "limiting you. Because gastrocnemius crosses the knee it is "
            "already long in any straight-leg raise, so its length is part of "
            "your kick height whether or not it feels like a leg stretch.",
            None),
    Stretch("Standing Front Kick Hold", "after", (), 6, True, False, False,
            "Hold a wall. Lift the straight leg in front as high as you can "
            "control and hold it there for the count. Chest tall. "
            "This is an axe kick with the speed taken out.", None),
]

SIDE_LADDER = [
    Stretch("Adductor Contract-Relax", "after", (), 6, True, False, False,
            "In the standing adductor rock-back, press the straight leg's foot "
            "down into the floor at about a third of your strength for the six "
            "seconds on the clock. Then relax and rock back a little further "
            "before the next round.", None),
    Stretch("Standing Abduction Hold", "after", (), 8, True, False, False,
            "Hold a wall, turn the standing foot out, lift the other leg "
            "directly out to the side as high as it will go unassisted and "
            "hold for the count. Hips stay stacked — letting them roll "
            "back turns it into a front kick and flatters the height.", None),
    Stretch("Chambered Side Kick Hold", "after", (), 6, True, False, False,
            "Chamber the knee high across the body, extend the leg out to the "
            "side and hold it for the count. Whatever height you can "
            "hold here is the height you have.", None),
]

LADDER_NOTE = ("Range you cannot hold on your own is range you cannot kick to, "
               "so each of these ends unassisted. Little and often beats one "
               "long session — this is worth doing on the days you are not "
               "training too.")


# ──────────────────────────────────────────────────────────────────────────
# Choosing the routine
# ──────────────────────────────────────────────────────────────────────────

BEFORE_LIMIT = 4
AFTER_LIMIT = 5

# What a kicker needs swung before kicking, whatever else the day trained.
# Ranked on how many of the day's targets they match, the sideways swing loses
# to drills that touch two — which puts the one piece of preparation specific
# to a side kick behind general leg work, on the session where the kicking
# comes next.
KICK_PREP = ("Leg Swings, Front and Back", "Leg Swings, Across and Out")

# Two ways into the same tissue, where the second exists only so the first has
# a stand-in on a day it is ruled out. Prescribing both is asking for the same
# stretch twice from two directions, which reads as padding and is what makes
# a routine feel long enough to skip.
EQUIVALENT = {
    "Supine Hamstring Stretch": "hamstring",
    "Standing Hamstring Stretch": "hamstring",
    "Supine Figure-4": "glute",
    "90/90 Hip Rotation Hold": "glute",
    "Standing Calf Stretch": "calf",
    "Straight-Knee Calf Stretch": "calf",
}


def _eligible(pool, day_targets, allow_floor, sore_knee, pin=()):
    """Everything in the pool that suits today, best match first.

    `pin` names stretches that earn their place from something other than
    today's targets and so skip the target filter. The safety gates above it
    still apply — a pinned stretch is not worth a sore knee.
    """
    out = []
    for s in pool:
        if s.floor and not allow_floor:
            continue
        # A stretch that puts the knee at end range under load is the wrong
        # thing to hand someone whose knee is already sore, however good it is
        # on a quiet day.
        if s.knee_load and sore_knee:
            continue
        hit = [t for t in s.targets if t in day_targets]
        # Only filter on targets when there are some. A rest day trains
        # nothing, so nothing matches, and matching nothing must not mean
        # prescribing nothing — the stretching is most of the point of the
        # day. With no session to follow, the routine is simply a general one.
        if s.targets and not hit and day_targets and s.name not in pin:
            continue
        out.append((s, hit))
    # Stable, so the catalogue order breaks ties and the routine does not
    # reshuffle itself between two sessions that trained the same thing.
    out.sort(key=lambda pair: -len(pair[1]))
    seen, kept = set(), []
    for s, hit in out:
        group = EQUIVALENT.get(s.name)
        if group is not None:
            if group in seen:
                continue
            seen.add(group)
        kept.append((s, hit))
    return kept


def _why(hit, by_target, slot):
    """Name the exercises this pairs with, which is the point of matching."""
    names = []
    for t in hit:
        for name in by_target.get(t, []):
            if name not in names:
                names.append(name)
    if not names:
        return None
    lead = "Prepares for" if slot == "before" else "Follows"
    if len(names) > 2:
        rest = len(names) - 2
        names = names[:2] + [f"{rest} other{'s' if rest > 1 else ''}"]
    listed = (" and ".join(names) if len(names) < 3
              else ", ".join(names[:-1]) + " and " + names[-1])
    return f"{lead} {listed}."


def _step(s, why=None):
    return {"name": s.name, "seconds": s.seconds, "per_side": s.per_side,
            "sets": ROUNDS.get(s.name, 1),
            "cues": s.cues, "video_url": s.url, "why": why}


def routine_for(slot, by_target, *, kicks=False, allow_floor=True,
                sore_knee=False, rotation=0, pin=(), pin_why=None):
    """The named stretches for one practice slot on one day.

    `by_target` maps an exercise target to the exercises prescribed today that
    train it, so each stretch can say what it follows rather than appearing
    for no visible reason.

    `kicks` pins the flexibility ladder to every session instead of letting it
    come and go with the day's targets. Flexibility answers to frequency more
    than to session length, so for someone chasing kick height a little every
    day beats a long session twice a week — and for someone who is not, the
    ladder is a distraction that lengthens every session.

    `pin` does the same for stretches a programme wants every time, such as
    the neck stretches in a neck and shoulder programme. Ranked on target
    matches alone they lose to the hip stretches, which match two or three of
    a mixed day's targets where a neck stretch matches one. They sort in
    straight after any kick prep and take ordinary slots, so the routine does
    not grow.
    """
    day_targets = set(by_target)
    if slot == "before":
        # Pinned, not merely sorted to the front. Sorting can only reorder
        # what the target filter already kept, and the kick prep is aimed at
        # the kicking rather than at the day's strength work — so on a practice
        # day, where the only non-practice block was the pelvic floor work, its
        # lone "core" target was enough to switch the filter on and drop the
        # leg swings. The warm-up for the kicks went missing on the day that
        # was almost entirely kicks.
        kick_prep = KICK_PREP if kicks else ()
        chosen = _eligible(BEFORE, day_targets, allow_floor, sore_knee,
                           pin=kick_prep + tuple(pin))
        chosen.sort(key=lambda pair: (pair[0].name not in kick_prep,
                                      pair[0].name not in pin))
        # One extra slot, not one per pinned stretch. The prep sorts to the
        # front and so already fits; widening this only adds a stretch to every
        # kicking day, and the volume is not free.
        limit = BEFORE_LIMIT + (1 if kicks else 0)
        return [_step(s, ("Loosens the hips for the kicking that follows."
                          if kicks and s.name in KICK_PREP
                          else pin_why if s.name in pin and pin_why
                          else _why(hit, by_target, slot)))
                for s, hit in chosen[:limit]]

    chosen = _eligible(AFTER, day_targets, allow_floor, sore_knee, pin=tuple(pin))
    chosen.sort(key=lambda pair: pair[0].name not in pin)
    steps = [_step(s, (pin_why if s.name in pin and pin_why
                       else _why(hit, by_target, slot)))
             for s, hit in chosen[:AFTER_LIMIT]]
    if not kicks:
        return steps

    # One ladder a session, alternating. Both every time is a quarter of an
    # hour on the end of a session that is already done, and the thing that
    # actually stops people doing their mobility work is length.
    ladder = AXE_LADDER if rotation % 2 == 0 else SIDE_LADDER
    goal = ("the axe kick — hamstring length and the strength to use it"
            if rotation % 2 == 0 else
            "the side kick — hip opening and the strength to hold it there")
    keep = [s for s, _ in _eligible(ladder, day_targets, allow_floor, sore_knee)]
    already = {EQUIVALENT.get(s["name"]) for s in steps} - {None}
    keep = [s for s in keep if EQUIVALENT.get(s.name) not in already]
    for i, s in enumerate(keep):
        steps.append(_step(s, f"Working towards {goal}." if i == 0 else None))
    return steps


# ──────────────────────────────────────────────────────────────────────────
# The same stretches as library rows
# ──────────────────────────────────────────────────────────────────────────
#
# A stretch has to be an exercise row before it can be logged, timed or shown
# by the session runner, because everything the runner does hangs off an
# exercise_id. Generated from the lists above rather than written out again,
# so a stretch cannot end up in the catalogue with one set of cues and in the
# library with another.

# Drills that are repeated rather than held once. Everything else is a single
# hold per side, which is what a static stretch is; these are working sets and
# were being asked for as though they were one tick.
ROUNDS = {
    "Hamstring Contract-Relax": 3,
    "Adductor Contract-Relax": 3,
    "Active Straight-Leg Raise Hold": 3,
    "Standing Front Kick Hold": 3,
    "Standing Abduction Hold": 3,
    "Chambered Side Kick Hold": 3,
}

ALL = BEFORE + AFTER + AXE_LADDER + SIDE_LADDER
LADDER_NAMES = {s.name for s in AXE_LADDER + SIDE_LADDER}


def scheme_for(s):
    """A hold gets the countdown, a drill gets a tick.

    Nothing here is prescribed in reps: the counts that matter — three
    contract-relax rounds, ten swings — are part of the drill and live in the
    cues, and pulling them out into a rep target would have the runner ask for
    each swing to be logged.
    """
    return "iso" if s.seconds else "check"


def library_rows():
    """Catalogue rows in exercise-library format, deduplicated by name."""
    rows, seen = [], set()
    for s in ALL:
        if s.name in seen:
            continue
        seen.add(s.name)
        rows.append((
            s.name, "mobility", (s.targets[0] if s.targets else "hip"),
            "bodyweight", s.per_side, bool(s.seconds), s.cues, s.url,
        ))
    return rows


def effort_rows():
    """(exertion, floor_based) per stretch, for the columns the seed defaults.

    The ladder sits a notch above the rest: an unassisted hold at end range is
    real work however calm it looks from outside, and on a day that has ruled
    out effort it should go the same way the strength work did.
    """
    return {s.name: (2 if s.name in LADDER_NAMES else 1, s.floor)
            for s in ALL}


def scheme_for_seconds(seconds):
    """The scheme a step runs under, from its hold length alone."""
    return "iso" if seconds else "check"
