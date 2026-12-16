# First Chair v0.5.1 — Welcome experience

Open `First_Chair_v0.5.1.html` (standalone download) or `index.html` in this source folder. First-time users see the new photo-led Make it yours screen, with starting city, multi-select pass cards, optional pass tier, ski ability and favorite mountain. Returning users open Home; Preferences allows editing and resetting personalization (saved trips and logs are retained). Vehicle questions and vehicle-specific assessments have been removed. Road reporting is universal.

The approved concept's sunrise skier photo was cropped to create `welcome.jpg`. Existing illustrative alpine photographs were reused for skill cards; these are decorative, not actual terrain or weather information. The catalog is preliminary, and pass/terrain eligibility is not verified. Preferences are saved locally; favorite mountain and starting city seed the dashboard and unsaved trip. Existing saved trips are retained.

## Live weather — unresolved
Open-Meteo point forecasts and diagnostics are unchanged from v0.4. No live request was verified. To test: extract this ZIP, open Terminal in the extracted folder, run `python3 launch.py` (Windows: `py launch.py`), and keep the terminal open while using http://127.0.0.1:8765/. The local-only proxy avoids browser cross-origin problems, but does not solve provider outages or network restrictions. If the weather fails, open Weather connection details and capture the exact error. No fake forecasts are shown. Local storage is origin-specific, so the standalone file and local server may have different saved preferences.

Official road reports are linked, not integrated; future road forecasting remains unimplemented. Free Open-Meteo usage is subject to its non-commercial terms: https://open-meteo.com/. Verify terms before public launch.

## Validation
Both scripts passed Node syntax checks and static DOM ID reference checks. Browser interaction and layout tests were blocked by the development environment; user testing is required. No actual weather forecast or road data has been verified.

## v0.5.1 onboarding fix
Explicit click and keyboard form submission handler, inline starting-city validation, visible errors and dashboard navigation independent of weather success.

## Local connection test package
See START_HERE.txt. The weather test link now uses the same local proxy as the application when running on localhost.

## v0.6 — Resort and pass intelligence (2026-12-15)
- Run the same local launcher using the new folder; see START_HERE.txt. No need to reinstall Python or certificates.
- Seasonal pass rules live in `passes.js`. The UI exposes specific common Epic, Ikon, Indy, Power and Colorado Ski Country products, Mountain Collective, and self-reported regional/individual pass mountains. Unspecified and unsupported tiers are explicitly conditional. One tier per pass family is supported; multiple families can be selected. No remaining-days or reservation verification. CSCUSA discounts are not included access.
- 33 catalog entries, including new Chapman Hill, Lee's Ski Hill and Hoedown Hill. Hesperus and Hoedown are retained for browsing but excluded from active candidate lists and forecast requests. Approximate forecast points (including the new locations) need a separate coordinate audit. No claim of exhaustive private/Nordic/backcountry coverage. Official opening status is not live.
- Home defaults to My mountains; All mountains remains available. Conditions supports a ski date for access rules while weather remains explicitly tomorrow's forecast. Planner displays date-specific access. No complete Ski Day Score or road-risk calculation yet.
- No changes to the local Python proxy, weather request parameters, storage key or URL. Existing settings/logbook should migrate if the same browser and origin are used; exact tiers can be added through Edit preferences. Keep the old folder as a rollback.
- Verified via Chromium DOM interaction tests with mocked weather and storage, including tier selection, saved preferences, 31 forecast results, 33 catalog entries, blackout filters and all-area browsing. The real localhost navigation is blocked in the development environment; live API requests and actual browser persistence need verification on the user's Mac.

### Seasonal source references (reviewed 2026-12-15)
- Epic Colorado: https://www.epicpass.com/regions/us/rockies/colorado.aspx
- Epic peak restrictions: https://www.epicpass.com/info/peak-restricted-dates.aspx
- Epic products: https://www.epicpass.com/pass%20results/passes.aspx
- Ikon comparison: https://www.ikonpass.com/en/compare-passes
- Ikon Base: https://www.ikonpass.com/shop-passes/ikon-base-pass
- Indy Colorado: https://www.indyskipass.com/this-is-indy/news/the-case-for-planning-a-colorado-road-trip-with-your-indy-pass
- Indy restrictions: https://www.indyskipass.com/blackout-dates-reservations
- Mountain Collective: https://mountaincollective.com/resort/aspen-snowmass/
- Power: https://www.purgatory.ski/mountain/season-passes/
- CSCUSA: https://www.coloradoski.com/all-product-faqs/
- Gems: https://www.coloradoski.com/store-terms-conditions-gems-card/
- Passport: https://www.coloradoski.com/store-terms-conditions-ski-passport/
- Chapman Hill: https://www.durangoco.gov/544/Ski-Area
- Lee's Ski Hill: https://www.visitouray.com/winter
- Hesperus: https://www.ski-hesperus.com/hesperus-operations-update/
- Hoedown change of operations: https://deeparrival.com/news/hoedown-hill-no-skiing-2026-27-windsor-colorado/

