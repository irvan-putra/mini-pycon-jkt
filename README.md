# Mini PyCon Jakarta

A bilingual Pelican site for a call for speakers. The current draft shows **Lightning Talk** (7 minutes), **Short Talk** (15 minutes), and **Regular Talk** (30 minutes) in both languages. Confirm those durations and the submission deadline before launch. The private planning copy uses 2027 as a working edition. The program, attendee registration, and incident mailbox are not live.

## Use the Git repository

The downloadable ZIP includes a ready-to-view copy plus a Git bundle. Use the bundle to preserve the actual submodule pointer. From inside the extracted folder, run the following commands.

```sh
git clone mini-pycon-jakarta.bundle ../jakarta-site
cd ../jakarta-site
git submodule update --init --depth 1 pretalx
git submodule status
```

The last two commands use GitHub. The gitlink at `pretalx/` points to [pretalx](https://github.com/pretalx/pretalx) v2026.2.1 at `454da44223dcb2ff1a366bb9dfc58b81ba972a24`. The repository is separately licensed under AGPLv3, as detailed in its LICENSE file. No third-party source or Git history is needed to build the Pelican website.

If working from a Git remote where the parent repository has already been pushed, use `git clone --recurse-submodules` with that remote. To update pretalx, review an upstream release and its migration notes, check out the chosen tag inside the submodule, and commit the resulting gitlink change in the parent.

## Build and preview

The project uses [uv](https://docs.astral.sh/uv/) for local dependency management and build commands. Dependencies and the Python version constraint live in `pyproject.toml`; `uv.lock` pins the resolved packages. Use Python 3.11 or later. The project was tested with Python 3.12 and Pelican 4.12.0.

```sh
git clone https://github.com/pyconid/mini-pycon-jkt.git
cd mini-pycon-jkt
uv sync --frozen
make build
```

`uv sync --frozen` creates `.venv` and installs the locked dependencies. Make targets run Python through `uv run --frozen` by default, so you do not need to activate `.venv`. `make build` renders `content/pages` into `dist/` with `pelicanconf.py` and replaces the previous output. Open `dist/index.html` or `dist/id.html` directly in a browser.

To build and validate in one step, run `make check`. It runs the same build, then `scripts/check.py` checks the generated pages, language pairs, links, dialogs, assets and talk formats. `make release-check` adds the editorial launch checklist.

To preview over HTTP, run `make serve` to build, check and serve the site at [http://127.0.0.1:8000/](http://127.0.0.1:8000/). To serve the existing output without rebuilding, run:

```sh
python3 -m http.server 8000 --directory dist --bind 127.0.0.1
```

Without Make, run:

```sh
uv run --frozen python -m pelican content -s pelicanconf.py --delete-output-directory
uv run --frozen python scripts/check.py
```

To use pip instead of uv, install `requirements.txt` and pass `PYTHON=python` to Make:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make check PYTHON=python
```

`requirements.txt` mirrors the runtime dependencies for pip-based setups, the container build, and GitHub Actions.
Keep edits in the source tree, not in `dist/`.

## Connect the call for speakers to pretalx

1. Provision pretalx as a separate service using its [installation guide](https://docs.pretalx.org/administrator/installation/). Its runtime, database, email settings and secrets belong outside this static website.
2. In the pretalx organizer interface, create the event, set the time zone to Asia/Jakarta and configure the [call for proposals](https://docs.pretalx.org/user/cfp/). Create exactly **Lightning Talk**, **Short Talk**, and **Regular Talk** as session types. Confirm durations, opening and closing times, and the languages you accept. If the confirmed durations differ from the draft cards, update both `data/en.yml` and `data/id.yml`. Match the title, abstract, audience, outline and biography fields to your review process.
3. Copy the public event CfP address into `cfp_url` in `data/event.yml`. Alternatively supply `PRETALX_CFP_URL` to the build. The variable overrides the file. Use the public HTTPS link without tokens. Do not put administration links, private review links or credentials in the build.
4. Set `cfp_deadline` in both languages when confirmed. Rebuild the site with `make check` and check the link as a signed-out visitor. Remove the link after closing submissions and update the status copy.

With no URL, visitors can download a draft text file locally. Nothing is submitted. With a URL, the header and Call for Speakers section link to the public submission page; visitor-facing copy calls it the proposal submission page and does not name pretalx. Speakers copy their saved text into that page and submit it there. The static site never collects proposal data. The Git submodule pins the upstream source and does not deploy or configure an event by itself.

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

## GitHub Actions and Vercel

The workflow in `.github/workflows/vercel.yml` builds the English and Indonesian site with Python 3.12, runs `make check`, and checks the JavaScript syntax. Each successful build saves the contents of `dist/` as the **mini-pycon-jakarta** artifact for seven days. The build works without Vercel credentials and skips the pretalx submodule.

| Trigger | Result |
|---|---|
| Pull request or branch push | Build and test. Pull requests never deploy. |
| Push to `main` with the repository variable `VERCEL_AUTO_PREVIEW=true` | Build, test and deploy a preview. |
| Manual run with `preview` | Deploy the selected branch to a Vercel preview URL. |
| Manual run with `production` | Deploy to production from `main` only. |

### Set up the first deployment

1. Push the Git repository from the bundle to GitHub, including the hidden `.github/` directory. Keep the repository private while it contains unpublished planning material. Use `main` as the default branch.
2. Create or choose a Vercel project for the static site. This workflow uses the [Vercel Build Output API](https://vercel.com/docs/build-output-api/primitives) and requires no server-side Python runtime. The included `vercel.json` disables automatic Git deployments to avoid a second build or an unintended production release. Confirm [Deployment Protection](https://vercel.com/docs/deployment-protection) before sharing any draft preview.
3. In GitHub **Settings → Environments**, create `preview` and `production`. Limit production to `main` and preview to branches maintained by trusted collaborators. For each environment, add the three secrets below. Use a distinct project-scoped token per environment. See [Vercel's external pipeline guide](https://vercel.com/docs/git/external-pipelines).
4. In **Actions → Pelican and Vercel → Run workflow**, select `main` and `preview`. Open the deployment link in the run summary. For automatic previews on `main`, set the optional Actions repository variable `VERCEL_AUTO_PREVIEW` to `true`.
5. When ready, review the launch checklist and select `production` in a manual run. This can put the site on a public domain. The `draft` flag controls page labels and search indexing only. The separate `make release-check` editorial checklist is optional.

| GitHub environment secret | Value |
|---|---|
| `VERCEL_TOKEN` | A [Vercel access token](https://vercel.com/account/tokens) for the target project |
| `VERCEL_ORG_ID` | The owning team or account ID, also recorded as `orgId` after running `vercel link` locally |
| `VERCEL_PROJECT_ID` | The project ID from Vercel project settings or `projectId` in the local link file |

The optional Actions repository variable `PRETALX_CFP_URL` overrides the public speaker submission link. Leave it unset to use `data/event.yml`. The deployment job downloads the checked artifact from the same run into `.vercel/output/static/`. It uploads the static site with `vercel deploy --prebuilt`. Only the publish step receives Vercel credentials. The repository, draft program data, Python environment and pretalx application stay out of the deployment.

## Alternative hosting

Serve only dist. Pelican's relative links support hosting in a subdirectory with a trailing slash. Tekton can build the site with `make check` in Python, then package dist in an Nginx image. The Dockerfile also builds from source and accepts the optional public PRETALX_CFP_URL build argument. The runtime serves static files on port 8080. The pretalx directory is excluded from the container build context.

```sh
docker build -t mini-pycon-jakarta:preview .
docker run --rm -p 127.0.0.1:8080:8080 mini-pycon-jakarta:preview
```

Plus Jakarta Sans includes its SIL Open Font License in theme/static/fonts. The AI-generated illustration in `theme/static/sanca-monas.png` shows a sanca batik (reticulated python) with Monas. The Betawi-inspired palette uses green and yellow with pink accents, drawing on [Jakarta’s city colors](https://www.jakarta.go.id/informasi-kolaborasi). The trim below the illustration echoes the gigi balang ornament. Edit the palette in `theme/static/site.css` and match the colors in `mark.svg` and `gigi-balang.svg` when changing the theme.
