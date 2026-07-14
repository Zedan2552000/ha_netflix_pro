# Netflix Pro 🍿🌌

A custom component for Home Assistant that extracts your Netflix profile data, active viewing status, and history using session cookies. Designed for advanced automations (Hacks).

## Features
- Dynamic creation of sensors for each Netflix profile.
- Extracts `active_profile` status.
- Dumps the raw `falcorCache` JSON for advanced templating.

## Installation
1. Install via HACS (Custom Repository).
2. Get your `netflix_cookies.txt`.
3. Add to `configuration.yaml`:
```yaml
sensor:
  - platform: netflix_pro
    file_path: /config/netflix_cookies.txt
```
