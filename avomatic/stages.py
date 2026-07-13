"""Ripeness stage definitions.

Five stages, ordered from least to most ripe. Indexes are 0-based internally;
the PRD refers to them as stage 1-5 in Korean copy.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Stage:
    index: int
    key: str
    label_ko: str
    description_ko: str
    recommended_use_ko: str


STAGES = [
    Stage(
        index=0,
        key="unripe",
        label_ko="덜 익음 (Unripe)",
        description_ko="껍질이 밝은 녹색이고 매우 단단합니다. 아직 먹기엔 이릅니다.",
        recommended_use_ko="상온에 며칠 두어 후숙시키세요.",
    ),
    Stage(
        index=1,
        key="breaking",
        label_ko="익어가는 중 (Breaking)",
        description_ko="녹색이 짙어지고 살짝 눌러보면 약간의 탄력이 느껴지기 시작합니다.",
        recommended_use_ko="하루 이틀 더 두면 먹기 좋아집니다.",
    ),
    Stage(
        index=2,
        key="ripe1",
        label_ko="적당히 익음 (Ripe)",
        description_ko="껍질이 짙은 녹갈색~암갈색이고 눌렀을 때 부드럽게 들어갑니다. 먹기 좋은 단계입니다.",
        recommended_use_ko="슬라이스해서 토스트나 샐러드에 바로 사용하세요.",
    ),
    Stage(
        index=3,
        key="ripe2",
        label_ko="완숙 (Ripe+)",
        description_ko="껍질이 거의 검은색에 가깝고 눌렀을 때 잘 들어갑니다. 가장 부드럽고 맛이 좋은 시기입니다.",
        recommended_use_ko="과카몰리나 스프레드에 특히 잘 어울립니다. 가능한 빨리 드세요.",
    ),
    Stage(
        index=4,
        key="overripe",
        label_ko="과숙 (Overripe)",
        description_ko="껍질이 검고 눌렀을 때 매우 무르거나 움푹 들어갑니다. 갈변·상함이 진행되었을 수 있습니다.",
        recommended_use_ko="잘라서 내부 색과 냄새를 확인한 뒤, 갈변이 심하면 폐기하세요.",
    ),
]

# Stage indexes considered the "optimal eating window" per the PRD
# ("적기(3~4단계)" in 1-indexed Korean copy == ripe1/ripe2 here).
OPTIMAL_STAGE_INDEXES = {2, 3}


def get_stage(index: int) -> Stage:
    return STAGES[index]
