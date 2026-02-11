#!/usr/bin/env node
import fs from 'node:fs/promises';
import path from 'node:path';
import { chromium } from 'playwright';

const BASE_URL = 'https://managemycarwash.com/';
const API_PATH = 'api/fetch/locations/';

const outputDir = process.argv[2] ?? 'output';

function quoteCsv(value) {
  const text = value == null ? '' : String(value);
  if (/[",\n]/.test(text)) {
    return `"${text.replaceAll('"', '""')}"`;
  }
  return text;
}

function normalizeLocation(rawLocation) {
  const address = rawLocation.address ?? {};
  const coordinates = rawLocation.coordinates ?? {};
  const links = rawLocation.links ?? {};

  const fullAddress = [
    address.street,
    [address.city, address.state].filter(Boolean).join(', '),
    address.zipcode,
  ]
    .filter(Boolean)
    .join(' ')
    .replace(/\s+/g, ' ')
    .trim();

  return {
    uuid: rawLocation.uuid ?? '',
    brand: rawLocation.brand ?? '',
    name: rawLocation.name ?? '',
    slug: rawLocation.slugname ?? '',
    street: address.street ?? '',
    city: address.city ?? '',
    state: address.state ?? '',
    zipcode: address.zipcode ?? '',
    country: address.country ?? '',
    fullAddress,
    latitude: coordinates.latitude ?? '',
    longitude: coordinates.longitude ?? '',
    googleDirections: links.google_map_directions_link ?? '',
    website: rawLocation.website ?? '',
    phoneNumber: rawLocation.phone_number ?? '',
    status: rawLocation.status ?? '',
  };
}

async function fetchLocationsFromSite() {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  try {
    await page.goto(BASE_URL, { waitUntil: 'networkidle', timeout: 90_000 });
    const apiResponse = await page.evaluate(async (apiPath) => {
      const response = await fetch(apiPath, { credentials: 'same-origin' });
      if (!response.ok) {
        throw new Error(`Locations API request failed with status ${response.status}`);
      }
      return await response.json();
    }, API_PATH);

    if (!apiResponse?.success || !apiResponse?.locations) {
      throw new Error('Locations API returned an unexpected payload shape.');
    }

    return Object.values(apiResponse.locations).map(normalizeLocation);
  } finally {
    await browser.close();
  }
}

function toCsv(rows) {
  const headers = Object.keys(rows[0] ?? {});
  const csvRows = [headers.join(',')];

  for (const row of rows) {
    csvRows.push(headers.map((header) => quoteCsv(row[header])).join(','));
  }

  return csvRows.join('\n');
}

async function main() {
  const rows = await fetchLocationsFromSite();

  if (rows.length === 0) {
    throw new Error('No locations were found.');
  }

  await fs.mkdir(outputDir, { recursive: true });

  const jsonPath = path.join(outputDir, 'carwash_locations.json');
  const csvPath = path.join(outputDir, 'carwash_locations.csv');

  await fs.writeFile(jsonPath, JSON.stringify(rows, null, 2));
  await fs.writeFile(csvPath, toCsv(rows));

  console.log(`Saved ${rows.length} locations.`);
  console.log(`JSON: ${jsonPath}`);
  console.log(`CSV: ${csvPath}`);
}

main().catch((error) => {
  console.error(error instanceof Error ? error.message : error);
  process.exitCode = 1;
});
