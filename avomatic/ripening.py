"""Storage-aware ripening timeline (F2 + F3).

Storage condition is a user-provided post-processing parameter, never a
model input -- it isn't recoverable from a photo, and the PRD explicitly
calls out competitors' mistake of ignoring it (see PRD "Value" section).

The day estimates below are a linear approximation anchored to the PRD's
Foods (2024) reference point: ripening at 10C proceeds roughly 2.3x slower
than at 20C (R^2 ~ 0.95 in the paper for stage -> remaining-days). The
per-stage baseline day counts and the "warm/상온" multiplier are this
project's own placeholder estimates, NOT fitted to the paper's raw data,
and should be recalibrated once the real dataset is available.
"""

from __future__ import annotations

from dataclasses import dataclass

from .stages import OPTIMAL_STAGE_INDEXES, STAGES

# days-to-optimal-window-start / days-to-window-end, at a 20C reference
# temperature, indexed by stage.
_BASELINE_DAYS_20C = {
    0: (4.5, 7.5),  # unripe
    1: (2.0, 5.0),  # breaking
    2: (0.0, 2.5),  # ripe1 (already in window)
    3: (0.0, 1.0),  # ripe2 (still in window, closing soon)
    4: (0.0, 0.0),  # overripe (window already passed)
}


@dataclass(frozen=True)
class StorageCondition:
    key: str
    label_ko: str
    temp_c: str
    rate_multiplier: float  # relative ripening speed vs. the 20C baseline


STORAGE_CONDITIONS = {
    "fridge": StorageCondition(
        key="fridge",
        label_ko="냉장 보관",
        temp_c="약 10°C",
        rate_multiplier=1 / 2.3,
    ),
    "room": StorageCondition(
        key="room",
        label_ko="실온 보관",
        temp_c="약 20°C",
        rate_multiplier=1.0,
    ),
    "warm": StorageCondition(
        key="warm",
        label_ko="따뜻한 상온",
        temp_c="약 27°C 이상 (여름철 실내 등)",
        rate_multiplier=1.7,
    ),
}

DEFAULT_STORAGE_KEY = "room"


@dataclass
class RipeningPlan:
    status: str  # "already_overripe" | "ready_now" | "last_call" | "wait"
    days_to_ready: float
    days_to_overripe: float | None
    message_ko: str


def get_storage_condition(key: str) -> StorageCondition:
    return STORAGE_CONDITIONS.get(key, STORAGE_CONDITIONS[DEFAULT_STORAGE_KEY])


def compute_plan(stage_index: int, storage_key: str) -> RipeningPlan:
    storage = get_storage_condition(storage_key)
    base_to_ready, base_to_overripe = _BASELINE_DAYS_20C[stage_index]

    # A slower rate_multiplier < 1 means ripening is faster than baseline
    # (e.g. fridge = 1/2.3), so days *needed* scale by 1 / rate_multiplier.
    scale = 1.0 / storage.rate_multiplier
    days_to_ready = round(base_to_ready * scale, 1)
    days_to_overripe = round(base_to_overripe * scale, 1)

    if stage_index == 4:
        return RipeningPlan(
            status="already_overripe",
            days_to_ready=0.0,
            days_to_overripe=0.0,
            message_ko="이미 과숙 단계입니다. 잘라서 상태를 확인한 뒤 바로 드시거나 폐기하세요.",
        )

    if stage_index in OPTIMAL_STAGE_INDEXES:
        if days_to_overripe <= 1.0:
            return RipeningPlan(
                status="last_call",
                days_to_ready=0.0,
                days_to_overripe=days_to_overripe,
                message_ko=(
                    "지금이 딱 먹기 좋은 시점입니다. "
                    f"{storage.label_ko} 기준 약 {days_to_overripe}일 안에 드시는 걸 추천해요."
                ),
            )
        return RipeningPlan(
            status="ready_now",
            days_to_ready=0.0,
            days_to_overripe=days_to_overripe,
            message_ko=(
                f"지금 드셔도 좋습니다. {storage.label_ko} 기준 약 {days_to_overripe}일 "
                "정도는 이 상태가 유지될 것으로 보여요."
            ),
        )

    return RipeningPlan(
        status="wait",
        days_to_ready=days_to_ready,
        days_to_overripe=days_to_overripe,
        message_ko=(
            f"{storage.label_ko} 기준 약 {days_to_ready}일 뒤가 먹기 좋은 시점입니다."
        ),
    )


assert set(_BASELINE_DAYS_20C) == {s.index for s in STAGES}
