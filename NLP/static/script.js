const promptEl = document.getElementById("prompt");
const targetEl = document.getElementById("target");
const outputEl = document.getElementById("output");
const convertBtn = document.getElementById("convertBtn");
const copyBtn = document.getElementById("copyBtn");
const downloadBtn = document.getElementById("downloadBtn");
const clearBtn = document.getElementById("clearBtn");
const loader = document.getElementById("loader");

convertBtn.addEventListener("click", async () => {
  const prompt = promptEl.value.trim();
  const target = targetEl.value;

  if (!prompt) {
    alert("Please enter a prompt.");
    return;
  }

  loader.classList.remove("hidden");
  outputEl.textContent = "";
  convertBtn.disabled = true;
  convertBtn.textContent = "Converting...";

  try {
    const response = await fetch("/api/convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt, target }),
    });

    const data = await response.json();
    loader.classList.add("hidden");
    convertBtn.disabled = false;
    convertBtn.textContent = "Convert";

    if (response.ok) {
      outputEl.textContent = data.code || "-- No code generated --";
    } else {
      outputEl.textContent = `Error: ${data.error}`;
    }
  } catch (error) {
    loader.classList.add("hidden");
    outputEl.textContent = `Network error: ${error.message}`;
  }
});

copyBtn.addEventListener("click", async () => {
  const text = outputEl.textContent;
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);
    copyBtn.textContent = "Copied!";
    setTimeout(() => (copyBtn.textContent = "Copy"), 1200);
  } catch {
    alert("Copy failed. Please copy manually.");
  }
});

downloadBtn.addEventListener("click", () => {
  const text = outputEl.textContent;
  if (!text) return;
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = targetEl.value === "python" ? "generated.py" : "generated.sql";
  document.body.appendChild(a);
  a.click();
  a.remove();
});

clearBtn.addEventListener("click", () => {
  promptEl.value = "";
  outputEl.textContent = "";
});
