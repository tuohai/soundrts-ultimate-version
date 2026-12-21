#!/usr/bin/env python3
"""Isolate my net-new edits: A (food-vs-wood helper) and E (defer food block)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
F = ROOT / "soundrts" / "worldplayercomputer.py"
TEST_FILE = "soundrts/tests/test_ai_aoe2_dark_age_eco.py"

cur = F.read_text(encoding="utf-8")

HELPER = '''    def _dark_age_food_outranks_wood(self):
        """True when food must outrank wood while saving for the first age.

        The dark-age save is the one moment where the AI must put every free
        hand on food: the age-up costs 500 food and nothing else on the plan
        produces it faster. Wood keeps a small reserve for the barracks, but
        it must not win the gathering priority — that is what froze jl3
        (every farm sat at 175/175, the 500-food click never happened).
        """
        if not self._saving_food_for_age():
            return False
        # A farm that is empty and waiting for its recultivate does need wood.
        if self._cultivate_missing_wood():
            return False
        return True

'''

RATIO_NEW = '''        if resource_index == 1 and self._keep_lumberjacks():
            if not (
                self._dark_age_food_outranks_wood()
                or (
                    self._age_up_needs_food()
                    and self._has_harvestable_food_buildings()
                    and not self._need_wood_for_age_up_farms()
                )
            ):
                return -3.0
'''
RATIO_OLD = '''        if resource_index == 1 and self._keep_lumberjacks():
            if not (
                self._age_up_needs_food()
                and self._has_harvestable_food_buildings()
                and not self._need_wood_for_age_up_farms()
            ):
                return -3.0
'''

IDLE_NEW = '''                    and not (
                        idx == 2
                        and (
                            self._dark_age_food_outranks_wood()
                            or (
                                self._age_up_needs_food()
                                and self._has_harvestable_food_buildings()
                                and not self._need_wood_for_age_up_farms()
                            )
                        )
                    )'''
IDLE_OLD = '''                    and not (
                        idx == 2
                        and self._age_up_needs_food()
                        and self._has_harvestable_food_buildings()
                        and not self._need_wood_for_age_up_farms()
                    )'''

DEFER = '''            # ... but training it must not eat the age-up food either. The
            # maker (barracks) is still placed by ``_follow_plan``; only the
            # food-cost training waits for the 500 food to be banked.
            # Only the FIRST expensive age counts: after feudal the castle
            # save must not freeze the army forever.
            if self._before_first_expensive_food_age():
                uc = rules.unit_class(type_name)
                cost = getattr(uc, "cost", None) or ()
                token_food = cost[2] if len(cost) > 2 else 0
                if token_food > 0:
                    phases = self._plan_unmet_phase_names()
                    res = getattr(self, "resources", None) or ()
                    have = res[2] if len(res) > 2 else 0
                    for phase in phases or ():
                        pc = rules.unit_class(phase)
                        pcost = getattr(pc, "cost", None) or ()
                        need = pcost[2] if len(pcost) > 2 else 0
                        if need and have < need:
                            return True
'''

VARIANTS = {
    "current (A+E)": [],
    "no A": [(HELPER, ""), (RATIO_NEW, RATIO_OLD), (IDLE_NEW, IDLE_OLD)],
    "no E": [(DEFER, "")],
    "no A no E": [(HELPER, ""), (RATIO_NEW, RATIO_OLD), (IDLE_NEW, IDLE_OLD),
                  (DEFER, "")],
}


def run(text, label):
    F.write_text(text, encoding="utf-8")
    r = subprocess.run(
        [sys.executable, "-m", "pytest", TEST_FILE, "-q"],
        capture_output=True, encoding="utf-8", errors="replace", cwd=ROOT,
    )
    failed = [ln.split("::")[-1] for ln in r.stdout.splitlines()
              if ln.startswith("FAILED")]
    tail = [ln for ln in r.stdout.splitlines() if "passed" in ln or "failed" in ln]
    print(f"{label}: {' | '.join(tail)}")
    if failed:
        print("     failed:", ", ".join(failed))


try:
    for label, subs in VARIANTS.items():
        text = cur
        for old, new in subs:
            if old not in text:
                print(f"{label}: MISSING MARKER")
                text = None
                break
            text = text.replace(old, new, 1)
        if text is None:
            continue
        run(text, label)
finally:
    F.write_text(cur, encoding="utf-8")
print("restored")
