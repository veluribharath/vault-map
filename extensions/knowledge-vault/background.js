const DEFAULT_SERVER = "http://localhost:8000";

async function getServerUrl() {
  return new Promise((resolve) => {
    chrome.storage.sync.get({ serverUrl: DEFAULT_SERVER }, (result) => {
      resolve(result.serverUrl || DEFAULT_SERVER);
    });
  });
}

async function sendToServer(payload) {
  const serverUrl = await getServerUrl();
  const body = {
    type: "web",
    uri: payload.url,
    content: payload.content,
    metadata: {
      source: "web",
      uri: payload.url,
      title: payload.title || "",
      extra: { capturedAt: new Date().toISOString() },
    },
  };
  const res = await fetch(`${serverUrl}/add_document`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Server responded ${res.status}: ${text}`);
  }
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message?.type === "kv-index") {
    sendToServer(message.payload)
      .then(() => sendResponse({ ok: true }))
      .catch((err) => sendResponse({ ok: false, error: err.message }));
    return true; // async
  }
});

