# Mini PyCon Jakarta

Static bilingual website (English and Bahasa Indonesia) for **Mini PyCon Jakarta**, built with [Pelican](https://getpelican.com/), structured YAML data, and Markdown—requiring no backend or database. It features a custom Betawi-inspired theme, Call for Speakers guidance with an offline local proposal drafter, Code of Conduct pages, automated HTML/asset validation, and static deployment via GitHub Pages (GitHub Actions) or Docker.

> **Current status (draft):** Working edition `2027` in Call for Speakers mode, showing **Lightning Talk** (7 minutes), **Short Talk** (15 minutes), and **Regular Talk** (30 minutes) in both languages. Talk durations, submission deadline, program, attendee registration, and incident mailbox are not yet live and should be confirmed before launch.

## Run the application

The project uses [uv](https://docs.astral.sh/uv/) for local dependency management and build commands. Dependencies and the Python version constraint live in `pyproject.toml`; `uv.lock` pins the resolved packages. Use Python 3.11 or later (tested with Python 3.12 and Pelican 4.12.0).

```sh
uv sync --frozen
make serve
```

Then open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) (English) or [http://127.0.0.1:8000/id.html](http://127.0.0.1:8000/id.html) (Indonesian).

- `uv sync --frozen` creates `.venv` and installs the locked dependencies. Make targets run Python through `uv run --frozen` by default, so you do not need to activate `.venv`.
- `make build` renders `content/pages` into `dist/` with `pelicanconf.py` and replaces the previous output (you can also open `dist/index.html` or `dist/id.html` directly).
- `make check` builds and runs `scripts/check.py` to validate generated pages, language pairs, links, dialogs, assets, and talk formats. `make release-check` adds the editorial launch checklist.
- `make serve` builds, checks, and serves `dist/` at `http://127.0.0.1:8000/`.

To serve the existing `dist/` output without rebuilding:

```sh
python3 -m http.server 8000 --directory dist --bind 127.0.0.1
```

Without Make:

```sh
uv run --frozen python -m pelican content -s pelicanconf.py --delete-output-directory
uv run --frozen python scripts/check.py
uv run --frozen python -m http.server 8000 --directory dist --bind 127.0.0.1
```

To use pip instead of uv, install `requirements.txt` and pass `PYTHON=python` to Make:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make serve PYTHON=python
```

`requirements.txt` mirrors the runtime dependencies for pip-based setups, the container build, and GitHub Actions. Keep edits in the source tree, not in `dist/`.

## Connect Penpot with MCP

To inspect or edit the site's Penpot designs through an AI agent via the [Penpot MCP](https://github.com/penpot/penpot-mcp) server:

1. Start the Penpot MCP server and plugin locally. By default, the plugin UI runs at `http://localhost:4400/` and the Streamable HTTP MCP endpoint runs at `http://localhost:4401/mcp`.
2. Register the Penpot MCP server in your client:

**Codex** — add to `~/.codex/config.toml` or `.codex/config.toml` in a trusted project:

```toml
[mcp_servers.penpot]
url = "http://localhost:4401/mcp"
```

Check the connection with `codex mcp list` or `/mcp` inside Codex. The ChatGPT desktop app, Codex CLI, and IDE extension share this configuration.

**OpenCode** — add to `opencode.jsonc` in the project root or `~/.config/opencode/opencode.jsonc`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "penpot": {
        "type": "remote",
        "url": "http://localhost:4401/mcp"
      }
    }
  }
}
```

Alternatively, run `opencode mcp add penpot --url http://localhost:4401/mcp`, then check it with `opencode mcp list` or `/mcps`. In OpenCode V2, server names live under `mcp.servers`.

**DSH** — create a local overlay, for example `penpot-mcp.cordis.yml`:

```yaml
- insert:
    - id: penpot-mcp
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: penpot
        transport: streamable-http
        url: http://localhost:4401/mcp
        failOnStartupError: true
```

Start DSH with the overlay:

```sh
dsh web --patch "$PWD/penpot-mcp.cordis.yml"
```

Use `dsh tui --patch "$PWD/penpot-mcp.cordis.yml"` for the TUI profile. To keep the server enabled across runs, merge the `insert` entry into `~/.dsh/profiles/<profile>/cordis.patch.yml` instead of passing `--patch`. DSH exposes the tools as `mcp__penpot__*`.

**Antigravity and other `mcpServers` clients** — add to `~/.gemini/config/mcp_config.json`:

```json
{
  "mcpServers": {
    "penpot": {
      "url": "http://localhost:4401/mcp"
    }
  }
}
```

3. Open your Penpot file in the browser, open **Plugins → Penpot MCP Plugin** (if not installed yet, load it from `http://localhost:4400/manifest.json`), and click **Connect MCP Server**.
4. Restart or reload your agent session so the `penpot` MCP tools (`high_level_overview`, `execute_code`, `export_shape`, `import_image`, `penpot_api_info`) are discovered. Keep the Penpot browser tab open with the plugin connected while working.

## Use the Git repository

Clone the repository directly from GitHub:

```sh
git clone https://github.com/pyconid/mini-pycon-jkt.git
cd mini-pycon-jkt
```

Or restore from the bundled archive (`mini-pycon-jakarta.bundle`):

```sh
git clone mini-pycon-jakarta.bundle ../jakarta-site
cd ../jakarta-site
```

## Connect the call for speakers

