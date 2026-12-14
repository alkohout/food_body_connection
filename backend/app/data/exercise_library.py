"""The starting exercise catalogue.

needs_balance is not in these rows; scripts/add_needs_balance.py sets it
from a single list, so the standing single-leg movements are named in one
place rather than repeated down a column of booleans.

Covers the user's existing routine as well as the new knee work: tai chi, the
kung fu pattern and side kicks load the knees too, so leaving them out would
make any load-management rule meaningless.

video_url is None where no link has been verified to resolve. An unchecked URL
is worse than none — a dead link on a form guide is exactly where a novice
lifter gets hurt — so links are added only once confirmed.

Columns: name, category, target, equipment, unilateral, isometric, cues, url
"""

from app.data.stretches import effort_rows, library_rows

# category:  strength | mobility | martial | conditioning
# target:    knee | hip | core | upper | posterior | calf | whole
# equipment: bodyweight | dumbbell | barbell | band | tube | none

_P = "https://library.theprehabguys.com/vimeo-video"

LIBRARY = [
    # ── Knee: isometric first. Best tolerated when squatting hurts, and often
    # eases pain within the set, so these are the entry point. ──────────────
    ("Spanish Squat", "strength", "knee", "band", False, True,
     "Band behind the knees, anchored low, and use a stiff one — it holds your "
     "lean, so too light and the position collapses. Shins and torso stay "
     "vertical, sit back against the band. Hold 20-45s. A working ache is "
     "fine, sharp is not.",
     f"{_P}/spanish-squat-isometrics/"),
    ("Wall Sit", "strength", "knee", "bodyweight", False, True,
     "Back flat to the wall, knees no deeper than 90 degrees. Start shallower "
     "if the knees complain. Hold for time.", None),
    ("Terminal Knee Extension", "strength", "knee", "band", True, False,
     "Band above the knee, not on the calf. Straighten the last 20-30 degrees "
     "only. Very light band — form and a slow return beat resistance.",
     f"{_P}/standing-terminal-knee-extension-tkes/"),

    # ── Knee: eccentric control. This is the quality downhill tramping and
    # telemark actually demand, so it is trained deliberately. ──────────────
    ("Lateral Step Down", "strength", "knee", "bodyweight", True, False,
     "Stand on the edge of a step, lower slowly under control and tap the "
     "floor. Knee tracks over the middle toes, no inward collapse. Lower the "
     "step if the knee dives in.", f"{_P}/lateral-step-down/"),
    ("Anterior Step Down", "strength", "knee", "bodyweight", True, False,
     "Facing forwards off a step, lower under control. A band pulling the knee "
     "inwards that you resist teaches the tracking.",
     f"{_P}/anterior-step-down-rnt-2/"),

    # ── Knee: loaded. Added only once the above are comfortable. ────────────
    ("Goblet Squat", "strength", "knee", "dumbbell", False, False,
     "One dumbbell held at the chest. Squat only as deep as stays pain-free "
     "and build depth over weeks rather than in one session.", None),
    ("Box Squat", "strength", "knee", "dumbbell", False, False,
     "Squat to a set surface, pause, stand. The box fixes the depth so range "
     "can be increased deliberately.", None),
    ("Split Squat", "strength", "knee", "dumbbell", True, False,
     "Long stance, back knee drops towards the floor, front shin near "
     "vertical. Bodyweight before any dumbbell.", None),
    ("Single Leg Squat", "strength", "knee", "band", True, False,
     "Band around the knees for feedback. Depth only as far as control holds.",
     f"{_P}/single-leg-squat-band-around-knees/"),
    ("Wide Leg Squat", "strength", "knee", "bodyweight", False, False,
     "Feet wide, toes slightly out, knees track over the toes.", None),
    ("Lunge", "strength", "knee", "bodyweight", True, False,
     "Step out, lower straight down rather than forwards. Front shin near "
     "vertical to keep the load off the kneecap.", None),

    # ── The rungs below a step down. Someone who cannot do the step-down
    # motion at all has nowhere to start otherwise: the ladder went straight
    # from it to a two-legged isometric. Both of these are done with a hand on
    # a wall or chair, which takes out the balance and some of the load. ─────
    ("Single Leg Balance", "strength", "knee", "bodyweight", True, True,
     "Hand on a wall or chair. Stand on one leg with the knee softly bent — a "
     "few degrees, not a squat — and hold. Knee stays over the middle toes. "
     "Reduce the bend until it is pain-free; that angle is your starting "
     "point.", None),
    ("Supported Single Leg Squat", "strength", "knee", "bodyweight", True, False,
     "Same hand on the support, now bending and straightening through the "
     "range that stays pain-free. Take as much weight through the hand as you "
     "need. Depth comes later; control comes first.", None),
    ("Clamshell", "strength", "hip", "bodyweight", True, False,
     "On your side, knees bent, heels together. Lift the top knee without "
     "rolling the hips back. Trains the rotation that stops the knee drifting "
     "inward.", None),

    # ── Hip: knee tracking is controlled at the hip, so this is knee work. ──
    ("Standing Hip Abduction", "strength", "hip", "band", True, False,
     "Band at the knees, support against a wall. Lift to the side without the "
     "torso leaning away.",
     f"{_P}/standing-hip-abduction-band-at-knees-wall-supported/"),
    ("Lateral Band Walk", "strength", "hip", "band", False, False,
     "Band above the knees, small athletic stance. Keep tension the whole time "
     "— letting it go loses the point of the exercise.",
     f"{_P}/band-placement-for-sidesteps/"),
    ("Single Leg Glute Bridge", "strength", "hip", "bodyweight", True, False,
     "Drive through the heel, hips level throughout. Ribs down, no arching.",
     None),
    ("Romanian Deadlift", "strength", "posterior", "dumbbell", False, False,
     "Hinge at the hips with a soft knee, dumbbells close to the legs. Stop "
     "where the hamstrings run out, not where the back rounds.", None),

    # ── Calf and shin: the brakes on a descent. ─────────────────────────────
    ("Standing Calf Raise", "strength", "calf", "bodyweight", False, False,
     "Full range, slow lower. Add a dumbbell once 20 reps are easy.", None),
    ("Tibialis Raise", "strength", "calf", "bodyweight", False, False,
     "Heels down, lift the toes. Trains the muscle that controls the foot on "
     "downhills and is almost always the weak link.", None),

    # ── Core ───────────────────────────────────────────────────────────────
    ("Plank", "strength", "core", "bodyweight", False, True,
     "Straight line from head to heels, ribs down, glutes on.", None),
    ("Side Plank", "strength", "core", "bodyweight", True, True,
     "Hips stacked and lifted. Works the lateral chain that keeps the pelvis "
     "level on one leg.", None),
    ("Sit Up", "strength", "core", "bodyweight", False, False,
     "Controlled up and down, no yanking on the neck.", None),

    # ── Upper ──────────────────────────────────────────────────────────────
    ("Push Up", "strength", "upper", "bodyweight", False, False,
     "Body in one line, elbows about 45 degrees from the ribs.", None),
    ("Incline Push Up", "strength", "upper", "bodyweight", False, False,
     "Hands on a bench, step or worktop. The higher the hands, the easier it "
     "is — the regression for a push up that will not move.", None),
    ("Tricep Dip", "strength", "upper", "bodyweight", False, False,
     "Off a chair, shoulders down away from the ears. Stop if the shoulder "
     "front pinches.", None),
    ("Dumbbell Row", "strength", "upper", "dumbbell", True, False,
     "Hinged, flat back, pull to the hip rather than the chest.", None),
    ("Dumbbell Shoulder Press", "strength", "upper", "dumbbell", False, False,
     "Press overhead without flaring the ribs.", None),
    ("Dumbbell Floor Press", "strength", "upper", "dumbbell", False, False,
     "Lying on the floor, upper arms stop at the ground. Shoulder-friendly "
     "with no bench.", None),
    ("Bicep Curl", "strength", "upper", "dumbbell", False, False,
     "Elbows still, no swinging.", None),

    # ── Pulling and posterior work. A knee programme can do without these;
    # a general one cannot, and the catalogue had nothing but the dumbbell row.
    ("Prone Y Raise", "strength", "upper", "bodyweight", False, False,
     "Face down, arms out in a Y, thumbs up. Lift the arms a few inches and "
     "hold briefly. Upper back work needing nothing at all.", None),
    ("Band Pull Apart", "strength", "upper", "band", False, False,
     "Band at chest height, arms straight, pull it apart until it touches the "
     "chest. Shoulder blades do the work, not the hands.", None),
    ("Glute Bridge", "strength", "hip", "bodyweight", False, False,
     "Both feet down, drive through the heels, ribs down at the top. The "
     "two-legged version, before the single-leg one.", None),
    ("Bird Dog", "strength", "core", "bodyweight", True, False,
     "Opposite arm and leg out, hips level, no rotation. Slow is the point.",
     None),
    ("Dead Bug", "strength", "core", "bodyweight", False, False,
     "On your back, lower back pressed down, opposite arm and leg lower "
     "together. Stop where the back starts to arch.", None),

    # ── Bodyweight stand-ins, for training away from the kit. ──────────────
    ("Quad Set", "strength", "knee", "bodyweight", True, True,
     "Leg straight, press the back of the knee down and tighten the thigh. "
     "Hold. The band-free version of a terminal knee extension.", None),
    ("Side Lying Hip Abduction", "strength", "hip", "bodyweight", True, False,
     "On your side, top leg straight and slightly behind the line of the body. "
     "Lift without rolling back — the same glute work as the banded version.",
     None),
    ("Pike Push Up", "strength", "upper", "bodyweight", False, False,
     "Hips high, head travels towards the floor between the hands. Shoulder "
     "work when there is no dumbbell to press.", None),

    # ── The existing practice. Logged because it loads the knees. ───────────
    ("Tai Chi Exercises", "martial", "whole", "none", False, False, None, None),
    ("Tai Chi Form 42", "martial", "whole", "none", False, False, None, None),
    ("Tai Chi Form 37", "martial", "whole", "none", False, False, None, None),
    ("Tai Chi Sword", "martial", "whole", "none", False, False, None, None),
    ("Kung Fu Pattern", "martial", "whole", "none", False, False, None, None),
    ("Side Kick", "martial", "hip", "none", True, False, None, None),
    # ── Tube puller: six fixed tubes, a foot pedal and a door anchor. ──────
    # Resistance does not adjust, so these progress on reps and range rather
    # than load, and the rep ceilings are set high enough that they do not run
    # out of room in a fortnight. Chosen for what the dumbbells cannot do: a
    # vertical pull was missing from every phase, and nothing loaded the lift
    # of a kick at all.
    ("Tube Seated Row", "strength", "upper", "tube", False, False,
     "Sit with the pedal bar under your feet, knees softly bent, sitting tall. "
     "Pull the handles to the lower ribs with the elbows close, and finish by "
     "drawing the shoulder blades together. Do not lean back to complete the "
     "pull — that is the back taking over from the arms.", None),
    ("Tube Lat Pulldown", "strength", "upper", "tube", False, False,
     "Anchor at the top of a door. Stand or half-kneel facing it with the arms "
     "overhead, and pull the handles down and slightly out to shoulder height, "
     "leading with the elbows. Keep the ribs down — leaning back turns it into "
     "a row and takes the lats out of it.", None),
    ("Tube Face Pull", "strength", "upper", "tube", False, False,
     "Anchor at head height. Pull the handles towards your forehead with the "
     "elbows high and wide, finishing with the knuckles level with your ears. "
     "Light and slow: this is shoulder maintenance, not a strength lift.", None),

    # A band rather than the puller. The movement wants its anchor on the
    # floor behind you, and the puller's tubes are too short to reach one —
    # the pedal is its anchor, which is no use when the working limb is a leg.
    # A loop band ties to a table leg at any height.
    ("Band Hip Flexion", "strength", "hip", "band", True, False,
     "Loop the band around something solid at floor level behind you — a table "
     "leg does — and around the middle of your foot, then hold a wall. Raise "
     "the straight leg forward and up as far as it will go against the band, "
     "and lower it slowly. This is the axe kick's lift with resistance on it: "
     "the height you can raise under tension is the height you can kick to.",
     None),

    # One arm at a time is the only way up when the resistance will not
    # change: the same six tubes through one limb is roughly twice the load,
    # which is why the rep ranges start lower rather than carrying over.
    ("Tube Single Arm Row", "strength", "upper", "tube", True, False,
     "The same seated position, one handle. Pull to the hip with the elbow "
     "close, and keep the free shoulder square — letting the torso rotate to "
     "finish the pull is the body borrowing range it has not earned. Reps "
     "start lower because one arm now takes what two were sharing.", None),
    ("Tube Single Arm Lat Pulldown", "strength", "upper", "tube", True, False,
     "Anchored high, one handle, standing or half-kneeling. Pull down and "
     "slightly back towards the shoulder, leading with the elbow, ribs down. "
     "Let the arm travel right overhead at the top — the extra range is half "
     "the reason for going one at a time.", None),

    # ── Aerobic. Effort is judged by breath, never by heart rate: a
    # beta-blocker holds the pulse down, so a heart-rate target either cannot
    # be reached or is reached at a genuinely unsafe effort. The talk test
    # measures the same thing and is unaffected by the drug.
    ("Brisk Walk", "conditioning", "whole", "none", False, False,
     "Twenty to forty minutes at a pace where you could talk in sentences but "
     "not sing. Do not chase a heart rate — on a beta-blocker the number stays "
     "low however hard you work, and the breath is the honest gauge.", None),
    ("Long Walk", "conditioning", "whole", "none", False, False,
     "An hour to two hours, with gradient in it if you can find some. This is "
     "the one that reads across to a day on the hill: what a tramp asks for is "
     "time on your feet, and no number of half-hour walks adds up to it. Once "
     "the knee is settled, wear the pack you actually tramp with and let its "
     "weight be the thing that goes up over the months.", None),
    ("Uphill Walk or Stairs", "conditioning", "whole", "none", False, False,
     "Twenty to thirty minutes with real gradient in it — a hill, a set of "
     "stairs, a treadmill incline. Breathing hard enough that a sentence comes "
     "in pieces. This is the one that reads across to a day on the hill.", None),

    # ── Bone. Density answers to how hard the skeleton is loaded, not how
    # often, and none of this needs a deep knee bend.
    ("Heel Drops", "strength", "calf", "bodyweight", False, False,
     "Rise onto the toes, then drop onto the heels so the landing jars "
     "slightly. Ten to twenty, holding a bench. The jolt is the point — it is "
     "what loads the hip and spine — but it travels through a straight leg, "
     "which is what keeps it off the knee. Stop if it is sharp anywhere.", None),
    ("Step Up", "strength", "knee", "dumbbell", True, False,
     "A step at about knee height, a dumbbell in each hand. Drive through the "
     "whole front foot and step down under control rather than dropping. "
     "Shallower step if the knee objects — height is the dial, not the load.",
     None),
    ("Farmer's Carry", "strength", "whole", "dumbbell", False, False,
     "A dumbbell in each hand, walk twenty steps, turn, walk back. That is one "
     "rep. Stand tall, shoulders down, do not lean. Loads the spine and hips "
     "hard with no knee bend at all, which is why it is here.", None),

    # Early loading for an irritated hamstring tendon. An isometric hold is
    # what a cranky tendon tolerates when lengthening and shortening it under
    # load still hurts — and it often eases the pain within the hold itself,
    # which is why it comes first rather than rest.
    ("Hamstring Isometric", "strength", "posterior", "bodyweight", True, True,
     "Sit on a chair, knee bent about 90 degrees, heel on the floor. Press the "
     "heel down and back into the floor at roughly half effort and hold. It "
     "must be pain-free or close to it — this is not the painful bend being "
     "tested again, it is the opposite. Ease off if the outer-back corner "
     "complains at all.", None),

    # Pelvic floor. Nothing in here addressed it, and the programme has just
    # been given impact work and loaded carries — both of which raise
    # intra-abdominal pressure and push down on exactly this structure. Adding
    # the demand without the capacity is the wrong order.
    ("Pelvic Floor Training", "strength", "core", "none", False, True,
     "Sitting or standing. Draw up and in, as if stopping wind and then "
     "stopping the flow of urine — a lift, not a clench. The buttocks, thighs "
     "and stomach should stay relaxed, and if your shoulders rise or you hold "
     "your breath you are bracing rather than lifting. Hold for the count "
     "breathing normally, then let go completely: the release matters as much "
     "as the lift. Finish with eight to ten quick one-second lifts, which is a "
     "different fibre type and what actually catches a cough or a sneeze. If "
     "it is uncomfortable, or things are no better after a couple of months, "
     "see a pelvic health physiotherapist rather than simply doing more.",
     None),

    # ── Neck and shoulder blades. For the desk posture — head forward,
    # shoulders rounded — where the deep muscles at the front of the neck and
    # the ones between and below the shoulder blades have gone quiet, and the
    # upper traps and the chest have taken over. This work is about endurance
    # and control, not strength: light, slow and precise. Every one of them
    # should feel like nearly nothing is happening. If the neck or the tops of
    # the shoulders are doing the work, it is too hard — make it smaller.
    ("Supine Chin Nod", "strength", "upper", "bodyweight", False, True,
     "On your back, knees bent, head resting on a thin folded towel. Make a "
     "small slow nod, as if saying yes, so the back of the neck lengthens "
     "along the towel. The head stays down and does not lift. Hold the nod "
     "breathing normally. The front of the neck should feel faintly busy, "
     "not tight; if the big cords at the sides of the throat stand out, nod "
     "less. A working ache is fine. Stop if anything is sharp, or if you feel "
     "tingling, numbness or pain down an arm.", None),
    ("Chin Tuck Head Lift", "strength", "upper", "bodyweight", False, True,
     "The same nod, then lift the head about a centimetre off the towel and "
     "hold, keeping the nod. The chin must not poke up towards the ceiling. "
     "The moment it does, the set is over. This is the endurance test for "
     "the deep neck flexors, and the seconds come slowly.", None),
    ("Chin Tuck", "strength", "upper", "bodyweight", False, False,
     "Sitting or standing tall. Glide the head straight back, keeping the "
     "eyes level. Do not tip the chin down. Hold for five seconds, then let "
     "it come forward again. That is one rep. Small is right: it is a "
     "centimetre or two, not a double chin forced as far as it goes. Worth "
     "doing at the desk too, any time you notice your head has drifted.",
     None),
    ("Neck Isometric Holds", "strength", "upper", "bodyweight", False, True,
     "Sitting tall, chin gently tucked. Put a hand on your forehead and push "
     "into it at about a fifth of your strength, letting nothing move. Hold "
     "for the count. Then the back of the head, then each side. One set is "
     "one hold in each of the four directions. Gentle is the point: this "
     "teaches the neck to hold still under a load. Breathe throughout.", None),
    ("Wall Push Up Plus", "strength", "upper", "bodyweight", False, False,
     "Hands on a wall at shoulder height, body in a line. Do a push up, and "
     "at the top keep the arms straight and push the wall a little further "
     "away, so the shoulder blades slide round the ribs. That extra push is "
     "the exercise. It works the serratus, which holds the shoulder blades "
     "flat and is usually weak in rounded shoulders. Shoulders stay down away "
     "from the ears.", None),
    ("Prone T Raise", "strength", "upper", "bodyweight", False, False,
     "Face down, forehead on a folded towel so the neck stays long. Arms out "
     "to the sides, thumbs up. Draw the shoulder blades back and down, then "
     "lift the arms a few centimetres and lower slowly. The head stays on "
     "the towel. If the tops of the shoulders tighten, lift lower. Easier "
     "than the Y raise, which comes later.", None),
    ("Wall Slide", "strength", "upper", "bodyweight", False, False,
     "Face the wall, forearms on it, little fingers towards the wall and "
     "elbows at shoulder height. Slide the forearms up the wall as far as "
     "they go without the shoulders hiking towards your ears, then slowly "
     "back down. Keep a gentle forward lean into the wall. The slide is only "
     "as long as you can keep the shoulders down.", None),
    ("Side Lying External Rotation", "strength", "upper", "bodyweight", True, False,
     "Lie on your side with a small rolled towel between the top elbow and "
     "your ribs, elbow bent to 90 degrees and forearm across the stomach. "
     "Rotate the forearm up towards the ceiling, keeping the elbow on the "
     "towel, then lower slowly. No weight to begin with. Later a very light "
     "one, never more than about a kilogram or two. The rotator cuff is small "
     "and tires quickly, and heavier just recruits the wrong muscles.", None),

    ("Stretches", "mobility", "whole", "none", False, False, None, None),
    # A second mobility slot so a warm-up and a wind-down can both exist. One
    # exercise cannot fill both: a practice item is matched by exercise, and
    # the same one appearing twice in a session is dropped as a duplicate.
    ("Mobility Warm-Up", "mobility", "whole", "none", False, False, None, None),
]