Refresh rules each season and verify unusual/discounted products directly. This is an advisory planning feature, not a guarantee of admission.

## v0.7 pilot
Copper Mountain's published plain-text snow report is requested through a fixed local endpoint, parsed into numeric measurements, and cached for 15 minutes. The browser shows publication and retrieval timestamps. Direct snow and terrain links for selected other resorts; no automated lift counts. Weather and passes unchanged. Live request on the user's Mac remains to be tested. Source: https://api.coppercolorado.com/api/v1/dor/agent-friendly/snow-reports and https://www.coppercolorado.com/the-mountain/trail-lift-info/winter-trail-report/.

## v0.7.1
Corrected the stale v0.6 banner to identify the Copper official snow report pilot accurately. No changes to weather, resort feed, pass rules, storage or other functionality. Test the pilot at http://127.0.0.1:8765/api/resort-report?resort=copper.

## v0.8 — Road reports pilot (2026-12-15)
- Start from the existing v0.7.1 build; same local server port and preference key. Existing Open-Meteo and Copper adapters unchanged.
- Roads tab retrieves five COtrip public map layers: roadClosures, chainLaws, winterDriving, roadReports, roadWork. Experimental endpoint inferred from publicly documented community integration; live response and permission for public redistribution not verified. Official developer access: https://manage-api.cotrip.org/ . Before public hosting, obtain appropriate access and verify usage terms.
- Filter I-70 (statewide, not just mountain corridor) or all Colorado roads; text search and scheduled-work toggle. Source and retrieval timestamps, individual feed failure states and no-report warnings. Unknown event timing is labeled; never inferred as safe. Cache five minutes, failure retry after 30 seconds; refresh on visible Home/Roads at five-minute intervals. Manual refresh may use cached data.
- Camera images, traffic speeds and official restrictions guidance remain links to CDOT/COtrip; no in-app camera stream, travel-time prediction or future road-risk assessment yet. Do not use while driving.
- Test: open Roads, wait for status, switch filters, check timestamp and each layer. If unavailable, open http://127.0.0.1:8765/api/roads and share error strings (not full data). Network and browser tests blocked in development environment; parser fixture tests and syntax checks passed.
- Sources: https://data.colorado.gov/Transportation/CDOT-Real-Time-Data-Feed-XML-/j3ch-zsvz/about_data ; https://github.com/drkpxl/colorado-traffic (public API route and schema reference); https://www.codot.gov/travel/i70mountain ; https://www.codot.gov/travel/winter-driving/tractionlaw .

## v0.9 — Night-before drive outlook (personal-use pilot)

Open Plan, enter an exact Colorado starting city, choose a ski area, select an upcoming date and departure in Mountain time, and click Build drive outlook. It compares the selected departure with two hours earlier and two/four hours later (where still in the future). The destination forecast and pass panel remain below the route outlook.

