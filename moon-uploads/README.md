# Moon photo upload folder

Upload a moon photo into this folder from the GitHub app or your phone browser. Keep the phone's file name, there is no need to rename it.

After you commit, GitHub Actions picks the newest image, copies it to `assets/moon/` and updates the date and time. The "Most recent moon sighting" page then shows it.

Formats: JPG, JPEG, PNG, WEBP, GIF. HEIC photos do not show in every browser, so export them as JPG first.

Optional: to show when you actually saw the moon, edit `sighting-time.txt` and add a line like `2026-11-30T20:15:00+05:30`. Update or clear it for each new sighting.
