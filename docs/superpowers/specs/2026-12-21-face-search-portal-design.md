# Face Search Portal — Design

Date: 2026-12-21
Status: awaiting owner approval

## Intent

A photographer/studio uploads raw photos and videos from an event to a Google
Drive folder. Guests open a per-event link (or scan a QR code), sign in with
Google, take a selfie, and see only the photos and video moments they appear
in, ready to view and download. Reference product: FotoOwl's "Face Search"
event galleries ("One selfie. We'll find every photo you're in.").

Why: so guests get their own photos from big events (weddings, marathons)
without scrolling thousands of files in a shared Drive link, and the studio
gets a branded, professional delivery experience without paying per-photo fees
to a third-party platform.

## Goals

- Admin connects a Drive folder to an event and indexes every face in its
  photos and videos.
- Each event gets a shareable link and a QR code.
- Guest flow: open link → Google sign-in → consent → selfie → gallery of
  matching photos and video moments → download.
- Guests can also browse the full event gallery without a face scan (face
  search is optional, as in the reference).
- Returning guests see their previous matches without scanning again.
- Works well on a phone browser.

## Non-goals (for the first version)

- Selling photos, watermarking, photo selection/favourites, WhatsApp delivery,
  guest uploads, TV apps, FTP camera upload (all exist in FotoOwl; out of scope).
- Multiple studios / multi-tenant SaaS. One studio runs its own instance.
- Live/real-time indexing while the event is happening (admin presses Scan;
  a re-scan picks up new files).
- Cutting video clips. Guests watch/download the full video with the moments
  they appear in marked.

## Anti-goals (failure even if it works)

- A guest can search beyond one event's files (e.g. across all events ever).
- Selfies are stored after matching, or face data is kept with no way to delete it.
- Faces are sent to a third-party recognition service.
- The studio's Drive becomes writable or publicly exposed by the app.
- Many false matches: guests seeing strangers' photos as "you".

## Constraints

