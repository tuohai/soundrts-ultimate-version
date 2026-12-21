"""Variant spec for robust_eval.py.

Each entry is (label, revert_tuple): the named functions are restored to their
HEAD version.  A label starting with "HEAD" means "use the HEAD file as-is".
"""

VARIANTS = [
    ("HEAD", ()),
    ("working copy (current)", ()),
    ("revert F (_follow_plan)", ("_follow_plan",)),
    ("revert W (wood_reserve)", ("_warehouse_spend_blocked_by_wood_reserve",)),
    ("revert S (send_workers)", ("_send_workers_toward_resources",)),
    ("revert T (target_bld_count)", ("_target_resource_building_count",)),
]