- Routes use the FOSSGIS OSRM demo service and OpenStreetMap data (https://routing.openstreetmap.de/about.html). Light personal testing only; requests are rate-limited and routes cached in memory. The provider logs routing requests; only city-center and approximate resort coordinates are submitted. Custom origin city lookups use Open-Meteo geocoding. No address, vehicle or account required. Before public release obtain a suitable production routing provider or self-host routing.
- Weather uses Open-Meteo hourly forecasts (https://open-meteo.com/en/docs) at points sampled along the route, including nearby named passes/tunnels where matched. Baseline drive durations do not include current or predictive traffic, winter travel speeds, road restrictions or closure-aware routing. Approximate resort points may not be parking lots. Arrival times are estimates. Point spacing and forecast resolution can miss hazardous conditions.
- Screening rules flag air temperatures at/below freezing, precipitation with freezing air, freezing drizzle/rain weather codes, modeled hourly/preceding-six-hour snowfall, low visibility, and gusts. These are unvalidated weather screening heuristics, not a calibrated safety assessment or forecast of road surfaces, black ice or plow progress. Earlier/later comparisons only indicate differences in these modeled signals. Missing values are not treated as zero or safe.
- COtrip map feed reports are compared by proximity (within two miles of the route geometry), not confirmed road or direction matches. Scheduled reports use overlap with the estimated whole-trip time window; current reports may not persist until departure. Unlocated reports and unavailable feeds are counted. A lack of nearby entries is not proof of safe or open roads. Official COtrip and NWS links must be checked before leaving. No official future traffic or road-surface forecast is integrated. No overnight monitoring or push notifications yet.
- Existing weather, pass, Copper report, Roads and Logbook functionality retained; same localhost origin and storage key. No new installation required. Stop old server before launching.

Testing: `python3 -m unittest -v test_drive` (six tests using synthetic data; not actual conditions). Python compilation and JS syntax checks passed. Browser navigation to localhost and external requests were blocked in the development environment; live provider and UI behavior require laptop verification.


## v0.10 — Ski Day Score pilot
Weather-based preference ranking added to homepage with date, pass filtering, three weighting presets and snowfall sorting. The favorite resort remains separate. Scores require complete snow, high temperature and max wind forecasts; no invented road, lift, terrain or crowd inputs. Does not assess safety or actual operating status. User preference stored locally. Existing server and live adapters unchanged.

## v0.11 — Official resort reports expansion (personal-use pilot)
Four automated report adapters: the existing Copper plaintext feed plus Monarch Mountain, Loveland and Wolf Creek official public HTML report pages. No third-party aggregation or invented values. The new adapters are experimental and use the text and field order visible on the official pages; the raw live HTML could not be fetched in the development environment. If format or network access differs on your Mac, the UI displays an error and retains the official link. Missing values are omitted; zeroes are displayed only when explicitly published. Published date and retrieval time shown separately, with previous-date warning. Reports are cached for 15 minutes. Published lift and trail counts are not real-time lift telemetry; Wolf Creek's terrain percentage and mid-mountain/summit depths are labeled as such. No automated Copper lift counts yet: documented endpoint exists but response format could not be verified. Other mountains remain link-only. No changes to weather, pass rules, roads, drive planner or scoring algorithms.

Sources checked: https://skimonarch.com/conditions/ ; https://skiloveland.com/snow-report/ ; https://wolfcreekski.com/wcs-snow-report/ ; https://www.coppercolorado.com/the-mountain/trail-lift-info/winter-trail-report/ . Webcam links are external, not embedded streams. Obtain appropriate data usage permissions before public release; do not rely on page parsing as a production contract. Commercial partner feed worth evaluating: https://partner.docs.onthesnow.com/api-reference/ski-resort-snowreport-api .

Test on Mac: Conditions > All ski areas > search Monarch Mountain, Loveland or Wolf Creek > Forecast > Resort snow & terrain report. If a report fails, share its error text or check http://127.0.0.1:8765/api/resort-report?resort=monarch (also loveland, wolf-creek, copper). Preferences remain on the same local browser origin. `python3 -m unittest -v test_reports test_drive` passed 14 tests on synthetic fixtures. JS/Python syntax checks passed. Actual provider requests and browser file navigation were blocked in the development environment. New integrations require live testing.

## v0.12 — Consumer interface refinement
- Featured card respects the selected forecast date and scoring/sort controls. A saved favorite takes precedence and is explicitly labeled. The weather-only score remains unchanged. No score is displayed when inputs are missing.
- Existing illustrative photographs are selected by forecast signals (powder image when daily snowfall is at least 2 inches, alpine scene for wind >=25 mph or other conditions, sunrise scene for very little modeled snow). These are decorative, not actual weather images or webcams.
- Compact report status, three forecast metrics, road/planning shortcuts above mountain rankings, official observations in their own section, accessible source/coverage details. Official report counts are never inferred from model forecasts. Road and route cards, mobile spacing and navigation refreshed. Safety, pass and uncertainty notices preserved.
- No changes to Python server, weather/road/report parsers, pass rules or score formula; same port and local storage key. No new dependencies. Browser check used an inline copy with synthetic weather, road and resort responses and simulated storage; onboarding, date and image changes, navigation and 390px layouts passed with no page errors or horizontal overflow. Actual localhost navigation and external live requests were blocked in this environment. All 14 Python unit tests and JS syntax checks passed.
- Launch: `cd ~/Downloads/First_Chair_v12 && /usr/local/bin/python3 launch.py` after stopping the previous server. Test all tabs and actual live providers on your Mac. Data permissions, hosting and fuller official resort coverage are still pending.

## v0.13 — Reliability and hosting preparation
- Weather proxy validates location counts, coordinates, query parameters and forecast horizon. Successful point forecasts cached in memory for 10 minutes, maximum 64 entries; duplicate concurrent requests share one upstream fetch. Provider errors are not cached; expired entries are never used as a fallback. The oldest retrieval timestamp is shown rather than pretending a cache hit is a new provider retrieval. This cache does not apply to the separate drive forecast adapter.
- Restrict HTTP static serving to application assets; keep server on loopback and do not expose it directly to the internet. `/api/health` confirms server/version only. Add resort report request timeout. No changes to route-risk rules, design or pass calculations.
- Run `python3 -m unittest -v test_weather_cache test_drive test_reports`. Preserve v0.12. Test live provider requests and mobile behavior on the Mac; mock tests do not establish live availability.
- See LAUNCH_CHECKLIST.md for remaining public release requirements. This is not a production server or a permission grant.

## v0.14 — Private hosted preview
See HOSTING_GUIDE.md for exact private GitHub + Render deployment instructions. Existing local launcher remains functional, with the same local providers. Hosted WSGI app uses password authentication, exact catalog point weather requests, bounded in-memory request budgets and a static asset allowlist. Managed HTTPS is required; one worker with four threads. Hosted roads, route forecast and official resort adapters are deliberately disabled pending approved data access. Official links and destination forecasts remain. No deployment or production data permission has been confirmed. 30 automated tests passed with fixtures; browser/hosted runtime and actual provider connections require verification. Do not expose `launch.py` to the internet.
