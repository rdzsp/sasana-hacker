# SasanaHacker

An intentionally vulnerable web application for learning web security. Browse a
catalog of vulnerabilities grouped by category, read an explanation with a
real-world case illustration, then jump into a hands-on lab. Available in
English and Indonesian.

## Stack

- **Frontend**: React + TypeScript (Vite), Tailwind CSS, react-router-dom, react-i18next
- **Backend**: FastAPI + SQLAlchemy (SQLite)
- **SQL Injection labs**: two separate Flask + MySQL monoliths (`sqli-lab/`,
  `blind-sqli-lab/`), proxied under `/labs/sql-injection/` and
  `/labs/blind-sql-injection/` — deliberately a different stack from the rest
  of the app (see "Content" below)
- **Command Injection lab**: another standalone Flask monolith
  (`command-injection-lab/`), proxied under `/labs/command-injection/` — no
  database, isolated in its own container since it can execute arbitrary
  shell commands
- **SSRF lab**: another standalone Flask monolith (`ssrf-lab/`), proxied
  under `/labs/ssrf/`, plus a second internal-only container
  (`ssrf-metadata/`) that's never exposed to the host — see "Content" below
- **Attacker's Playground**: a standalone FastAPI listener (`listener/`), not
  part of the vulnerability catalog — a generic HTTP request catcher with a
  logs dashboard, published on its own host port instead of being proxied
  through nginx, reachable from a dedicated sidebar button — see "Content"
  below

## Running with Docker Compose

Production-style build: the frontend is compiled with `vite build` and served
as static, minified assets via nginx (which also proxies `/api` to the
backend); the backend runs `uvicorn` without `--reload`.

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000 (docs at http://localhost:8000/docs)
- Attacker's Playground listener: http://localhost:9000 (root `/` is the
  request catcher; dashboard at http://localhost:9000/logs)

Each lab's SQLite database is created fresh inside its container on startup
(not persisted via a volume), so restarting the containers resets every lab
back to its seeded state. The two SQL Injection labs' MySQL databases are
seeded the same way, via SQL scripts mounted into the `mysql` and
`mysql-blind` containers' `/docker-entrypoint-initdb.d/`.

For active development with hot-reload, run the frontend/backend directly on
your host instead (see below) rather than through Docker.

## Running locally without Docker

Backend:

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Attacker's Playground listener (optional, standalone — zero-setup like the
backend, no database):

```bash
cd listener
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
uvicorn app:app --reload --port 9000
```

The sidebar's "Attacker's Playground" button always opens
`http://<host>:9000/logs`, so running it on port 9000 keeps that link working
whether it's this local process or the Docker container underneath it.

SQL Injection labs (unlike every other lab, these two are **not**
zero-setup — each needs a real MySQL server, not SQLite):

```bash
cd sqli-lab   # or blind-sqli-lab
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
# point at any MySQL instance seeded with db/init.sql, e.g. a one-off container
# (substitute risetama/5001 for advokatama/5002 when doing blind-sqli-lab):
#   docker run --rm -p 3306:3306 -e MYSQL_ROOT_PASSWORD=risetama \
#     -e MYSQL_DATABASE=risetama -e MYSQL_USER=risetama -e MYSQL_PASSWORD=risetama \
#     -v "$(pwd)/db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" mysql:8.4
MYSQL_HOST=localhost PORT=5001 python app.py
```

The frontend's Vite dev proxy already forwards `/labs/sql-injection` to
`http://localhost:5001` and `/labs/blind-sql-injection` to
`http://localhost:5002` (see `frontend/vite.config.ts`), so both are reachable
through `http://localhost:5173` either way.

Command Injection lab (no database needed — but it does need the `ping`
binary on your PATH, which is present by default on Windows/macOS/Linux):

```bash
cd command-injection-lab
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
PORT=5003 python app.py
```

The Vite dev proxy forwards `/labs/command-injection` to
`http://localhost:5003`, reachable at `http://localhost:5173` either way.

SSRF lab (`ssrf-lab` binds ports 80/8000/8080 on its own loopback in
addition to its main port — run it directly on your host only if those
ports are free, otherwise Docker Compose is the easier path for this one):

```bash
cd ssrf-lab
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
PORT=5004 python app.py
```

The Vite dev proxy forwards `/labs/ssrf` to `http://localhost:5004`. Note
that without Docker Compose there's no `ssrf-metadata` container to reach —
that half of the lab (the internal "cloud metadata" target) only works when
running through `docker compose up --build`.

## Content