# The stretch catalogue joins the library rather than sitting beside it: a
# stretch has to be an exercise row before the runner can time it or log it,
# and generating the rows keeps one set of cues rather than two that drift.
LIBRARY += library_rows()

# exertion and floor_based for anything the column defaults get wrong. The
# defaults — moderate effort, not floor-based — are right for most of the
# catalogue and wrong for a stretch done lying down or a row done sitting on
# the floor, and both of those decide whether it survives a headache day.
EFFORT = dict(effort_rows())

# The original catalogue's values, moved here from the one-off script that set
# them. They were only ever applied by that migration, so every account seeded
# afterwards fell back to the column defaults and lost them — which is not a
# cosmetic loss. Fifteen exercises lost floor_based, so a headache day that is
# supposed to rule out anything done lying down prescribed the plank, the
# push-up and the dead bug anyway. Eleven lost their exertion-3 rating, so a
# reduced day kept the goblet squat and the step-downs. Thirteen lost
# exertion 1, so a gentle day dropped the tai chi it was meant to leave in.
#
# One table now, and the migration reads it from here.
EFFORT.update({
    # Gentle and upright: what is left on a bad day.
    "tai chi exercises": (1, False),
    "tai chi form 42": (1, False),
    "tai chi form 37": (1, False),
    "stretches": (1, False),
    "single leg balance": (1, False),
    "quad set": (1, True),
    "terminal knee extension": (1, False),
    "tibialis raise": (1, False),
    "standing calf raise": (1, False),
    "band pull apart": (1, False),
    "prone y raise": (1, True),
    "clamshell": (1, True),
    "side lying hip abduction": (1, True),
    "standing hip abduction": (1, False),
    "lateral band walk": (2, False),

    # Moderate.
    "tai chi sword": (2, False),
    "wall sit": (2, False),
    "spanish squat": (2, False),
    "supported single leg squat": (2, False),
    "wide leg squat": (2, False),
    "glute bridge": (2, True),
    "single leg glute bridge": (2, True),
    "bird dog": (2, True),
    "dead bug": (2, True),
    "sit up": (2, True),
    "plank": (2, True),
    "side plank": (2, True),
    "incline push up": (2, False),
    "push up": (2, True),
    "tricep dip": (2, False),
    "bicep curl": (2, False),
    "dumbbell row": (2, True),
    "dumbbell shoulder press": (2, False),
    "dumbbell floor press": (2, True),

    # Demanding.
    "kung fu pattern": (3, False),
    "side kick": (3, False),
    "goblet squat": (3, False),
    "box squat": (3, False),
    "split squat": (3, False),
    "lunge": (3, False),
    "single leg squat": (3, False),
    "lateral step down": (3, False),
    "anterior step down": (3, False),
    "romanian deadlift": (3, False),
    "pike push up": (3, True),
})

