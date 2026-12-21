# Face Search Portal

A self-hosted portal for event photographers. You put an event's photos and videos in a Google Drive folder. Guests open the event link or scan its QR code, sign in with Google, and take a selfie. They then see only the photos and video moments they appear in, ready to download.

- **Face recognition runs on your own server.** It uses OpenCV's YuNet detector and SFace model, which are free for commercial use. Faces are never sent to another company.
- **Drive access is read-only.** Guests never see your Drive links.
- **Each event has its own link.** Guests can only search inside that event.
- **Selfies are never stored.** Only a face code is kept, guests can delete it themselves, and it's deleted automatically 90 days after the event (you can change this per event).

## Try it on your computer (5 minutes, no Google setup)

1. Install **Python 3.11 or newer** from <https://www.python.org/downloads/>. On Windows, tick "Add python.exe to PATH".
2. Optional, needed only for videos: install **ffmpeg**. On Windows run `winget install ffmpeg`; on a Mac run `brew install ffmpeg`.
3. Start the portal:
   - **Windows:** double-click `start-local.bat`.
   - **Mac/Linux:** run `bash start-local.sh`.

   The first start takes a few minutes. Your browser then opens <http://localhost:8000/admin>.
4. Log in with `admin@local.test` and password `admin`.
5. Copy some event photos into `my-events/sample_event_folder`.
6. In the portal, create an event and type `sample_event_folder` as the folder. Press **Scan**, then tick **Live** and save.
7. Press **Open guest page** and try **Find my photos**:
   - Guests get a simple test sign-in here instead of Google: type any name and email.
   - A laptop webcam works for the selfie, or upload a photo of yourself.

Use test photos you're allowed to use, such as your own photos or friends who agreed. Face data is personal data.

## How it works

**You (studio admin)**
1. Log in at `/admin` and create an event: give it a name and date, and paste the Drive folder link.
2. Press **Scan**. The portal reads every photo and video in the folder, including sub-folders. It finds the faces and makes phone-friendly copies: JPEG photos and MP4 videos. A progress bar shows how far it has got.
3. Turn the event **Live** and share the link or the QR code.
4. If you add more files to Drive later, press **Re-scan**. Only new or changed files are processed, and files you deleted from Drive are removed.

**Guests**
1. Open the link, press **Find my photos**, and sign in with Google.
2. Agree to the face scan and take a selfie.
3. See "Hi Priya · 23 photos, 2 videos of you". Videos show the moments they appear in, so they can tap to jump there. They can download one photo at a time or everything as a zip.
4. Next time they come back, their results are already there.

**Per-event settings**

| Setting | What it does |
|---|---|
| Live | Guests can open the link. Draft events give a "not found" page. |
| Browse all | Guests can see every photo. Turn it off for private events: guests then only see photos they appear in, and must use the live camera (uploading a picture is disabled). |
| Offer originals | Guests can also download the original camera file (RAW or full video), streamed from Drive. |
| Match strictness | Left gives more matches, right gives fewer mistakes. |
| Delete face data after | Number of days after the event date (default 90). Leave it empty to keep face data. |

**Accuracy.** On a test set of 40 public face photos of 5 people, the default setting gave 99.3% precision and 100% recall: almost every match was correct, and no real match was missed. Results get worse for tiny or blurry faces in the background.

**Supported files**
- Photos: JPG, PNG, HEIC, WebP, TIFF, and RAW (CR2, CR3, NEF, ARW, DNG, RAF, ORF, RW2).
- Videos: MP4, MOV, MTS, AVI, MKV and more. For videos, one frame per second is checked for faces.
- Files that can't be read are listed on the event page. They don't stop the scan.

## Setting up (about 30 minutes, one time)

**Easiest way:** follow [docs/SERVER-SETUP.md](docs/SERVER-SETUP.md). After you rent a server, one command installs everything for you. The steps below explain the same setup by hand.

