"""Clip Player. Shared by the two read-only tabs, since both need to show
actual footage, not just data. Deliberately reads Camera Footage files
directly, not through the Footage Source seam — see
docs/c4/level-3-operator-dashboard.md's 'A choice worth naming'.
"""

from __future__ import annotations

from typing import Protocol


class ClipPlayer(Protocol):
    def play(
        self, camera_id: str, start_seconds: float, end_seconds: float
    ) -> None: ...
