# FIRST CHAIR — Master Project Brief
Project 003 | Colorado Ski Report
Tagline: Better days on the mountain.
Status: Concept approved; development not started.
Version: 1.0 — December 14, 2026

## 1. Product vision
First Chair is a mobile-first, pass-neutral Colorado skiing application that consolidates mountain conditions, snowfall forecasts, resort access, road reports, predictive drive planning and personal season tracking. It should replace the routine of checking multiple websites before a ski day. Build for personal use first, but make it shareable with friends from the beginning, with the option to release publicly later.

Product promises:
- Every mountain. Every pass. Independent recommendations across Colorado.
- Know before you go. Plan tomorrow's drive tonight, with transparent forecast uncertainty.
- Built around you. Recommendations reflect pass access, starting location, ski ability, vehicle and preferences.
- Less time researching. Less uncertainty driving. More time skiing.

## 2. Confirmed decisions and scope
- Name: First Chair (replaces SUMMIT). Subtitle: Colorado Ski Report. Tagline: Better days on the mountain.
- Cover all Colorado lift-served ski resorts and ski areas, including independent and small community areas, not just Epic or Ikon. Define catalog inclusion and seasonal operating status during implementation; backcountry routes are outside initial scope.
- Support all relevant passes, multiple passes, individual resort products, limited-use days, blackout dates, reservations, and day-ticket/no-pass users.
- Night-before predictive drive planning and personalized vehicle/tire profiles are core requirements, not optional future ideas.
- Friends should use the same hosted application via a link, with independent preferences and logbooks. No ChatGPT subscription required to use the app itself.
- Group planning is explicitly removed from scope.
- Overnight monitoring, push alerts and advanced automation are later upgrades.
- No development or live data integration has been completed yet.

## 3. User experience and navigation
Mobile-first progressive web app (PWA), installable on an iPhone home screen from Safari; desktop responsive if practical. Navigation:
1. Home — Mountain Report
2. Conditions — Snow and Resort Reports
3. Roads — Travel Conditions
4. Plan — First Chair Planner
5. Logbook — Season Statistics

### Onboarding and personalization
- Starting location (user-selectable, not limited to Denver).
- Pass products: Epic, Ikon, Indy, Mountain Collective, Power Pass, Colorado Ski Country products, individual resort passes, other regional passes and day tickets/no pass; these are examples, not a verified exhaustive list.
- Allow multiple passes; users can still browse mountains they cannot access with a pass.
- Preferred resorts, ability level (beginner/intermediate/advanced), terrain preferences and scoring preferences.
- Vehicle make/model, drive type (2WD/AWD/4WD), tire type, tread depth, chains or approved traction devices and winter driving experience. Unknown equipment should be clearly flagged; do not infer compliance from a vehicle model alone.
- Keep personal preferences on device initially, unless the user opts into future account/cloud sync.

## 4. Core functionality
### Home — Mountain Report
- Today's Pick / upcoming weekend top resort, with brief explanation and ski day score.
- Overnight and 24-hour snowfall, temperature, wind, visibility, lift and terrain openings, where available.
- Next planned trip, suggested departure window and estimated drive time.
- Road conditions and prominent official advisories.
- Resort comparison and seven-day outlook.
- Season statistics at a glance.
- Show source, data age, last successful update and whether values are forecast, observed, estimated or unavailable.

### Resort catalog and comparison
Maintain a season-aware database with resort name, coordinates, official sources, operating status, pass product/eligibility, reservation and blackout rules, lift/terrain availability, parking and routing information. Include independent areas even when their data is incomplete. Never substitute zero snowfall or closed lifts for missing information.

Illustrative examples: Breckenridge, Keystone, Vail, Beaver Creek, Aspen Snowmass, Copper, Winter Park, Steamboat, Arapahoe Basin, Loveland, Monarch, Ski Cooper, Wolf Creek, Echo Mountain, Powderhorn, Sunlight, Cuchara and other Colorado areas. This is not an exhaustive or verified current resort list; research the full inventory and seasonal pass rules before launch.

Compare accessible resorts on snowfall, weather, open terrain, travel time and estimated crowds. Offer filters for access, ability, distance and preferred resorts; individual resort pages with official source links.

