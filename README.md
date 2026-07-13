# Avomatic — 아보카도 숙성도 판별 서비스

사진 한 장으로 아보카도의 숙성 단계를 추정하고, 사용자가 선택한 보관 방법(냉장/실온/따뜻한 상온)에
맞춰 언제 먹으면 좋을지 알려주는 웹 서비스입니다. 자세한 배경과 범위는 PRD를 참고하세요.

## 현재 상태 (MVP)

- **F1 숙성 단계 판별**: 구현됨. 단, 아직 학습된 CNN이 아니라 색상 기반 휴리스틱
  (`avomatic/classifier.py`)입니다. Foods(2024) 데이터셋으로 모델을 학습하는 것은 후속 작업이며,
  `RipenessClassifier` 인터페이스를 그대로 구현하면 `app.py` 수정 없이 교체할 수 있습니다.
- **F2 보관 조건 입력 / F3 섭취 시점 추천**: 구현됨 (`avomatic/ripening.py`). 10°C 냉장이 20°C
  실온 대비 약 2.3배 느리다는 PRD의 논문 인용치를 기준으로, 나머지 계수(단계별 기준 일수, 여름철
  상온 배율)는 이 프로젝트에서 잡은 근사치이며 추후 실측 데이터로 보정이 필요합니다.
- **F4 결과 카드 / F5 정직한 신뢰 표시**: 구현됨. 신뢰도, 판별 경고(노출 과다/모호한 이미지 등),
  모델 한계 고지를 화면 하단에 명시합니다.

## 프로젝트 구조

```
app.py                  Flask 라우트 (/, /api/analyze, /health)
avomatic/
  stages.py             5단계 숙성 단계 정의
  classifier.py         숙성 단계 판별 (현재: 색상 휴리스틱)
  ripening.py           보관 방법별 "언제 먹으면 좋은지" 계산
templates/index.html    업로드 폼 + 결과 카드 UI
static/css/style.css
static/js/main.js       업로드/드래그앤드롭, 결과 렌더링
```

## 로컬 실행

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

브라우저에서 `http://localhost:5000`으로 접속합니다.

## 서버 배포 (Render)

`Procfile`이 포함되어 있어 Render 등 Heroku 계열 플랫폼에서 다음 명령으로 실행됩니다.

```bash
gunicorn app:app
```

플랫폼에서 제공하는 `PORT` 환경 변수를 앱이 자동으로 사용합니다.

## 알려진 한계 (PRD "Known Risks" 참고)

- 판별 로직이 실제 학습 데이터가 아닌 휴리스틱이라 정확도가 논문 수준(70%+)에 미치지 못할 수 있습니다.
- 조명, 배경, 카메라 화이트밸런스에 따라 결과가 흔들릴 수 있어 신뢰도/경고 문구로 이를 알립니다.
- 보관 조건별 계수는 근사치이며, 실제 논문 데이터로 재보정이 필요합니다.
- 맛·당도·내부 상태는 예측하지 않으며, 겉모습 기반 숙성 단계만 추정합니다.