- Face recognition runs on our own server (owner's decision), CPU-only by
  default so it fits a cheap cloud VM (~₹1,000–2,000/month).
- Face data is sensitive personal data (India DPDP Act, GDPR): explicit consent
  before scanning, selfie discarded after matching, per-event delete.
- Drive access is read-only.
- Video indexing on CPU is slow (hours of footage may take hours); acceptable
  because indexing happens before guests search.

## Approaches considered

1. **Own server + open-source face model** — chosen by the owner. No per-photo
   fees, face data stays on the studio's server. Costs a small server; video
   indexing is slow on CPU. Model: OpenCV YuNet+SFace (free for commercial use)
   chosen over InsightFace (more accurate, but its weights need a paid licence
   for commercial use).
2. **AWS Rekognition** — fastest to build, pay per image (~$1/1,000 indexed plus
   per search), video costs much more, faces go to Amazon. Rejected.
3. **In-browser matching (face-api.js)** — every phone would have to download the
   whole event. Ruled out.

## Design

### Roles

- **Admin (studio):** a single admin account (email + password set via env/CLI).
  Creates events, connects Drive folders, runs scans, views stats, deletes events.
- **Guest:** signs in with Google (OAuth, `openid email profile` scopes only).

### Admin flow

1. Create event: name, date, optional cover image, Drive folder link.
2. App checks it can read the folder (see Drive access) and shows file counts.
3. Press **Scan**: background job indexes all photos and videos (recursive
   through sub-folders). Progress bar: files done / total, faces found, errors.
4. Press **Re-scan** later: only new or changed files (by Drive file ID +
   modifiedTime) are processed; files removed from Drive are removed from the index.
5. Event page shows the guest link and a downloadable QR code.
6. Controls: publish/unpublish event, match strictness slider (default tuned),
   "Browse all" on/off (default on; turn off for private events so guests see
   only their own matches — then gallery-upload fallback is also disabled and
   only a live camera selfie is accepted), "Offer originals" on/off (default
   off), face-data retention (default: auto-delete face data and guest
   embeddings 90 days after the event date; admin can change or disable),
   delete event's face data, delete event entirely.

### Guest flow

1. Open `/{event-slug}` → event cover, name, date, "Find my photos" and
   "Browse all" buttons.
2. "Find my photos" → Google sign-in (if not already) → consent screen
   (what's scanned, selfie not stored, how to delete) → camera with a face
   frame and live hints (face centred, good light). Upload-from-gallery fallback
   if camera permission is denied.
3. Selfie is sent to the server, a face embedding is computed, compared against
   that event's faces only, then the selfie image is discarded.
4. Results page: "Hi {first name} · N photos, M videos of you". Photo grid
   (thumbnails, tap to view full size, download single, "Download all" as zip).
   Videos list with a player; markers/chips at timestamps where the guest
   appears ("0:12, 1:45…"), tapping a chip seeks there.
5. The guest's selfie embedding (not the image) and match list are saved
   against their Google account for this event, so returning visits show
   results immediately; "Scan again" and "Delete my face data" buttons.
6. "Browse all": paginated grid of all event photos/videos, no face scan.

### Face indexing

- Library: OpenCV YuNet detector + SFace embeddings (MIT / Apache-2.0, free
  for commercial use; owner's decision), CPU-only. Wrapped behind a small
  `FaceModel` interface so InsightFace can be swapped in later if a commercial
  licence is bought.
- Photos: download from Drive, auto-rotate by EXIF, resize longest side to
  ~1600px for detection, detect faces, skip faces smaller than ~40px or low
  detection score, store each face's normalised embedding + bounding box.
- Videos: sample 1 frame per second (ffmpeg), detect and embed faces per
  frame; collapse consecutive near-identical faces into "appearances" with
  start/end timestamps so storage and results stay small.
- Thumbnails (~400px) and web-size previews (~1600px) for photos, and a poster
  frame for videos, are generated during scan and cached on the server disk.
- Matching: cosine similarity between selfie embedding and every face in the
  event (numpy brute force is fine up to ~hundreds of thousands of faces per
  event; add a vector index only if needed). Default threshold set from testing;
  admin-adjustable strictness.
- Raw RAW-format files (CR2/NEF/ARW etc.): decode via rawpy if present; JPEG/PNG/HEIC
  supported. Unsupported files are listed as skipped in scan results.

### Drive access

- Google service account with read-only Drive scope. Admin shares the event
  folder with the service account's email (shown in the admin UI with
  instructions). No admin OAuth tokens to refresh; folder permissions stay
  under the studio's control.
- Guests get web-friendly copies, not camera originals (Claude's call): photos as
  full-resolution JPEG (RAW/HEIC converted during scan), videos transcoded during
  scan to H.264 MP4 (1080p max) that plays in phone browsers. These are stored
  on the server disk. A per-event admin toggle "Offer originals" additionally
  lets guests download the original file, streamed from Drive through our
  server (Drive files stay private; guests never get Drive links). Zip
  download is streamed.

### Scale

Sized for events like the owner's first one: a ~500-participant marathon.
Working assumption (Claude's): up to ~10,000 photos and ~3 hours of video per
event, up to ~50 guests searching at once. A 4 vCPU / 8 GB VM with ~100 GB disk
should scan that overnight; numpy brute-force matching is ample.

### Tech stack

- Backend: Python, FastAPI, SQLite (single file DB), background worker
  (a simple in-process job queue / thread pool; one scan at a time).
- Frontend: server-rendered HTML (Jinja templates) + small vanilla JS for the
  camera and gallery; mobile-first CSS. No SPA framework.
- Packaging: Dockerfile + docker-compose; config via `.env` (Google OAuth client,
  service account JSON path, admin credentials, base URL, secret key).
- Deployment target: any Linux VM with ~4 vCPU / 8 GB RAM; HTTPS via Caddy
  reverse proxy. A README walks through Google Cloud setup (OAuth client,
  service account) and deployment.

### Data model (outline)

- `events` (id, slug, name, date, drive_folder_id, cover, published, threshold, created_at)
- `media` (id, event_id, drive_file_id, name, kind photo|video, modified_time, width, height, duration, status, error)
- `faces` (id, media_id, embedding blob, bbox, det_score, t_start, t_end — times only for video)
- `guests` (id, google_sub, email, name)
- `guest_searches` (guest_id, event_id, embedding blob, created_at) and cached matches
- `scan_jobs` (id, event_id, status, totals, progress, started_at, finished_at, log)

### Privacy & security

- Consent checkbox required before camera opens; consent timestamp stored.
- Selfie image never written to disk; only the embedding is kept, and only
  for that guest + event; guest can delete it.
- A daily job enforces each event's retention setting; the consent screen
  states the retention period.
- Event delete removes media rows, faces, thumbnails, guest searches.
- Every guest endpoint is scoped to one published event; media served only
  if it belongs to that event. Signed session cookies; CSRF on admin forms;
  rate limit on selfie searches.
- Admin area behind login; admin password hashed.

### Testing

- Unit tests for matching, video-appearance collapsing, re-scan diffing,
  event scoping (guest of event A can't fetch media of event B).
- An end-to-end test with a small local fixture folder (a fake Drive adapter
  reading from disk) and sample face images.
- Accuracy check: tune default threshold on a labelled sample set; report
  precision/recall in the README.

## Calls made by Claude (owner can override)

- Single studio, single admin login; per-event links.
- Guest Google sign-in required for face search; "Browse all" also behind sign-in
  (could be public — owner to confirm if preferred).
- Service account (share folder with its email) rather than admin Google login.
- Videos: 1 fps sampling, timestamps marked, no clip cutting.
- FastAPI + SQLite + Jinja + vanilla JS, Docker deploy.
- Guests download web-friendly JPEG/MP4 copies; originals only if the admin
  enables it per event. Drive stays private.
- Per-event "Browse all" toggle (default on); off = guests see only their matches.
- Face data auto-deleted 90 days after the event by default.

## Left to the builder

- Exact threshold values, image sizes, ffmpeg flags, UI styling details,
  pagination sizes, zip streaming library, job-queue implementation details.