### 1. A server
Any Linux cloud server with about 4 CPU cores, 8 GB of memory and 100 GB of disk works. For example DigitalOcean, Hetzner, AWS Lightsail or Hostinger VPS, for roughly ₹1,000–2,000 a month. Install Docker on it, and point a domain such as `photos.yourstudio.com` at the server's IP address.

That size handles an event of about 10,000 photos plus 3 hours of video overnight. Video is the slow part.

### 2. Google Cloud (free)
Go to <https://console.cloud.google.com> and create a project. Then:

1. **Enable the Google Drive API:** APIs & Services → Library → "Google Drive API" → Enable.
2. **Service account (reads your Drive folders):**
   - Go to APIs & Services → Credentials → Create credentials → Service account, and create it.
   - Open it → Keys → Add key → JSON. A `.json` file downloads.
   - Note its email address (`…@….iam.gserviceaccount.com`). You'll share event folders with this address.
3. **Guest sign-in (OAuth client):**
   - Go to APIs & Services → OAuth consent screen. Choose External, add your app name and email, and publish it.
   - Go to Credentials → Create credentials → OAuth client ID → Web application.
   - Under Authorized redirect URI, enter `https://photos.yourstudio.com/auth/callback`.
   - Copy the client ID and secret.

### 3. Install
```bash
git clone <this repo> facesearch && cd facesearch
mkdir -p secrets && cp ~/Downloads/your-service-account.json secrets/service-account.json
cp .env.example .env
docker compose build
docker compose run --rm app python -m facesearch hash-password   # type your admin password, copy the output
nano .env        # fill in BASE_URL, DOMAIN, SECRET_KEY, ADMIN_EMAIL, ADMIN_PASSWORD_HASH, GOOGLE_CLIENT_ID/SECRET
docker compose up -d
```
Open `https://photos.yourstudio.com/admin` and log in. HTTPS certificates are set up automatically by Caddy.

### 4. For each event
1. In Google Drive, right-click the event folder → Share, and add the service account email as **Viewer**.
2. In the portal, create the event, paste the folder link, and press **Scan**.
3. When the scan is done, tick **Live**, then share the link or QR code.

## Running locally (for testing)
```bash
pip install -e '.[test]'
bash scripts/download_models.sh
export SECRET_KEY=dev DEV_GUEST_LOGIN=1 ADMIN_EMAIL=me@test.local
export ADMIN_PASSWORD_HASH=$(python -m facesearch hash-password devpass)
python -m facesearch serve
```
To try it without Google Drive, set `LOCAL_SOURCE_ROOT=/path/to/events`. Put each event's files in a sub-folder there, and paste the sub-folder's name (at least 10 letters, digits, `_` or `-`) as the "Drive folder link".
With `DEV_GUEST_LOGIN=1` and no Google OAuth set up, guests get a simple test sign-in form. Never turn this on in production.

Tests:
```bash
python -m pytest
```
The real-face tests need public test photos: run `pip install pyarrow && python scripts/fetch_test_faces.py`. Without them, those tests are skipped.

## Privacy notes
Face data is sensitive personal data under India's DPDP Act and the GDPR.
- Guests must agree before their face is scanned.
- The selfie image is processed in memory and thrown away.
- Only a face code is kept, tied to that guest and that event.
- Guests can delete their face code from their results page.
- You can delete an event's face data at any time.
- Face data is deleted automatically after the retention period.

Mention the portal in your contracts or privacy policy.

## Project layout
```
facesearch/
  app.py            web app setup, background scan worker, retention timer
  routes_admin.py   studio admin pages
  routes_guest.py   guest pages, selfie search, media downloads
  faces.py          face detection and matching (OpenCV YuNet + SFace)
  indexer.py        scanning a folder, re-scan changes
  media.py          photo/RAW/HEIC decoding, video frames and transcoding
  sources.py        Google Drive (service account) and local folder sources
  search.py         matching a selfie against an event
  retention.py      automatic deletion of old face data
  templates/, static/
```
