# HushUp-SMS-Registry

Offline company names, Indian DLT SMS sender codes, categories and logos for the Hush Up Android app.
The app fetches this repository and caches it on the phone. It does not upload SMS.

## Files

- `india-sms-brands.json` - the company list with names, sender codes, categories and colours.
- `logos/<logoKey>.png` - one small square PNG logo per company, named by `logoKey`.
  Logos are about 64 x 64 pixels, transparent, and usually 1-2 KB.
  If a logo file is missing or returns 404, the app shows a coloured monogram instead.
- `logoVersion` in the JSON is bumped when logos change, so phones revalidate cached logos once.

Raw URLs used by the app:

- Registry: `https://raw.githubusercontent.com/wassayknp/HushUp-SMS-Registry/main/india-sms-brands.json`
- Logo base: `https://raw.githubusercontent.com/wassayknp/HushUp-SMS-Registry/main/logos/`

## Add or change a company manually

1. Edit `india-sms-brands.json`.
2. Add or replace a company entry in `brands`:

```json
{
  "key": "newco",
  "name": "NewCo",
  "category": "bank",
  "domains": ["newco.in"],
  "dltIds": ["NEWCO", "NEWCOSVC"],
  "aliases": ["NewCo"],
  "color": "#1A73E8",
  "logoKey": "newco"
}
```

- `key` is the stable group key. Messages from all `dltIds` of one company merge into one
  conversation.
- `category` describes the company type: `bank`, `finance`, `payments`, `telecom`, `shopping`,
  `food`, `health`, `delivery`, `travel`, `government`, `utility`, `entertainment`, `social`
  or `other`. The app uses it to identify the company type and show it with the sender.
- `dltIds` are the core sender codes without the operator prefix or category suffix.
  For example, `JD-JIOSVC-S` uses `JIOSVC`.
- `domains` are used for links in SMS text and show under the company name.
- `aliases` are used for brand names in SMS text and footer lines.
- `color` is `#RRGGBB` for the monogram and fallback avatar.
- `logoKey` is optional and defaults to `key`.
3. Add `logos/<logoKey>.png` (small square PNG, transparent background, 64 x 64 pixels,
   about 1-2 KB).
4. Commit and push to `main`.
5. In Hush Up: Settings -> SMS company registry -> Sync now. Auto-sync also runs about every
   24 hours when the phone has internet.

## Logo sources and sync

- Logos were fetched from public company logo pages on https://companieslogo.com/logos/india/
  and resized to small transparent PNG files. Logos belong to their respective owners and are
  used only to identify the sender company.
- Alphabet-only fallback images were removed. If a company has no logo file, the app uses a
  coloured monogram with its initials.
- The app downloads only logos that are missing on the phone in a normal sync. When the JSON
  `version` or `logoVersion` changes, or on a manual Sync now, it revalidates cached logos with
  HTTP ETags. A 404 removes the cached file; a new file is downloaded and cached in
  `company_logos/`.
- The app uses HTTPS only and caps the registry and each logo size.
- The app validates each entry. A broken entry is skipped. If the whole file is invalid, the
  app keeps the last good copy.
- Do not put personal data in this repository. Only public company names, sender codes,
  domains, categories and logos.
