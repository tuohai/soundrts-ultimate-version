"""Apply/remove a candidate patch in the scratch worktree and measure jl1/jl3."""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(r"C:\Users\Administrator\AppData\Local\Temp\srts_clean_jl1")
REL = "soundrts/worldplayercomputer.py"
SRC = ROOT / REL
DST = SCRATCH / REL

PATCH_FROM = """                if self._would_spend_past_plan_building(
                    t.cost, ignore_age_defer=True
                ):
                    continue
                if i == 2 and self._should_defer_food_building_expansion(t.cost):
                    continue
"""

PATCH_TO = """                if self._would_spend_past_plan_building(
                    t.cost, ignore_age_defer=True
                ):
                    # While the first expensive food age is still unpaid, the
                    # food engine outranks the military wood reserve: the
                    # pending barracks (175 wood) must not block the farms
                    # that pay for the age-up itself.
                    if not (i == 2 and self._dark_age_food_priority()):
                        continue
                if i == 2 and self._should_defer_food_building_expansion(t.cost):
                    continue
"""

HELPER_FROM = """    def _dark_age_food_still_short(self):
"""

HELPER_TO = '''    def _dark_age_food_priority(self):
        """True while the dark-age food engine must outrank the wood reserve.

        The first expensive food age (AoE2 feudal, 500 food) is paid for by
        farms, and a farm costs 60 wood. If the pending military building
        (AoE2 barracks, 175 wood) is treated as a hard reserve while the
        dark-age get line is workers-only, every farm is refused until
        235 wood are in the bank: the AI builds its four farms one at a
        time and clicks feudal at 15-17 minutes instead of 11-13 (jl1).

        The food engine therefore wins the wood while the age-up is unpaid.
        The barracks itself is placed by the get line (see
        ``_ensure_plan_production_building``), so it does not need a
        reservation to be built.
        """
        if not self._before_first_expensive_food_age():
            return False
        first = self._first_expensive_food_phase_name()
        if not first:
            return False
        pc = rules.unit_class(first)
        if pc is None:
            return False
        cost = getattr(pc, "cost", None) or ()
        need = cost[2] if len(cost) > 2 else 0
        if not need:
            return False
        res = getattr(self, "resources", None) or ()
        have = res[2] if len(res) > 2 else 0
        return have < need

    def _dark_age_food_still_short(self):
'''


def apply_patch():
    text = SRC.read_text(encoding="utf-8")
    if PATCH_FROM not in text:
        raise SystemExit("PATCH_FROM not found")
    text = text.replace(PATCH_FROM, PATCH_TO, 1)
    if HELPER_FROM not in text:
        raise SystemExit("HELPER_FROM not found")
    text = text.replace(HELPER_FROM, HELPER_TO, 1)
    DST.write_text(text, encoding="utf-8")
    print("patch applied")


def restore():
    shutil.copyfile(SRC, DST)
    print("restored")


def measure(script, patterns):
    r = subprocess.run(
        ["python", script], cwd=SCRATCH, capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    lines = [
        ln for ln in out.splitlines()
        if any(p in ln for p in patterns)
    ]
    return "\n".join(lines)


def main():
    cmd = sys.argv[1]
    if cmd == "apply":
        apply_patch()
    elif cmd == "restore":
        restore()
    elif cmd == "measure":
        print("--- jl1 click ---")
        print(measure("_tools/probe_jl1_click_time.py", ["CLICK at"]))
        print("--- jl3 milestones ---")
        print(measure("_tools/probe_jl3_click.py", ["###"]))
    elif cmd == "tests":
        r = subprocess.run(
            ["python", "-m", "pytest",
             "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
             "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl3_intermediate_builds_feudal_military_buildings",
             "-q"],
            cwd=SCRATCH, capture_output=True,
        )
        out = r.stdout.decode("utf-8", errors="replace")
        print("\n".join(out.splitlines()[-15:]))


if __name__ == "__main__":
    main()
