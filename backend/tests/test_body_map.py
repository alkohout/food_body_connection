"""The body map: which part of the drawing stands for which logged symptom."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.data.body_map import (                    # noqa: E402
    BODY_CHIPS, BODY_REGIONS, KNEE_SIDES, chips_for, regions_for,
    shorten_knee)
from app.data.programs import SESSION_LIMITS       # noqa: E402

FAILURES = []

# A stand-in for one person's symptom list: the four that reshape a session,
# the knee family in both aspects, and two that are in neither group and so
# must not appear on the map at all.
SYMPTOMS = [
    (1, "Headache"),
    (2, "Neck pain"),
    (3, "Nausea"),
    (4, "Fatigue"),
    (5, "Knee pain - left anterior"),
    (6, "Knee pain - left posterior"),
    (7, "Knee pain - right medial"),
    (8, "Knee stiffness - left"),
    (9, "Knee giving way - right"),
    (10, "Sneezing"),              # not session-limiting, not the programme's
    (11, "Eczema"),                # likewise
]
LIMITS = tuple(SESSION_LIMITS)
FOCUS = ["knee"]


def check(label, ok, detail=""):
    print(f"  {'pass' if ok else 'FAIL'}  {label}" + (f"  — {detail}" if not ok else ""))
    if not ok:
        FAILURES.append(label)


def _front():
    return regions_for(SYMPTOMS, "front", LIMITS, FOCUS)


def _back():
    return regions_for(SYMPTOMS, "back", LIMITS, FOCUS)


def _by_key(groups):
    return {g["key"]: g for g in groups}


def test_only_what_changes_the_session_is_on_the_map():
    """A map of all 77 symptoms would bury the four that reshape the day —
    which is the mistake the dropdown card it replaces already made."""
    labels = [o["label"] for g in _front() + _back() for o in g["options"]]
    labels += [o["label"] for g in chips_for(SYMPTOMS, LIMITS, FOCUS)
               for o in g["options"]]
    check("an unrelated symptom is not on the map",
          "Sneezing" not in labels and "Eczema" not in labels, str(labels))
    check("the session-limiting four are all reachable",
          {"Headache", "Neck pain", "Nausea", "Fatigue"} <= set(labels), str(labels))


def test_a_region_with_nothing_behind_it_is_not_drawn():
    """A tappable region that logs nothing is a target that does nothing."""
    none_logged = regions_for([(1, "Sneezing")], "front", LIMITS, FOCUS)
    check("no symptoms in scope means no regions", none_logged == [], str(none_logged))
    # Nausea is the only thing behind the tummy, so without it the region goes.
    without = [s for s in SYMPTOMS if s[1] != "Nausea"]
    keys = _by_key(regions_for(without, "front", LIMITS, FOCUS))
    check("the tummy goes when nausea is not in the list", "abdomen" not in keys,
          str(sorted(keys)))


def test_the_tummy_is_only_on_the_front():
    """Nausea is tapped on the stomach; there is no back of a stomach."""
    check("front has it", "abdomen" in _by_key(_front()))
    check("back does not", "abdomen" not in _by_key(_back()))


def test_the_neck_is_on_both_views_and_means_one_symptom():
    """A stiff neck is felt behind and reached for in front. Tapping either
    must be the same log, not two."""
    f = _by_key(_front())["neck"]
    b = _by_key(_back())["neck"]
    check("same symptom id from either view",
          [o["symptom_id"] for o in f["options"]] == [o["symptom_id"] for o in b["options"]],
          f"{f['options']} vs {b['options']}")


def test_the_knee_aspect_follows_the_view():
    """Posterior knee pain cannot be pointed at from the front. Splitting the
    aspects by view keeps the second step short and the targets large."""
    front_left = _by_key(_front())["knee_left"]["options"]
    back_left = _by_key(_back())["knee_left"]["options"]
    fl = {o["label"] for o in front_left}
    bl = {o["label"] for o in back_left}
    check("anterior is offered from the front", "Pain - anterior" in fl, str(fl))
    check("posterior is not", "Pain - posterior" not in fl, str(fl))
    check("posterior is offered from the back", bl == {"Pain - posterior"}, str(bl))
    check("stiffness is a front option", "Stiffness" in fl, str(fl))


def test_sides_do_not_leak_into_each_other():
    """Tapping the left knee must never offer a right-knee symptom."""
    for view in ("front", "back"):
        groups = _by_key(regions_for(SYMPTOMS, view, LIMITS, FOCUS))
        left = {o["symptom_id"] for o in groups.get("knee_left", {}).get("options", [])}
        right = {o["symptom_id"] for o in groups.get("knee_right", {}).get("options", [])}
        check(f"{view}: no symptom on both sides", not (left & right),
              f"shared {left & right}")


def test_a_single_option_region_needs_no_second_question():
    """The frontend cycles a one-option region directly. If a region that
    should be direct grew a second option, it would start asking."""
    direct = {g["key"] for g in _front() + _back() if len(g["options"]) == 1}
    check("head, neck and the posterior knees are direct",
          {"head", "neck"} <= direct, str(sorted(direct)))
    back = _by_key(_back())
    check("back knees are direct", len(back["knee_left"]["options"]) == 1,
          str(back["knee_left"]["options"]))


def test_the_side_is_dropped_from_the_second_step_labels():
    """Having tapped the left knee, "left" in every option is noise."""
    check("pain keeps its aspect",
          shorten_knee("Knee pain - left anterior") == "Pain - anterior")
    check("stiffness loses the side",
          shorten_knee("Knee stiffness - left") == "Stiffness")
    check("giving way reads as a phrase",
          shorten_knee("Knee giving way - right") == "Giving way")
    for _, name in SYMPTOMS:
        if "knee" in name.lower():
            short = shorten_knee(name)
            check(f"{name!r} keeps no side", "left" not in short.lower()
                  and "right" not in short.lower(), short)


def test_fatigue_is_a_chip_because_it_is_nowhere():
    """It limits a session but has no place on a body, so it sits beside the
    drawings rather than being left out or given a made-up location."""
    chips = chips_for(SYMPTOMS, LIMITS, FOCUS)
    keys = {c["key"] for c in chips}
    check("fatigue is a chip", keys == {"fatigue"}, str(keys))
    check("it carries exactly one symptom", len(chips[0]["options"]) == 1)
    check("and is marked as limiting the session",
          chips[0]["options"][0]["limits_session"] is True, str(chips[0]))
    check("no chip is also a region",
          not ({c["key"] for c in BODY_CHIPS}
               & {r["key"] for r in BODY_REGIONS}))


def test_the_back_view_swaps_left_and_right_in_the_markup():
    """Seen from behind, the person's left knee is on the viewer's right. The
    two drawings share their geometry, so if the swap were ever dropped the
    same tap would quietly log the wrong knee."""
    html = (ROOT / "docs" / "dashboard.html").read_text()
    out = {}
    for view in ("front", "back"):
        m = re.search(rf'data-view="{view}".*?</svg>', html, re.S)
        if not m:
            check(f"the {view} drawing is in the page", False)
            return
        out[view] = {
            side: float(re.search(
                rf'data-region="knee_{side}"\s+cx="([\d.]+)"', m.group(0)).group(1))
            for side in ("left", "right")
        }
    check("front: left knee is drawn left of the right knee",
          out["front"]["left"] < out["front"]["right"], str(out["front"]))
    check("back: the sides are swapped",
          out["back"]["left"] > out["back"]["right"], str(out["back"]))
    check("the same two positions are used in both views",
          sorted(out["front"].values()) == sorted(out["back"].values()), str(out))


def test_the_drawing_and_the_backend_agree_on_region_keys():
    """The page's data-region attributes are matched against the keys this
    module produces. A rename on either side silently turns a tappable part of
    the body into a target that does nothing, with no error anywhere."""
    html = (ROOT / "docs" / "dashboard.html").read_text()
    drawn = set(re.findall(r'data-region="(\w+)"', html))
    defined = {r["key"] for r in BODY_REGIONS} | {k["key"] for k in KNEE_SIDES}
    check("every drawn region is one the backend can fill",
          not (drawn - defined), f"orphans: {sorted(drawn - defined)}")
    check("every region the backend defines is drawn",
          not (defined - drawn), f"undrawn: {sorted(defined - drawn)}")
    check("both views carry the same region keys",
          len(re.findall(r'class="bm-region"', html)) == 2 * len(drawn),
          str(len(re.findall(r'class="bm-region"', html))))


if __name__ == "__main__":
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