EFFORT.update({
    # The two placeholders that stand for a routine. Left to the default they
    # come out at moderate effort, which rules the whole stretch routine out on
    # a gentle day — and for the general programme, whose exercises are all
    # moderate, that leaves a session with nothing in it at all.
    "Stretches": (1, False),
    "Mobility Warm-Up": (1, False),
    "Tube Seated Row": (2, True),
    "Tube Lat Pulldown": (2, False),
    "Tube Face Pull": (1, False),
    "Band Hip Flexion": (2, False),
    "Tube Single Arm Row": (2, True),
    "Tube Single Arm Lat Pulldown": (2, False),
    # Aerobic work is out on a reduced day and obviously out on a gentle one.
    "Brisk Walk": (2, False),
    "Uphill Walk or Stairs": (3, False),
    "Long Walk": (3, False),
    "Heel Drops": (2, False),
    "Step Up": (3, False),
    "Farmer's Carry": (3, False),
    "Hamstring Isometric": (1, False),
    "Pelvic Floor Training": (1, False),
    "Supine Chin Nod": (1, True),
    "Chin Tuck Head Lift": (1, True),
    "Chin Tuck": (1, False),
    "Neck Isometric Holds": (1, False),
    "Wall Push Up Plus": (1, False),
    "Prone T Raise": (1, True),
    "Wall Slide": (1, False),
    "Side Lying External Rotation": (1, True),
})

# The migration's keys were lowercase and the library's names are not, so the
# seed — which looks up by the library name — would have matched none of them
# and quietly gone on using the defaults. Normalised to the catalogue's own
# spelling, and anything left unmatched is a typo worth failing on rather than
# silently ignoring.
_canonical = {r[0].strip().lower(): r[0] for r in LIBRARY}
_unknown = sorted(k for k in EFFORT if k.strip().lower() not in _canonical)
if _unknown:                                    # pragma: no cover - a data typo
    raise ValueError(f"EFFORT names not in the library: {_unknown}")
EFFORT = {_canonical[k.strip().lower()]: v for k, v in EFFORT.items()}