### Ski Day Score
Initial proposed weights (adjustable): snow 35%, travel time/traffic 25%, terrain availability 20%, weather 15%, estimated crowds 5%. Score from 0–100 and explain the main drivers. Treat unavailable data transparently, and avoid false precision. Safety and access constraints override rankings: closed routes, official do-not-travel guidance, or known equipment noncompliance should block or prominently flag the affected plan. A high ski score is never an assurance of safe travel.

### Snow Report
Current and forecasted weather; overnight snowfall, 24/48-hour and seven-day outlook; temperatures, wind, visibility; powder and bluebird indicators; possible lift impacts clearly marked as forecasts unless confirmed by resort; upcoming storms and best potential ski days.

### First Chair Planner — flagship feature
Allow users to plan the next day's drive the evening before, for example at 8 PM Friday for Saturday morning. Inputs: origin, destination, desired departure or arrival time, vehicle profile and trip date. Also support route options and return-trip outlook where practical.

- Calculate a route and evaluate weather at multiple points along it at the estimated time the driver will reach each point, including mountain passes, tunnel approaches and high-elevation segments (not just destination weather).
- Combine hourly snowfall, precipitation, temperatures, wind, visibility, freezing potential, official warnings, current road conditions, restrictions, predicted traffic and closures.
- Compare departure windows (e.g., 4:30, 5:30, 7:00, 9:00 AM) for likely travel risk, ETA ranges, and reasons. Recommend delaying or reconsidering travel when conditions warrant; do not optimize traffic at the expense of safety.
- Show route segment outlooks, estimated storm timing, potential improvement/deterioration, vehicle/equipment considerations, traction-law status, and links to official road reports and cameras.
- Forecast road conditions as risk estimates, never as guaranteed future road surfaces or safe-to-drive clearance. Weather forecasts cannot reliably determine exact plowing progress, ice, crashes, visibility or future closures. Distinguish observed from forecast information and show uncertainty; do not label a route safe based solely on AWD or winter tires.
- Provide a morning recheck of official conditions before departure. If necessary sources are stale or missing, explicitly say risk is unknown and avoid confident recommendations.
- Include opening times, parking options and potential cost, clothing/equipment recommendations, estimated ski-day expenses and a pre-departure checklist as data permits.

### Season Logbook
Personal ski days, runs, vertical feet, resorts visited, total season spending, average cost per day, season pass value, personal records, trip photos/notes and season-over-season comparisons. Manual logging first; ski-tracking integration optional later. Independent device-local data for each friend initially, with export/backup recommended.

### Automated briefing / alerts (later)
- Thursday/Friday weekend briefing: top resort, weather/snow, suggested departure, road outlook, gear, costs and overall trip recommendation.
- Save a planned trip and monitor it overnight on a backend; alert on meaningful forecast or official road status changes, e.g. worsening storm, closure, restriction or improved outlook.
- Morning briefing and powder alerts with opt-in notifications. Requires hosting, scheduling and device notification permissions; delivery is not guaranteed and cannot replace official alerts.

