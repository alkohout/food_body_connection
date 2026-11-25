"""Where today sits in the cycle, and the phase strength shown beside it."""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.api.routes.plot_time_series_analysis import (    # noqa: E402
    MENSTRUAL_DAYS, PHASE_STRENGTHS, cycle_length, cycle_phase)

FAILURES = []


def check(label, ok, detail=""):
    print(f"  {'pass' if ok else 'FAIL'}  {label}" + (f"  — {detail}" if not ok else ""))
    if not ok:
        FAILURES.append(label)


def _onsets(gap=32, n=5, start=date(2026, 1, 1)):
    """Evenly spaced onsets, so the median gap is exactly `gap`."""
    return [start + timedelta(days=gap * i) for i in range(n)]


def _phases(onsets, span):
    """The phase name on each day from the last onset, day 1 first."""
    last = onsets[-1]
    return [cycle_phase(onsets, last + timedelta(days=d))["phase"]
            for d in range(span)]


def test_the_four_phases_run_in_order_and_cover_every_day():
    """A gap would leave a day of the cycle with no phase to show."""
    onsets = _onsets(32)
    names = _phases(onsets, 32)
    check("day 1 is menstrual", names[0] == "Menstrual")
    check("every day of the cycle is named", all(names), names)
    seen = [n for i, n in enumerate(names) if i == 0 or n != names[i - 1]]
    check("the phases run menstrual, follicular, ovulation, luteal",
          seen == ["Menstrual", "Follicular", "Ovulation", "Luteal"], seen)


def test_the_bleed_is_not_called_follicular():
    """Counted from onset, so the first days must not read as a planning week."""
    names = _phases(_onsets(32), 8)
    check(f"days 1-{MENSTRUAL_DAYS} are menstrual",
          set(names[:MENSTRUAL_DAYS]) == {"Menstrual"}, names)
    check(f"day {MENSTRUAL_DAYS + 1} has moved on",
          names[MENSTRUAL_DAYS] == "Follicular", names)


def test_ovulation_is_placed_from_her_own_cycle_length():
    """A fixed day 14 would sit four days early on a 32-day cycle, putting
    'time to socialise' in the follicular phase and shortening the luteal."""
    long_cycle = _phases(_onsets(34), 34)
    short_cycle = _phases(_onsets(26), 26)
    first_ov_long = long_cycle.index("Ovulation") + 1
    first_ov_short = short_cycle.index("Ovulation") + 1
    check("a longer cycle ovulates later", first_ov_long > first_ov_short,
          f"{first_ov_long} vs {first_ov_short}")
    check("not pinned to day 14", first_ov_long != 14, str(first_ov_long))


def test_an_overdue_cycle_stays_luteal_and_says_so():
    """The phase has not ended; it is running late. Rolling over to menstrual
    would announce a period that has not happened."""
    onsets = _onsets(32)
    late = cycle_phase(onsets, onsets[-1] + timedelta(days=40))
    check("still luteal", late["phase"] == "Luteal", str(late))
    check("flagged overdue", late["overdue"] is True, str(late))
    check("the day keeps counting past the cycle", late["day"] == 41, str(late))
    on_time = cycle_phase(onsets, onsets[-1] + timedelta(days=20))
    check("not flagged mid-cycle", on_time["overdue"] is False, str(on_time))


def test_it_declines_rather_than_guessing():
    """Every one of these would otherwise print a confident phase built on
    nothing, which is worse than printing no phase at all."""
    onsets = _onsets(32)
    check("one onset is not a cycle", cycle_phase(onsets[:1], onsets[0]) is None)
    check("no onsets at all", cycle_phase([], date(2026, 6, 1)) is None)
    check("an onset logged in the future",
          cycle_phase(onsets, onsets[-1] - timedelta(days=3)) is None)
    check("history that stops more than two cycles back",
          cycle_phase(onsets, onsets[-1] + timedelta(days=65)) is None)
    check("but two cycles back is still projected",
          cycle_phase(onsets, onsets[-1] + timedelta(days=64)) is not None)


def test_every_phase_has_a_strength_to_show():
    """The phase card and the strength card are rendered together, so a phase
    with no sentence would leave a labelled card reading '—'."""
    for day in range(32):
        r = cycle_phase(_onsets(32), _onsets(32)[-1] + timedelta(days=day))
        if r["phase"] not in PHASE_STRENGTHS:
            check(f"day {day + 1} has a strength", False, r["phase"])
            return
    check("all four phases have a strength", len(PHASE_STRENGTHS) == 4,
          str(sorted(PHASE_STRENGTHS)))


def test_it_agrees_with_the_predicted_date():
    """The phase and the predicted next onset sit on the same card and are
    built from the same median gap; disagreeing would be visible."""
    # Invented dates with a real shape: uneven gaps whose median is 32, and a
    # count landing in the late luteal phase. Deliberately not copied from the
    # database — a dated menstrual history is the last thing that belongs in a
    # public repository, and the test does not need one to prove the maths.
    onsets = [date(2026, 1, 5), date(2026, 2, 4), date(2026, 3, 10),
              date(2026, 4, 10), date(2026, 5, 13), date(2026, 6, 14)]
    cl = cycle_length(onsets)
    check("the gaps are uneven, with a median of 32", cl == 32, str(cl))

    predicted = onsets[-1] + timedelta(days=cl)
    today = onsets[-1] + timedelta(days=29)
    r = cycle_phase(onsets, today)

    check("both read the same cycle length", r["cycle"] == cl, f"{r['cycle']} vs {cl}")
    # The invariant rather than a fixed date: the predicted onset must be day 1
    # of the next cycle, whatever the median turns out to be.
    check("the predicted onset is day 1 of the next cycle",
          predicted == today + timedelta(days=cl - (r["day"] - 1)),
          f"day {r['day']} of {cl}, predicted {predicted}")
    check("overdue exactly when the count has passed the cycle",
          r["overdue"] == (r["day"] > cl), f"day {r['day']} of {cl}")
    check("late luteal, as this count should be",
          r["phase"] == "Luteal" and not r["overdue"], str(r))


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
