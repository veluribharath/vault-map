const serverInput = document.getElementById("serverUrl");
const statusEl = document.getElementById("status");
const DEFAULT_SERVER = "http://localhost:8000";

function load() {
  chrome.storage.sync.get({ serverUrl: DEFAULT_SERVER }, (data) => {
    serverInput.value = data.serverUrl || DEFAULT_SERVER;
  });
}

function save() {
  const serverUrl = serverInput.value || DEFAULT_SERVER;
  chrome.storage.sync.set({ serverUrl }, () => {
    statusEl.textContent = "Saved.";
    setTimeout(() => (statusEl.textContent = ""), 1500);
  });
}

document.getElementById("saveBtn").addEventListener("click", save);
load();

