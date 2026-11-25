"""Which part of a drawn body stands for which logged symptom.

The pre-session declaration used to be a list of named symptoms with a
Mild/Moderate/Severe dropdown beside each. Everything it could express was
reachable — "Neck pain" among them — and it still failed on 2026-11-25: a stiff
neck went unlogged and the only control the person reached for was the 0-10
soreness score, which is wired to the programme's back-off and sent them to an
eased session for a knee that was fine. The list was not missing an option. It
was a list of words in a card, and a body is not a list of words.

So: tap the place that hurts. Front and back, three strengths by colour, a
fourth tap to clear it.

Scope is deliberately the same as the card it replaces — the symptoms that
change what a session contains, plus the ones the chosen programme backs off
for. A map of every symptom would bury the four that reshape the day, which is
the mistake the card already made once.

Region keys here are matched against the frontend's `data-region` attributes.
Symptom names are encrypted at rest, so the matching has to happen here in
Python rather than in SQL, and it is done on lowercased substrings for the same
reason the rest of the training code does.
"""

# A region's `match` terms are substrings of a symptom name, all of which must
# be present. `exclude` drops a name that would otherwise match — the knee
# aspects are separated this way, since "knee pain - left posterior" contains
# everything "knee pain - left" does.
#
# `views` is which of the two drawings carry the region. The neck appears on
# both because a stiff neck is felt at the back and reached for at the front,
# and both taps mean the same symptom.
BODY_REGIONS = [
    {
        "key": "head",
        "label": "Head",
        "views": ["front", "back"],
        "match": ["headache"],
    },
    {
        "key": "neck",
        "label": "Neck",
        "views": ["front", "back"],
        "match": ["neck"],
    },
    {
        # Named for where it is felt, not for the symptom: someone who feels
        # sick taps their stomach. "Nausea" is what gets logged.
        "key": "abdomen",
        "label": "Tummy",
        "views": ["front"],
        "match": ["nausea"],
    },
]

# Knees are the one place precision is already recorded — fourteen separate
# entries, by side and by aspect — and throwing that away to make the drawing
# simpler would lose detail the analysis side has been collecting for months.
#
# Instead the aspect follows the view. Tapping a knee from the front offers the
# aspects you can point at from the front; from the back it is posterior alone,
# and a region with one option needs no second question at all.
KNEE_SIDES = [
    {"key": "knee_left", "label": "Left knee", "match": ["knee", "left"]},
    {"key": "knee_right", "label": "Right knee", "match": ["knee", "right"]},
]

# Aspect terms that belong to the back view. Anything else about a knee —
# anterior, medial, lateral, stiffness, swelling, giving way — is offered on
# the front, where it can be pointed at.
KNEE_BACK_TERMS = ["posterior"]

# Symptoms with no place on a body. They keep the same three strengths and the
# same single tap, as labelled chips beside the drawings, so there is one way
# to say how bad something is rather than two.
BODY_CHIPS = [
    {"key": "fatigue", "label": "Fatigue", "match": ["fatigue"]},
]


def _matches(name: str, match, exclude=()) -> bool:
    low = (name or "").lower()
    if any(term in low for term in exclude):
        return False
    return all(term in low for term in match)


def shorten_knee(name: str) -> str:
    """A knee symptom's name without the side, for the second-step menu.

    "Knee pain - left anterior" reads as "Pain - anterior" once you have
    already tapped the left knee; repeating the side in every option is noise.
    """
    low = (name or "").strip()
    for side in ("left", "right"):
        low = low.replace(f" - {side} ", " - ").replace(f" - {side}", "")
        low = low.replace(f" {side} ", " ")
    low = low.replace("Knee ", "").replace("knee ", "").strip(" -")
    return low[:1].upper() + low[1:] if low else name


def regions_for(symptoms, view: str, session_limit_keys=(), focus_keywords=()):
    """The tappable regions of one drawing, with the symptoms behind each.

    `symptoms` are (symptom_id, name) pairs for the user. The return value is a
    list of regions, each carrying its options; a region whose options are
    empty is dropped rather than drawn as a target that logs nothing.
    """
    in_scope = list(session_limit_keys) + list(focus_keywords)

    def relevant(name):
        return any(k in (name or "").lower() for k in in_scope)

    def limits(name):
        return any(k in (name or "").lower() for k in session_limit_keys)

    out = []

    for spec in BODY_REGIONS:
        if view not in spec["views"]:
            continue
        opts = [
            {"symptom_id": sid, "label": name, "limits_session": limits(name)}
            for sid, name in symptoms
            if relevant(name) and _matches(name, spec["match"])
        ]
        if opts:
            out.append({"key": spec["key"], "label": spec["label"],
                        "options": sorted(opts, key=lambda o: o["label"])})

    for side in KNEE_SIDES:
        opts = []
        for sid, name in symptoms:
            if not relevant(name) or not _matches(name, side["match"]):
                continue
            is_back = any(t in (name or "").lower() for t in KNEE_BACK_TERMS)
            if is_back != (view == "back"):
                continue
            opts.append({"symptom_id": sid, "label": shorten_knee(name),
                         "limits_session": limits(name)})
        if opts:
            out.append({"key": side["key"], "label": side["label"],
                        "options": sorted(opts, key=lambda o: o["label"])})

    return out


def chips_for(symptoms, session_limit_keys=(), focus_keywords=()):
    """The non-located symptoms, as chips beside the drawings."""
    in_scope = list(session_limit_keys) + list(focus_keywords)
    out = []
    for spec in BODY_CHIPS:
        for sid, name in symptoms:
            if not any(k in (name or "").lower() for k in in_scope):
                continue
            if _matches(name, spec["match"]):
                out.append({
                    "key": spec["key"],
                    "label": spec["label"],
                    "options": [{
                        "symptom_id": sid, "label": name,
                        "limits_session": any(k in (name or "").lower()
                                              for k in session_limit_keys),
                    }],
                })
                break
    return out
