const API_BASE = window.API_BASE || "http://localhost:8000";

const statusBadge = document.getElementById("status-badge");
const resultsOutput = document.getElementById("results-output");
const textForm = document.getElementById("text-form");
const imageForm = document.getElementById("image-form");
const parseForm = document.getElementById("parse-form");
const historyBtn = document.getElementById("history-btn");

const setStatus = (label, tone = "idle") => {
  statusBadge.textContent = label;
  statusBadge.dataset.tone = tone;
};

const renderResult = (title, payload) => {
  const timestamp = new Date().toLocaleTimeString();
  const formatted = JSON.stringify(payload, null, 2);
  resultsOutput.textContent = `[${timestamp}] ${title}\n\n${formatted}`;
};

const handleError = (err) => {
  console.error(err);
  setStatus("ошибка", "error");
  resultsOutput.textContent = `Ошибка: ${err.message || err}`;
};

const requestJSON = async (endpoint, options) => {
  const response = await fetch(`${API_BASE}${endpoint}`, options);
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    throw new Error(detail.detail || response.statusText);
  }
  return response.json();
};

textForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = document.getElementById("text-input").value.trim();
  if (!text) {
    return;
  }
  setStatus("анализ...", "progress");
  try {
    const payload = await requestJSON("/analyze_text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    renderResult("Ответ текстового анализа", payload);
    setStatus("готово", "success");
  } catch (err) {
    handleError(err);
  }
});

imageForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const fileInput = document.getElementById("image-input");
  if (!fileInput.files.length) {
    return;
  }
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  setStatus("анализ...", "progress");
  try {
    const payload = await requestJSON("/analyze_image", {
      method: "POST",
      body: formData,
    });
    renderResult("Ответ анализа изображения", payload);
    setStatus("готово", "success");
  } catch (err) {
    handleError(err);
  }
});

parseForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const url = document.getElementById("url-input").value.trim();
  if (!url) {
    return;
  }
  setStatus("парсинг...", "progress");
  try {
    const payload = await requestJSON("/parse_demo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    renderResult("Демо-парсинг", payload);
    setStatus("готово", "success");
  } catch (err) {
    handleError(err);
  }
});

historyBtn.addEventListener("click", async () => {
  setStatus("история", "progress");
  try {
    const payload = await requestJSON("/history");
    renderResult("Последние запросы", payload);
    setStatus("готово", "success");
  } catch (err) {
    handleError(err);
  }
});

