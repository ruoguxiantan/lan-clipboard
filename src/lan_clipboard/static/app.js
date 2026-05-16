const textArea = document.querySelector("#clipboard-text");
const statusLine = document.querySelector("#status");
const revisionBadge = document.querySelector("#revision");
const saveButton = document.querySelector("#save-button");
const copyButton = document.querySelector("#copy-button");
const clearButton = document.querySelector("#clear-button");

const token = window.LAN_CLIPBOARD_TOKEN || new URLSearchParams(location.search).get("token") || "";
const query = token ? `?token=${encodeURIComponent(token)}` : "";

function setStatus(message) {
  statusLine.textContent = message;
}

function applySnapshot(snapshot) {
  textArea.value = snapshot.text;
  revisionBadge.textContent = `rev ${snapshot.revision}`;
}

async function request(path, options = {}) {
  const headers = {
    ...(options.headers || {}),
  };
  if (token) {
    headers["X-Clipboard-Token"] = token;
  }

  const response = await fetch(`${path}${query}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

async function loadClipboard() {
  const snapshot = await request("/api/clipboard");
  applySnapshot(snapshot);
}

async function saveClipboard() {
  const snapshot = await request("/api/clipboard", {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text: textArea.value }),
  });
  applySnapshot(snapshot);
}

async function clearClipboard() {
  const snapshot = await request("/api/clipboard", {
    method: "DELETE",
  });
  applySnapshot(snapshot);
}

async function copyClipboard() {
  await navigator.clipboard.writeText(textArea.value);
  setStatus("Copied");
}

function connectWebSocket() {
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  const socket = new WebSocket(`${protocol}://${location.host}/ws/clipboard${query}`);

  socket.addEventListener("open", () => setStatus("Connected"));
  socket.addEventListener("message", (event) => {
    applySnapshot(JSON.parse(event.data));
    setStatus("Updated");
  });
  socket.addEventListener("close", () => {
    setStatus("Disconnected");
    setTimeout(connectWebSocket, 1500);
  });
}

saveButton.addEventListener("click", () => {
  saveClipboard().catch((error) => setStatus(error.message));
});

clearButton.addEventListener("click", () => {
  clearClipboard().catch((error) => setStatus(error.message));
});

copyButton.addEventListener("click", () => {
  copyClipboard().catch((error) => setStatus(error.message));
});

loadClipboard()
  .then(() => connectWebSocket())
  .catch((error) => setStatus(error.message));

