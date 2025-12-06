const MAX_CHARS = 50000;

function shouldIndex() {
  return ["http:", "https:"].includes(window.location.protocol);
}

function extractContent() {
  const text = document.body ? document.body.innerText : "";
  return {
    url: window.location.href,
    title: document.title || "",
    content: text.slice(0, MAX_CHARS),
  };
}

function send() {
  if (!shouldIndex()) return;
  const payload = extractContent();
  chrome.runtime.sendMessage({ type: "kv-index", payload }, (response) => {
    if (chrome.runtime.lastError) {
      console.debug("KV index send failed:", chrome.runtime.lastError.message);
      return;
    }
    if (!response?.ok) {
      console.debug("KV index server error:", response?.error);
    }
  });
}

// fire once per page load
setTimeout(send, 1500);

