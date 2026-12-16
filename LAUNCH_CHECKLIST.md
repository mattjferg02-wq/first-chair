# First Chair — private beta launch gates

Current release v0.13 remains local-only. Do not expose Python's development server to the public internet.

## Data access
- Open-Meteo: free endpoint is for noncommercial use and has usage limits and no uptime guarantee; verify expected volume and attribution, and switch to suitable commercial access before commercial use. https://open-meteo.com/en/terms and https://open-meteo.com/en/pricing
- Routing: FOSSGIS demo is light use only (maximum one request per second, no heavy usage); obtain a production routing provider or self-host, preserve OpenStreetMap attribution and the fix-the-map link. https://routing.openstreetmap.de/about.html
- COtrip: obtain approved developer access and verify redistribution requirements; public map endpoints used in the local pilot are not a production agreement. https://manage-api.cotrip.org/ and https://data.colorado.gov/Transportation/CDOT-Real-Time-Data-Feed-XML-/j3ch-zsvz/about_data
- Resort reports: verify permission to retrieve/cache/redistribute each provider's data and monitor schema changes. Keep link-only coverage when direct access is not approved. Four automated pilot adapters, not statewide coverage.
- Verify resort coordinates, operating status, 2026–27 pass rules, and timestamps. Do not present missing data as safe conditions or zero snowfall.

## Hosting engineering
- Choose managed HTTPS hosting with a production application server, explicit allowed host configuration, bounded request concurrency, per-client and global rate limits, monitoring, and cost controls. Keep keys server-side. Gate beta access; do not deploy this local development server unchanged.
- Maintain same-origin APIs and a privacy notice describing local preferences, logbook storage and third-party routing/geocoding requests. Avoid logging unnecessary personal information. Test persistence, reset and updates on Safari/Chrome and iPhone. Plan a web app manifest and home-screen icon; no offline road forecasts.
- Check adverse weather scenarios against official sources; drive screening is experimental, not a road-safety guarantee or validated forecast of road surfaces, traffic or plowing. Keep official advisories and freshness warnings prominent.
- Verify product name/domain availability before public branding. Test with a small invited group only after data access and basic operational checks are complete.
