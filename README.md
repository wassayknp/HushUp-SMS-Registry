# HushUp-SMS-Registry

Offline company names, Indian DLT SMS sender codes and logos for the Hush Up Android app.
The app fetches this repository and caches it on the phone. It does not upload SMS.

## Files

- `india-sms-brands.json` - the company list (all current Hush Up brands).
- `logos/<logoKey>.png` - one square PNG logo per company, named by `logoKey`.
  If a logo file is missing or returns 404, the app shows a coloured monogram instead.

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
  "domains": ["newco.in"],
  "dltIds": ["NEWCO", "NEWCOSVC"],
  "aliases": ["NewCo"],
  "color": "#1A73E8",
  "logoKey": "newco"
}
```

- `key` is the stable group key. Messages from all `dltIds` of one company merge into one
  conversation.
- `dltIds` are the core sender codes without the operator prefix or category suffix.
  For example, `JD-JIOSVC-S` uses `JIOSVC`.
- `domains` are used for links in SMS text and show under the company name.
- `aliases` are used for brand names in SMS text and footer lines.
- `color` is `#RRGGBB` for the monogram and fallback avatar.
- `logoKey` is optional and defaults to `key`.
3. Add `logos/<logoKey>.png` (square PNG, about 128 x 128 or larger, transparent background).
4. Commit and push to `main`.
5. In Hush Up: Settings -> SMS company registry -> Sync now. Auto-sync also runs about every
   24 hours when the phone has internet.

## Notes

- The app uses HTTPS only and caps the registry and each logo size.
- The app validates each entry. A broken entry is skipped. If the whole file is invalid, the
  app keeps the last good copy.
- Do not put personal data in this repository. Only public company names, sender codes,
  domains and logos.
