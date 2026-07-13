"""Ripeness classification.

IMPORTANT / HONESTY NOTE (see PRD "정직한 신뢰 표시" / Known Risks):
This MVP does not yet ship the trained CNN described in the PRD (Foods 2024
dataset, 478 fruit / 14,710 images). Training that model is a separate
workstream. `HeuristicRipenessClassifier` below is an interim, fully
transparent color-heuristic stand-in so the rest of the product (F2-F5,
the web app, the days-remaining logic) can be built and demoed end-to-end.

It estimates ripeness from peel color only (hue/saturation/darkness),
which is exactly the kind of appearance-based signal the PRD says the
real model will also be limited to -- it does not measure taste or
firmness. Confidence is deliberately capped and warnings are surfaced
whenever the image looks ambiguous or badly lit, per F5.

`RipenessClassifier` is the interface a future trained-model
implementation should satisfy so it can be swapped in via
`get_classifier()` without touching the Flask layer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from PIL import Image

from .stages import STAGES

# Ripeness-index thresholds separating the 5 stages. The index itself is a
# 0 (least ripe) .. 1 (most ripe) score derived from peel color.
_STAGE_BOUNDARIES = (0.15, 0.35, 0.60, 0.82)

# Below this darkness (HSV value, 0-1) a pixel counts as "dark skin".
_DARK_VALUE_THRESHOLD = 0.35
# Hue band (0-1 scale) considered "avocado green".
_GREEN_HUE_RANGE = (0.20, 0.45)
_GREEN_MIN_SATURATION = 0.25
_GREEN_MIN_VALUE = 0.20
# Pixels this bright/dark are treated as clipped (over/under-exposed).
_CLIP_LOW_VALUE = 0.04
_CLIP_HIGH_VALUE = 0.97

_ANALYSIS_SIZE = (64, 64)


@dataclass
class ClassificationResult:
    stage_index: int
    confidence: float  # 0..1
    warnings: list[str] = field(default_factory=list)
    debug: dict = field(default_factory=dict)


class RipenessClassifier(Protocol):
    def predict(self, image: Image.Image) -> ClassificationResult: ...


class HeuristicRipenessClassifier:
    """Color-heuristic ripeness estimator. See module docstring."""

    def predict(self, image: Image.Image) -> ClassificationResult:
        thumb = image.convert("RGB").resize(_ANALYSIS_SIZE)
        hsv = thumb.convert("HSV")
        pixels = list(hsv.getdata())
        n = len(pixels)

        dark_count = 0
        green_count = 0
        clipped_count = 0
        s_total = 0.0
        v_total = 0.0

        for h_raw, s_raw, v_raw in pixels:
            h, s, v = h_raw / 255.0, s_raw / 255.0, v_raw / 255.0
            s_total += s
            v_total += v
            if v < _DARK_VALUE_THRESHOLD:
                dark_count += 1
            if (
                _GREEN_HUE_RANGE[0] <= h <= _GREEN_HUE_RANGE[1]
                and s >= _GREEN_MIN_SATURATION
                and v >= _GREEN_MIN_VALUE
            ):
                green_count += 1
            if v < _CLIP_LOW_VALUE or v > _CLIP_HIGH_VALUE:
                clipped_count += 1

        dark_ratio = dark_count / n
        green_ratio = green_count / n
        clipped_ratio = clipped_count / n
        mean_s = s_total / n
        mean_v = v_total / n

        ripeness_index = (
            0.55 * dark_ratio + 0.30 * (1 - green_ratio) + 0.15 * (1 - mean_s)
        )
        ripeness_index = max(0.0, min(1.0, ripeness_index))

        stage_index = 0
        for boundary in _STAGE_BOUNDARIES:
            if ripeness_index >= boundary:
                stage_index += 1

        margin = min(abs(ripeness_index - b) for b in _STAGE_BOUNDARIES)
        margin_score = min(margin / 0.08, 1.0)
        confidence = 0.45 + 0.35 * margin_score

        warnings: list[str] = []

        if clipped_ratio > 0.25:
            confidence -= 0.15
            warnings.append(
                "이미지 노출이 과다하거나 부족해 보입니다. 밝은 곳에서 다시 촬영해 보세요."
            )

        if dark_ratio > 0.3 and green_ratio > 0.3:
            confidence -= 0.15
            warnings.append(
                "녹색과 어두운 영역이 함께 감지되어 판별이 불확실합니다. "
                "아보카도가 화면을 꽉 채우도록 다시 촬영해 보세요."
            )

        if mean_v < 0.12:
            confidence -= 0.2
            warnings.append("이미지가 전반적으로 너무 어둡습니다.")

        confidence = max(0.05, min(0.95, confidence))

        if confidence < 0.5 and not warnings:
            warnings.append("판별 신뢰도가 낮습니다. 다른 각도에서 다시 촬영해 보세요.")

        return ClassificationResult(
            stage_index=stage_index,
            confidence=round(confidence, 2),
            warnings=warnings,
            debug={
                "ripeness_index": round(ripeness_index, 3),
                "dark_ratio": round(dark_ratio, 3),
                "green_ratio": round(green_ratio, 3),
                "clipped_ratio": round(clipped_ratio, 3),
                "mean_saturation": round(mean_s, 3),
                "mean_value": round(mean_v, 3),
            },
        )


def get_classifier() -> RipenessClassifier:
    return HeuristicRipenessClassifier()


assert len(_STAGE_BOUNDARIES) == len(STAGES) - 1
