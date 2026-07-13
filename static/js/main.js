const form = document.getElementById("analyze-form");
const photoInput = document.getElementById("photo-input");
const dropzone = document.getElementById("dropzone");
const dropzoneLabel = document.getElementById("dropzone-label");
const preview = document.getElementById("preview");
const submitBtn = document.getElementById("submit-btn");
const formError = document.getElementById("form-error");

const placeholder = document.getElementById("result-placeholder");
const resultCard = document.getElementById("result-card");
const stageLabelEl = document.getElementById("result-stage-label");
const stageDescEl = document.getElementById("result-stage-desc");
const confidenceEl = document.getElementById("result-confidence");
const planMessageEl = document.getElementById("result-plan-message");
const useEl = document.getElementById("result-use");
const warningsEl = document.getElementById("result-warnings");

function showError(message) {
  formError.textContent = message;
  formError.hidden = !message;
}

function setPreview(file) {
  const url = URL.createObjectURL(file);
  preview.src = url;
  preview.hidden = false;
  dropzoneLabel.hidden = true;
  submitBtn.disabled = false;
}

photoInput.addEventListener("change", () => {
  showError("");
  const file = photoInput.files[0];
  if (file) setPreview(file);
});

["dragover", "dragenter"].forEach((evt) =>
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  })
);

["dragleave", "drop"].forEach((evt) =>
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
  })
);

dropzone.addEventListener("drop", (e) => {
  const file = e.dataTransfer.files[0];
  if (!file) return;
  photoInput.files = e.dataTransfer.files;
  showError("");
  setPreview(file);
});

function renderResult(data) {
  placeholder.hidden = true;
  resultCard.hidden = false;

  stageLabelEl.textContent = data.stage.label;
  stageDescEl.textContent = data.stage.description;
  confidenceEl.textContent = `신뢰도 ${Math.round(data.confidence * 100)}%`;
  planMessageEl.textContent = data.plan.message;
  useEl.textContent = data.stage.recommended_use;

  if (data.warnings && data.warnings.length > 0) {
    warningsEl.hidden = false;
    warningsEl.innerHTML =
      "<strong>참고</strong><ul>" +
      data.warnings.map((w) => `<li>${w}</li>`).join("") +
      "</ul>";
  } else {
    warningsEl.hidden = true;
    warningsEl.innerHTML = "";
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");

  const file = photoInput.files[0];
  if (!file) {
    showError("사진을 선택해 주세요.");
    return;
  }

  const storage = form.querySelector('input[name="storage"]:checked').value;

  const body = new FormData();
  body.append("photo", file);
  body.append("storage", storage);

  submitBtn.disabled = true;
  submitBtn.textContent = "판별 중...";

  try {
    const res = await fetch("/api/analyze", { method: "POST", body });
    const data = await res.json();

    if (!res.ok) {
      showError(data.error || "판별에 실패했습니다. 다시 시도해 주세요.");
      return;
    }

    renderResult(data);
  } catch (err) {
    showError("서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "판별하기";
  }
});