- **Client Side**
  - HTML Injection — fake telecom site "Teklom" (`/labs/html-injection/teklom`), vulnerable news search, strict CSP
  - Open Redirect — fake social app "Twider" (`/labs/open-redirect/twider`), login `?next=` redirect
  - Reflected XSS — fake social app "Binzet" (`/labs/reflected-xss/binzet`), cookie session, no CSP
  - Stored XSS — Pinterest-style "Pirentest" (`/labs/stored-xss/pirentest`), vulnerable comment thread
  - DOM XSS — travel app "Travekola" (`/labs/dom-xss/travekola`), no backend, reads `location.hash`
  - Blind XSS — helpdesk "Tiketin" (`/labs/blind-xss/tiketin`), customer view escaped, admin view unsanitized
  - CSP Playground — fake company "MyRebuplik" (`/labs/csp-playground/myrebuplik`), configurable CSP via a floating settings widget
  - CSRF — two labs demonstrating different flavors of the same bug:
    - X-style social app "Xosial" (`/labs/csrf/xosial`) — profile update endpoint with no anti-CSRF token and a SameSite=None session cookie
    - dating app "Jodohin" (`/labs/csrf/jodohin`) — a profile-visibility toggle wrongly implemented as a `GET` request; its session cookie *is* SameSite=Lax (the setting usually recommended as a CSRF mitigation), but Lax still allows the cookie on a top-level GET navigation, so a plain link or `window.location` redirect is enough. The victim account starts with a private profile, and a "look up a profile" feature lets the attacker account prove the impact directly: the lookup 404s before the CSRF payload fires and returns the victim's profile right after
- **Injection Attacks**
  - SQL Injection — research/consulting firm "Risetama" (`/labs/sql-injection/risetama`), a Flask + MySQL server-rendered monolith (not the React/FastAPI stack the rest of this repo uses), vulnerable publication detail lookup at `/publications/<id>` that reflects full query output and raw DB errors
  - Blind SQL Injection — law firm "Advokatama" (`/labs/blind-sql-injection/advokatama`), same shape of app and the same vulnerable `/publications/<id>` lookup, but no error or extra data is ever shown — only a found/not-found signal (or response timing), forcing boolean- and time-based technique
  - Server-Side Template Injection (SSTI) — X-style social app "Eksis" (`/labs/ssti/eksis`), same shape as the Xosial CSRF lab but this time the profile-update endpoint *is* protected by a real anti-CSRF token; the actual bug is the sidebar's "Welcome back, {full_name}" greeting, which compiles the user's own `full_name` into a Jinja2 template source server-side (`/sidebar-greeting`) — fixing CSRF doesn't touch this at all, since the attacker just sets the payload on their own account
  - Command Injection — ISP "Konekta" (`/labs/command-injection/konekta`), a Flask monolith with a public network-diagnostics tool at `/diagnostics?host=<host>` that shells out to `ping` via `subprocess.run(..., shell=True)` with the host concatenated straight into the command string
  - Server-Side Request Forgery (SSRF) — workflow automation SaaS "Alurin" (`/labs/ssrf/alurin`), a webhook tester at `/integrations?url=<url>` that fetches the given URL server-side with no allowlist. Two internal targets: this container's own loopback-only services on ports 80/8000/8080 (`internal_services.py`, never exposed to the host), and a separate `ssrf-metadata` container reachable only by Docker network hostname, mimicking a cloud instance-metadata endpoint (ties back to the 2019 Capital One breach cited in the catalog entry)
- **Attacker's Playground** — a generic HTTP request catcher (`listener/`), separate from the vulnerability catalog above. Its root `/` accepts any method and logs the full request (headers, query params, body) to an in-memory ring buffer; `/logs` serves a dashboard that polls and renders those hits live, with per-field copy buttons. Useful as a blind-exfiltration or SSRF-callback target while working through the other labs. Reachable via the green "Attacker's Playground" button in the sidebar, which opens `/logs` in a new tab on its own port (9000) rather than being proxied through nginx like everything else

Sidebar categories and lab wiring live in `frontend/src/data/vulnerabilities.ts` —
add a new entry there (plus i18n copy in `frontend/src/i18n/locales/*/vulns.json`)
to introduce a new topic or lab. A category can list more than one lab for the
same topic via the `extraLabs` field (see the CSRF entry), which renders as
extra "Go to the &lt;name&gt; lab" buttons alongside the primary one. The
Attacker's Playground button is wired separately in
`frontend/src/components/Sidebar.tsx`, since it isn't tied to any single
vulnerability category.
