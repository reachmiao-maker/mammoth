## ManageMyCarwash location scraper

This script automates extraction of all locations from `https://managemycarwash.com/` and writes one consolidated CSV and JSON.

### Why this works
The map pins are rendered from an internal API call made by the page:

- `https://managemycarwash.com/api/fetch/locations/`

Direct CLI requests to the endpoint are often blocked, so the script opens a real headless browser session and then calls the API from page context.

### Setup

```bash
npm install
npx playwright install chromium
```

### Run

```bash
npm run scrape
```

Optional output folder (defaults to `output`):

```bash
node scrape-carwash-addresses.mjs ./my-output
```

### Output

- `output/carwash_locations.csv`
- `output/carwash_locations.json`

Each row includes:
- Brand, location name, full street address
- Lat/long
- Google directions URL
- Website and phone number
