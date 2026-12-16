# First Chair v0.14 — Hosted private preview

## Scope
This package contains two modes: `launch.py` preserves the existing local application; `hosted:application` is a separate WSGI entrypoint designed for a small, password-gated, noncommercial preview behind Render HTTPS. Do not publish the local Python HTTP server. Automated COtrip, resort and route feeds are intentionally disabled on the hosted entrypoint pending provider access approval. Official links, destination weather, pass preferences, weather scores, and the local-device logbook remain available. No fabricated live data. Public launch remains blocked pending source rights, production testing and a name check. Do not use it to determine road safety.

## A. Create a private source repository
1. Extract `First_Chair_v14.zip`. Keep v0.13 on your Mac as a backup.
2. Sign into https://github.com/ and open https://github.com/new.
3. Set repository name `first-chair`, visibility Private. Create the repository. No paid plan required. You can initialize with a README if desired.
4. Click Add file > Upload files (or the upload existing files link for a new repo). Open the extracted First_Chair_v14 folder and upload its **contents**, not the ZIP or the enclosing folder. The repository root must contain `hosted.py`, `requirements.txt`, `index.html`, all the `.js`, `.css`, `.jpg` and Python modules, `resort_points.json`, `manifest.webmanifest` and `icon.svg`. Commit changes. Do not upload any password or API key. The package contains no credentials. If GitHub doesn't display the dotfile .gitignore that's fine.

## B. Create a web service on Render
1. Sign into https://dashboard.render.com/ using GitHub, grant access only to the new repository where possible.
2. New > Web Service. Connect the private `first-chair` repository. This is a **Web Service** (not Static Site and not Render's private-network service).
3. Name: `first-chair` or an available variation. Runtime: Python. Branch: main (or your repository's default branch). Root directory: leave blank if files are at the root. Instance type: Free. Region: Oregon or another available region.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn hosted:application --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60`
6. Add environment variable `BETA_PASSWORD` with a unique randomly generated password at least 16 characters long. Save it in your password manager, never in GitHub or chat. Username is `firstchair`. Render normally sets RENDER_EXTERNAL_HOSTNAME automatically; if not, add `ALLOWED_HOSTS` with just the assigned hostname (no https:// or trailing slash).
7. Set health check path `/api/health` if available in Advanced settings. This endpoint only verifies the application process, not data availability. Keep one instance and one worker; limits and caching are in-memory.
8. Deploy and open the assigned HTTPS onrender.com URL when Render says the service is live. Enter the username and your password in the browser's authentication dialog. Do not share until completing the checks below. Do not use the HTTP URL with credentials.

## C. Verify before inviting friends
- Open the URL in a private browser tab: should ask for credentials. Wrong credentials should fail. `/api/health` is deliberately public and reveals only version and process status.
- Complete onboarding. Verify forecast data, date selection, pass filters, logbook persistence after reload, and iPhone Safari behavior. Hosted preferences and logbook are separate from localhost; they are not automatically migrated or synchronized.
- Check that Roads links to COtrip, Plan shows destination forecasts and the route feature is paused, and resort panels link to official reports. No automated road or resort data is represented as connected.
- Confirm forecasts match the source broadly and carry retrieval timestamps; weather is model data at approximate ski-area points. Observe provider failures, stale data, and cold starts. Open-Meteo free service is for noncommercial use only; verify usage and attribution, and do not use it for commercial activity. Do not enable ads/payments or promote broadly under the free API terms.
- Try an iPhone home-screen shortcut in Safari (Share > Add to Home Screen); authentication behavior may differ. The included manifest is not a guarantee of installability; no service worker or offline road forecasts.
- Retain v0.13 locally for its full experimental planner. When hosting is proven, request approved CDOT access (https://manage-api.cotrip.org/), find appropriate routing access and confirm resort permissions. Implement and test production adapters rather than exposing local demo feeds. Do not remove safety and source notices.

## Costs and operations
Render offers a free tier with idle sleep, a monthly workspace allowance and service limitations. Cold starts can take a minute or more; check current terms and dashboard before deployment. No paid custom domain required. Do not select paid services or add a payment method unless you explicitly choose to. The application enforces approximate shared in-memory weather/request budgets and bounded worker concurrency, but limits reset when the process restarts and are not a durable billing quota or a full abuse-prevention service. Password sharing is limited to invited testers; rotate if leaked. Managed HTTPS and the browser password gate are sufficient for a small preview, not a completed production security audit. Provider access, hosting and end-to-end live tests remain unverified. The host/provider process forecast requests; personal preferences and logbook entries remain in browser storage. No account or central profile database.

References: https://render.com/docs/deploy-flask ; https://render.com/docs/web-services ; https://render.com/docs/free ; https://open-meteo.com/en/terms ; https://open-meteo.com/en/pricing ; https://data.colorado.gov/Transportation/CDOT-Real-Time-Data-Feed-XML-/j3ch-zsvz/about_data .

## Developer validation
`python3 -m unittest -v test_hosted test_weather_cache test_reports test_drive` passed 30 tests with simulated upstream responses. Inline and external JavaScript syntax checks passed. No live deployment, Gunicorn runtime, hosted browser/CSP, actual network provider behavior or iOS authentication has been verified in this environment. Continue with the launch checklist after the hosted smoke test.