1. Host or configure your external proposal submission form separately. Its runtime, database, email settings, and secrets belong outside this static website.
2. Confirm the session types (**Lightning Talk**, **Short Talk**, and **Regular Talk**), durations, opening and closing times, and accepted languages. If the confirmed durations differ from the draft cards, update both `data/en.yml` and `data/id.yml`.
3. Copy the public submission URL into `cfp_url` in `data/event.yml`, or supply `CFP_URL` to the build (the environment variable overrides the file). Use a public HTTPS link without query tokens, fragments, or credentials.
4. Set `cfp_deadline` in both languages when confirmed. Rebuild the site with `make check` and check the link as a signed-out visitor. Remove the link after closing submissions and update the status copy.

With no URL, visitors can download a draft text file locally. Nothing is submitted. With a URL, the header and Call for Speakers section link to the public submission page. Speakers copy their saved text into that page and submit it there. The static site never collects proposal data.

## Edit the website

| Path | Purpose |
|---|---|
| data/event.yml | City, dates, venue, links, contacts, confirmed sponsors and speakers |
| data/en.yml and data/id.yml | Interface, talk formats, durations and descriptions, speaker guidance, and FAQ |
| content/pages | English and Indonesian introductions and Code of Conduct |
| data/program.yml | Unpublished single-track example for later use |
| theme/templates | Pelican templates for the homepage, policy, navigation and icons |
| theme/static | Plus Jakarta Sans, mascot, styles and scripts |

The `show_program: false` setting removes the agenda from the generated HTML. The source example is private planning material. Before setting it to true, replace the sample agenda, update the homepage invitation and FAQ, and add confirmed speaker profiles. Set `registration_url` only when attendance registration is available. This setting is separate from the speaker call. The sponsor band below the call for speakers shows the support message until `sponsors` contains confirmed entries.

## Before launch

- Confirm event branding, including permission for a new [PyCon name](https://www.python.org/psf/trademarks/pycon/). The name_approved field is a record of your confirmation and does not request approval.
- Review event details, talk durations, and translations. Confirm an organizer, a monitored reporting channel, alternative contact, and on-site arrangements. The two draft policies credit the [PyCon ID 2026 Code of Conduct](https://2026.pycon.id/code-of-conduct) and carry its CC BY 3.0 license. No third-party response team has been assigned.
- Review the draft labels and set draft to false when ready. Noindex alone does not restrict access. Run `make release-check` to check for missing fields. This optional editorial checklist does not guarantee grant eligibility.
- For the [PSF conference grant](https://www.python.org/psf/grants/), prepare an attendance estimate, an itemized budget, sponsor information, any previous reports, a public call for proposals or schedule, a registration page, and a published incident-reporting route.

## GitHub Actions and GitHub Pages

The workflow in `.github/workflows/pages.yml` builds the English and Indonesian site with Python 3.12, runs `make check`, and checks the JavaScript syntax. Each successful build saves the contents of `dist/` as the **mini-pycon-jakarta** artifact for seven days.

| Trigger | Result |
|---|---|
| Pull request, non-`main` branch push, or manual run on another branch | Build and test only. Never deploys. |
| Push to `main` | Build, test, and deploy `dist/` to GitHub Pages. |
| Manual run (`workflow_dispatch`) on `main` | Build, test, and deploy `dist/` to GitHub Pages. |

### Set up the first deployment

1. Push the repository to GitHub, including `.github/workflows/pages.yml`, with `main` as the default branch. Note that GitHub Pages on a **private** repository requires a paid GitHub plan, and published Pages sites are publicly accessible unless access control is configured on GitHub Enterprise Cloud.
2. In GitHub **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**.
3. Push to `main` or run **Actions → Pelican and GitHub Pages → Run workflow** on `main`. Once complete, the live site URL appears in the workflow run under the `github-pages` environment. Every push to `main` publishes automatically, even while `draft: true` (the `draft` flag controls page labels and `noindex,nofollow` only, not access control; `make release-check` is optional).
4. *(Optional)* To use a custom domain, add your DNS records and configure the domain with **Enforce HTTPS** in **Settings → Pages**. Because all page and asset links are relative, the site works both under a repository subpath (for example, `https://pyconid.github.io/mini-pycon-jkt/`) and on a custom domain.
5. *(Optional)* Set the Actions repository variable `CFP_URL` to override `cfp_url` in `data/event.yml` (see [Connect the call for speakers](#connect-the-call-for-speakers)). Leave it unset to use `data/event.yml`.

Only the checked `dist/` output is uploaded to the Pages artifact and deployed by the `deploy` job, which is the only job granted `pages: write` and `id-token: write`. Deployments target the `github-pages` environment and run sequentially (`cancel-in-progress: false`). The repository source, unpublished program data, and Python environment stay out of the deployment.

## Alternative hosting

Serve only dist. Pelican's relative links support hosting in a subdirectory with a trailing slash. Tekton can build the site with `make check` in Python, then package dist in an Nginx image. The Dockerfile also builds from source and accepts the optional public `CFP_URL` build argument. The runtime serves static files on port 8080.

```sh
docker build -t mini-pycon-jakarta:preview .
docker run --rm -p 127.0.0.1:8080:8080 mini-pycon-jakarta:preview
```

Plus Jakarta Sans includes its SIL Open Font License in theme/static/fonts. The AI-generated illustration in `theme/static/sanca-monas.png` shows a sanca batik (reticulated python) with Monas. The Betawi-inspired palette uses green and yellow with pink accents, drawing on [Jakarta’s city colors](https://www.jakarta.go.id/informasi-kolaborasi). The trim below the illustration echoes the gigi balang ornament. Edit the palette in `theme/static/site.css` and match the colors in `mark.svg` and `gigi-balang.svg` when changing the theme.
