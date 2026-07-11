import datetime
import json
import uuid
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()

# In-memory ring buffer of captured hits, newest first. No persistence and
# no outbound notification (unlike the Telegram-backed receiver this is
# adapted from) — everything just lands here for the /logs dashboard to poll.
LOGS: deque = deque(maxlen=500)


@app.api_route("/", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def http_receiver(request: Request):
    msg = request.query_params.get("msg")
    if not msg:
        msg = str(uuid.uuid4())

    headers = dict(request.headers)

    try:
        body = await request.json()
    except Exception:
        body = (await request.body()).decode("utf-8", errors="ignore")

    client_ip = request.headers.get("cf-connecting-ip") if request.headers.get("cf-connecting-ip") else (request.client.host if request.client else "unknown")

    data = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "client_ip": client_ip,
        "method": request.method,
        "url": str(request.url),
        "query_params": dict(request.query_params),
        "headers": headers,
        "body": body,
        "msg": msg,
    }

    LOGS.appendleft(data)

    return JSONResponse({"status": "logged", "msg": msg})


@app.get("/logs/data")
async def logs_data():
    return JSONResponse(list(LOGS))


@app.post("/logs/clear")
async def logs_clear():
    LOGS.clear()
    return JSONResponse({"status": "cleared"})


@app.get("/logs", response_class=HTMLResponse)
async def logs_ui():
    return DASHBOARD_HTML


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Attacker's Playground &mdash; Listener</title>
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: "Cascadia Code", "Fira Code", Consolas, monospace;
    background-color: #09090b;
    background-image:
      linear-gradient(rgba(52, 211, 153, 0.07) 1px, transparent 1px),
      linear-gradient(90deg, rgba(52, 211, 153, 0.07) 1px, transparent 1px);
    background-size: 44px 44px;
    color: #d4d4d8;
  }
  header {
    position: sticky;
    top: 0;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 20px;
    background: rgba(9, 9, 11, 0.9);
    backdrop-filter: blur(6px);
    border-bottom: 1px solid rgba(52, 211, 153, 0.3);
  }
  header h1 {
    margin: 0;
    font-size: 16px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #34d399;
  }
  header h1 span { color: #71717a; }
  .controls { display: flex; align-items: center; gap: 10px; font-size: 12px; }
  .badge {
    padding: 2px 8px;
    border-radius: 999px;
    border: 1px solid rgba(52, 211, 153, 0.4);
    color: #34d399;
  }
  button {
    cursor: pointer;
    font-family: inherit;
    font-size: 12px;
    padding: 6px 12px;
    border-radius: 6px;
    border: 1px solid rgba(52, 211, 153, 0.4);
    background: rgba(52, 211, 153, 0.08);
    color: #34d399;
    transition: background 0.15s ease;
  }
  button:hover { background: rgba(52, 211, 153, 0.2); }
  button.danger { border-color: rgba(239, 68, 68, 0.4); color: #f87171; }
  button.danger:hover { background: rgba(239, 68, 68, 0.15); }
  main { padding: 16px 20px 60px; max-width: 1100px; margin: 0 auto; }
  .empty { margin-top: 60px; text-align: center; color: #52525b; font-size: 13px; }
  .entry {
    border: 1px solid #27272a;
    border-left: 3px solid #34d399;
    border-radius: 8px;
    margin-bottom: 10px;
    background: rgba(24, 24, 27, 0.6);
    overflow: hidden;
  }
  .entry summary {
    cursor: pointer;
    list-style: none;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 12.5px;
  }
  .entry summary::-webkit-details-marker { display: none; }
  .method {
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    background: rgba(52, 211, 153, 0.15);
    color: #34d399;
    min-width: 58px;
    text-align: center;
  }
  .time { color: #71717a; }
  .ip { color: #a1a1aa; }
  .url { color: #e4e4e7; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .detail { padding: 0 14px 14px; border-top: 1px solid #27272a; }
  .field-head {
    margin: 12px 0 4px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .field-head h4 {
    margin: 0;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #52525b;
  }
  .copy-btn {
    padding: 2px 8px;
    font-size: 10.5px;
    border-radius: 4px;
  }
  .copy-btn.copied {
    border-color: rgba(52, 211, 153, 0.7);
    background: rgba(52, 211, 153, 0.25);
    color: #6ee7b7;
  }
  pre {
    margin: 0;
    padding: 10px;
    border-radius: 6px;
    background: #0c0c0e;
    border: 1px solid #27272a;
    font-size: 12px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
    color: #d4d4d8;
  }
</style>
</head>
<body>
<header>
  <h1>Attacker's Playground <span>/ listener logs</span></h1>
  <div class="controls">
    <span class="badge" id="count">0 hits</span>
    <button id="pauseBtn">Pause</button>
    <button id="clearBtn" class="danger">Clear</button>
  </div>
</header>
<main>
  <div id="empty" class="empty">No hits yet. Point a payload at this listener's root URL and watch it land here.</div>
  <div id="list"></div>
</main>
<script>
  let paused = false;
  const listEl = document.getElementById('list');
  const emptyEl = document.getElementById('empty');
  const countEl = document.getElementById('count');
  const pauseBtn = document.getElementById('pauseBtn');
  const clearBtn = document.getElementById('clearBtn');

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
  }

  // Re-rendering via innerHTML on every poll recreates the <details>
  // elements from scratch, which would otherwise snap any expanded entry
  // shut mid-read. Track which entry ids are open (via the non-bubbling
  // 'toggle' event, caught on the capture phase) and re-apply it on render.
  const openIds = new Set();
  listEl.addEventListener('toggle', (evt) => {
    const details = evt.target;
    if (!(details instanceof HTMLDetailsElement)) return;
    const id = details.dataset.id;
    if (!id) return;
    if (details.open) openIds.add(id);
    else openIds.delete(id);
  }, true);

  function field(label, value) {
    return `
      <div class="field-head">
        <h4>${esc(label)}</h4>
        <button type="button" class="copy-btn">Copy</button>
      </div>
      <pre>${esc(value)}</pre>
    `;
  }

  function render(entries) {
    countEl.textContent = entries.length + ' hit' + (entries.length === 1 ? '' : 's');
    emptyEl.style.display = entries.length ? 'none' : 'block';
    listEl.innerHTML = entries.map((e) => `
      <details class="entry" data-id="${esc(e.id)}" ${openIds.has(e.id) ? 'open' : ''}>
        <summary>
          <span class="method">${esc(e.method)}</span>
          <span class="time">${esc(e.timestamp)}</span>
          <span class="ip">${esc(e.client_ip)}</span>
          <span class="url">${esc(e.url)}</span>
        </summary>
        <div class="detail">
          ${field('Msg', e.msg)}
          ${field('Query Params', JSON.stringify(e.query_params, null, 2))}
          ${field('Headers', JSON.stringify(e.headers, null, 2))}
          ${field('Body', typeof e.body === 'string' ? e.body : JSON.stringify(e.body, null, 2))}
        </div>
      </details>
    `).join('');
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      return;
    } catch (err) {
      // Clipboard API needs a secure context (HTTPS or localhost); this
      // listener is often reached over plain HTTP on a LAN IP, so fall
      // back to the old textarea + execCommand trick.
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
    }
  }

  listEl.addEventListener('click', async (evt) => {
    const btn = evt.target.closest('.copy-btn');
    if (!btn) return;
    const pre = btn.closest('.field-head').nextElementSibling;
    await copyText(pre.textContent);
    btn.textContent = 'Copied!';
    btn.classList.add('copied');
    setTimeout(() => {
      btn.textContent = 'Copy';
      btn.classList.remove('copied');
    }, 1200);
  });

  async function refresh() {
    if (paused) return;
    try {
      const res = await fetch('/logs/data');
      const entries = await res.json();
      render(entries);
    } catch (err) {
      // listener temporarily unreachable, next tick will retry
    }
  }

  pauseBtn.addEventListener('click', () => {
    paused = !paused;
    pauseBtn.textContent = paused ? 'Resume' : 'Pause';
  });

  clearBtn.addEventListener('click', async () => {
    await fetch('/logs/clear', { method: 'POST' });
    refresh();
  });

  refresh();
  setInterval(refresh, 2000);
</script>
</body>
</html>
"""