## 5. Brand and visual direction
Authentic Colorado ski culture, premium outdoor editorial style. Avoid generic AI-startup naming and sci-fi terminology. Brand personality: rugged, informative, adventurous, understated, credible.
- Midnight navy (#0C1921), alpine dark blue (#182C37), glacier blue (#7398AB), snow white (#D4EAF4), slate, pine green and burnt orange (#EDAB65) for warnings. Colors are proposed, not final.
- Bold, clean typography, restrained translucent dark cards, mountain/chairlift iconography, subtle topographic contour lines and easy-to-read metrics.
- Inspiration: premium outdoor brands, professional mountain weather stations and resort trail maps.
- Natural UI terminology: Today's Pick, Mountain Report, Snow Report, I-70 Report, First Chair Planner, Mountain Outlook, Season Logbook.
- Hero photography: cinematic AI-generated image of one skier carving powder against a wide alpine landscape, with a dark gradient and space for text. Other data cards should remain clean and legible. Emotion at the top, utility below.
- Future image library: powder skiing, ridgeline overlook, sunrise chairlift, bluebird groomers, snowfall/storm, pine forest, alpine bowls, evening mountains. Change hero with weather category or time of day if useful. AI imagery is illustrative branding, not a live resort webcam or evidence of conditions; label appropriately.
- Save the original SUMMIT skier mockup as a visual reference; replace its old branding with FIRST CHAIR during development. All numbers on mockups are fictional.
- Prioritize accessibility: adequate contrast, text labels in addition to risk colors, readable mobile sizing and reduced-motion support.

## 6. Technical and data plan
Potential sources to verify before building:
- National Weather Service API: point/hourly weather, alerts and forecasts; evaluate snowfall/visibility data coverage.
- CDOT / COtrip: current road conditions, cameras, restrictions, incidents and closures; verify feed access, terms and coverage.
- Google Maps Routes API or suitable alternative: routes and future departure traffic estimates; check pricing, data access, keys and caching terms.
- Official resort reports: snowfall, terrain, lifts, hours, parking, webcams and pass rules. Verify permitted automated access; avoid relying on brittle or unauthorized scraping.

Proposed refresh targets, subject to source cadence and rate limits: weather 30–60 minutes; road closures/restrictions 5 minutes; traffic 5–15 minutes; terrain/lifts 15–30 minutes; recompute rankings on refreshed data. Initially refresh on app opening and manual refresh; cache safely and show stale/error states. Continuous updates while closed need backend scheduling, not just a local PWA.

Suggested architecture (not finalized): responsive PWA frontend, backend/API proxy for protected keys and aggregation, shared resort catalog and cached data, local personal preferences/logbook. Do not expose paid API keys in frontend. Validate and timestamp all source data. Avoid storing unnecessary precise location or vehicle identifiers. Add accounts only when needed. Hosted deployment provides a shared URL; updates may require reload/service-worker update. Privacy, terms, API licenses, attribution and hosting costs must be reviewed before a public release.

## 7. Build roadmap
Phase 0 — Validate data availability and costs, especially complete resort catalog and route-risk feasibility. Confirm product requirements and safety wording.
Phase 1 — Mobile UI prototype: rebrand mockup, navigation, onboarding, resort catalog schema, sample data and clear demo labels. Test with personal use.
Phase 2 — Live data MVP: weather and official road data, pass-neutral resort comparisons, adjustable score, data freshness, core night-before route risk/departure planning and vehicle profile. If required data cannot be accessed, mark features unavailable rather than fabricating forecasts. Deploy shareable PWA and add basic logbook/local preferences.
Phase 3 — Refine: complete pass/product coverage, resort feeds, terrain/lift details, traffic estimates, parking, seven-day outlook, logbook backup and friends beta. Test road-risk scenarios, missing data, closures, stale data, accessibility and mobile devices.
Phase 4 — Advanced: hosted scheduling, saved-trip monitoring, automated briefings, notifications, dynamic imagery, optional accounts/sync and wider release. Group planning remains excluded.

## 8. Budget, timing and success
Earlier rough estimates: 4–8 hours for a UI prototype; 15–25 hours for a more complete version; 30+ hours for advanced/public release. These are not commitments. Full statewide data coverage and reliable predictive travel risk could require substantially more research and development. Work in 3–5 hour weekly sessions. Initial cost target $0; earlier $0–10+/month operating estimate is provisional and may be exceeded by routing, data licensing, hosting or usage. Validate costs before enabling paid services.

Success: one place to plan ski trips, minimal manual maintenance, all passes/areas represented fairly, transparent trustworthy data, meaningful night-before decision support, polished mobile experience and useful independent access for friends. No guarantee of travel safety.

## 9. Launch and long-term possibilities
Personal testing → 5–10 friends beta → Colorado ski community feedback → public release if useful. Check name, trademark and domain availability before public branding (not yet checked). Possible future options: custom domain, App Store, premium features, other ski destinations, outdoor partnerships or affiliate links, summer activities. Monetization and expansion are exploratory, not MVP requirements.

Skills developed: AI-assisted software development, UI/UX, PWA deployment, API integration, data aggregation/caching, recommendation algorithms, geospatial routing and forecast risk, testing, branding and product iteration.

## 10. Resume prompt
"I am ready to build First Chair, Project 003. Read this master project brief and inspect the attached skier homepage mockup. Treat the confirmed decisions and exclusions as requirements. Start by validating data availability and defining a realistic MVP, architecture, cost and safety guardrails. Prioritize pass-neutral Colorado resort coverage, night-before drive planning and a shareable mobile-first PWA. Preserve the alpine visual identity, replace SUMMIT branding with FIRST CHAIR, and keep group planning out of scope. Use sample data clearly labeled as such until real data is integrated. Work with me in small, testable milestones rather than trying to build everything at once."


## v0.5 scope update — supersedes vehicle-profile requirements above
- Approved photo-led onboarding, with starting city, multi-pass selection, optional pass details, ability, and favorite mountain.
- Remove all vehicle, tire, drivetrain, and winter-driving-experience fields and vehicle-specific assessments. Universal I-70 and other relevant route reports.
- First visit goes to setup, returning users to Home; settings remain editable/resettable. Preserve independent resort discovery and no group planning.
- Live weather unresolved. No verified pass filtering, live CDOT feeds, or route risk prediction yet.

### v0.6 milestone update — December 15, 2026
User confirmed live weather works after installing Python.org macOS certificates. v0.6 adds season-specific pass matching, date restrictions for supported products, My mountains / All mountains filters, manual local-pass resort selection and a 33-entry draft alpine catalog. Keep vehicle questions and group planning excluded. See README for source links, scope and verification limitations. Next: official resort snow and operations reports, then road data and night-before risk forecasts. Do not claim live lift/road status or guaranteed access until verified.

### v0.7 pilot
v0.6 user-confirmed working. Official Copper snow observations pilot built; live request verification pending. Direct official links for selected other resorts. Lift and terrain counts not connected, no predictive roads yet.

### v0.8 road data pilot
Roads tab now has experimental COtrip map-feed integration with five layers, I-70/all-Colorado filters, scheduled report visibility, per-feed failure states and timestamps. Camera and traffic speed links only. Live access unverified. Verify official access and usage terms before public release. No future road safety assessment, vehicle information or group planning. Existing weather and Copper pilot preserved.

## v0.9 progress — Night-before drive outlook
Implemented personal-use pilot: OSRM route geometry and baseline timing, Open-Meteo route checkpoint forecasts, four departure windows, weather-signal screening, nearby COtrip current/scheduled reports, explicit incomplete-data and safety cautions. Vehicle profile and group planning remain excluded. No traffic-aware ETA, verified road-specific event matching, future road-surface prediction or overnight alerts. Production routing/data permissions and real-world validation required before sharing publicly. Backend fixture tests pass; live integration and browser verification pending on user laptop.


## v0.10 — Ski Day Score pilot
Weather-based preference ranking added to homepage with date, pass filtering, three weighting presets and snowfall sorting. The favorite resort remains separate. Scores require complete snow, high temperature and max wind forecasts; no invented road, lift, terrain or crowd inputs. Does not assess safety or actual operating status. User preference stored locally. Existing server and live adapters unchanged.

## v0.11 development milestone
Expanded resort reports from one to four automated pilots (Copper, Monarch, Loveland, Wolf Creek), with timestamps, missing-data handling and nine official webcam links. Newly added HTML parsers use official report labels, not a guaranteed API contract. Raw upstream HTML/live response and browser verification remain pending; 14 synthetic backend tests passed. Statewide resort coverage and production data permission remain launch requirements. Existing v0.10 forecast-only scoring and travel guidance retained. No group planning or vehicle profiles.

## v0.12 — Interface refinement (2026-12-15)
Preserve approved typography, skiing imagery and live-data infrastructure. The featured forecast now follows the selected ski date and preferences; favorite remains explicitly labeled. Existing photos change based on forecast signals and are labeled illustrative. Refined responsive resort cards, road/drive panels, status and navigation, with source details available below the dashboard. All safety limits retained. Existing integrations and seasonal pass rules unchanged. Next milestone: end-to-end reliability and mobile tests, then production data access and hosting.

## v0.13 update
Local reliability milestone: bounded ten-minute point weather cache, accurate oldest retrieval timestamp, query checks, static file allowlist, server health endpoint and resort request timeout. Approved v0.12 design preserved. Launch checklist documents unresolved provider permissions, production server and beta gates. No public hosting yet.

## v0.14 — First hosted preview preparation
Prepared an invitation-only noncommercial HTTPS preview entrypoint, with same-origin weather proxy, shared request budgets, password gate and local-only logbook/preferences. The full experimental local build is preserved. Hosted automated road, routing and resort feeds are paused pending provider permissions; official links remain. Not deployed yet. See HOSTING_GUIDE.md. User must create/connect a hosting account and repository. Full friends beta follows provider access, mobile and live testing, and production safeguards. No group planning or vehicle profiles.
