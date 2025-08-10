const uploadForm = document.getElementById("uploadForm");
const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const questionInput = document.getElementById("questionInput");
const askBtn = document.getElementById("askBtn");
const messages = document.getElementById("messages");

const summaryCard = document.getElementById("summaryCard");
const summaryText = document.getElementById("summaryText");
const previewText = document.getElementById("previewText");

const healthDot = document.getElementById("healthDot");

let uploaded = false;

async function checkHealth() {
  try {
    const res = await fetch("/health");
    const data = await res.json();
    if (data && data.ok) healthDot.classList.add("ok");
  } catch (e) {
    // leave as red
  }
}
checkHealth();

function addMessage(role, text, sources = []) {
  const div = document.createElement("div");
  div.className = role === "user" ? "question" : "answer";
  div.textContent = text;
  messages.appendChild(div);

  if (role === "assistant" && Array.isArray(sources) && sources.length) {
    const wrap = document.createElement("div");
    wrap.className = "source-list";
    sources.forEach(s => {
      const chip = document.createElement("span");
      chip.className = "source-item";
      const cid = s.chunk_id !== undefined ? `C${s.chunk_id}` : "C?";
      chip.textContent = `[${cid}] score=${s.score} — ${s.snippet}`;
      wrap.appendChild(chip);
    });
    messages.appendChild(wrap);
  }

  messages.scrollTop = messages.scrollHeight;
}

uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!fileInput.files || fileInput.files.length === 0) {
    uploadStatus.textContent = "Please choose a PDF.";
    return;
  }

  uploadBtn.disabled = true;
  uploadStatus.textContent = "Uploading & processing…";

  const fd = new FormData();
  fd.append("file", fileInput.files[0]);

  try {
    const res = await fetch("/upload", { method: "POST", body: fd });
    const data = await res.json();
    if (!data.ok) {
      uploadStatus.textContent = `Upload error: ${data.error || "unknown"}`;
      uploadBtn.disabled = false;
      return;
    }

    uploaded = true;
    uploadStatus.textContent =
      `✅ ${data.message} (words: ${data.words}, chunks: ${data.chunks})`;
    questionInput.disabled = false;
    askBtn.disabled = false;
    questionInput.focus();

    // Summary & preview
    summaryCard.style.display = "block";
    summaryText.textContent = data.summary || "(no summary)";
    previewText.textContent = data.preview || "(no preview)";

  } catch (err) {
    console.error(err);
    uploadStatus.textContent = "Upload failed. Check the server logs.";
  } finally {
    uploadBtn.disabled = false;
  }
});

askBtn.addEventListener("click", askQuestion);
questionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    askQuestion();
  }
});

async function askQuestion() {
  const q = questionInput.value.trim();
  if (!uploaded) {
    addMessage("assistant", "Please upload your résumé first.");
    return;
  }
  if (!q) return;

  addMessage("user", q);
  questionInput.value = "";
  askBtn.disabled = true;

  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: q }),
    });
    const data = await res.json();
    if (!data.ok) {
      addMessage("assistant", `Error: ${data.error || "unknown"}`);
      return;
    }
    addMessage("assistant", data.answer || "(no answer)", data.sources || []);
  } catch (err) {
    console.error(err);
    addMessage("assistant", "Request failed. Check the server logs.");
  } finally {
    askBtn.disabled = false;
    questionInput.focus();
  }
}
