# Putting the photo portal online: step by step

This is the guide for **photos.fureveryouth.in**. It takes about 45 minutes, done once. There are 5 parts:

1. Rent a server
2. Point photos.fureveryouth.in at it
3. Google setup
4. Run the installer
5. Add the marathon photos

---

## Part 1: Rent a server (10 min)

Any provider that offers an **Ubuntu 24.04 "VPS"** works. Hostinger and DigitalOcean are easy, and both have servers in India.

- **Size:** at least **2 CPU cores and 8 GB memory** (4 cores makes scanning about twice as fast) (for example Hostinger "KVM 2", or DigitalOcean "8 GB / 4 CPUs"). Choose **50 GB of disk or more**.
- **Location:** India (Mumbai or Bangalore), so pages load fast for your runners.
- **Operating system:** **Ubuntu 24.04** (plain, without a control panel).
- **Password:** set a **root password** when asked, and save it.

When the server is ready, note its **IP address** (it looks like `203.0.113.25`).

## Part 2: Point photos.fureveryouth.in at the server (5 min)

Your domain's settings are at **GoDaddy**.

1. Log in to GoDaddy and go to **My Products → fureveryouth.in → DNS**.
2. Click **Add New Record** and fill it in:
   - **Type:** `A`
   - **Name:** `photos`
   - **Value:** your server's IP address
   - **TTL:** 1 hour
3. Click **Save**.

Your main website on Vercel is not affected; this only adds a new sub-address.

## Part 3: Google setup (15 min, free)

Go to <https://console.cloud.google.com> and sign in with the Google account that owns the event Drive folders.

1. **Create a project.** Use the project picker at the top, choose **New project**, name it `Furever Photos`, and click **Create**. Make sure the new project is selected.
2. **Turn on Google Drive.** Go to the menu **☰ → APIs & Services → Library**, search for **Google Drive API**, and click **Enable**.
3. **Create the service account** (this is what reads your Drive folders):
   1. Go to **APIs & Services → Credentials → + Create credentials → Service account**.
   2. Name it `photo-portal`, then click **Create and continue**, then **Done**.
   3. Click the new service account and open **Keys → Add key → Create new key → JSON → Create**. A `.json` file downloads; keep it safe.
4. **Set up the guest sign-in screen:**
   1. Go to **APIs & Services → OAuth consent screen**, and click **Get started** (or **Configure**).
   2. Fill in:
      - **App name:** `Furever Youth Photos`
      - **Support email:** your email
      - **Audience:** **External**
      - **Contact email:** your email
   3. Finish the steps, then click **Publish app** (under **Audience**) so anyone with a Google account can sign in.
5. **Create the sign-in keys:**
   1. Go to **APIs & Services → Credentials → + Create credentials → OAuth client ID**.
   2. Set **Application type** to **Web application** and **Name** to `Photo portal`.
   3. Under **Authorized redirect URIs**, add `https://photos.fureveryouth.in/auth/callback`.
   4. Click **Create**, then copy the **Client ID** and **Client secret** that appear.

## Part 4: Run the installer (10 min)

1. **Open a terminal on the server.**
   - **Hostinger:** in hPanel go to **VPS → Terminal** (it opens in the browser).
   - **Windows PowerShell:** run `ssh root@YOUR-SERVER-IP` and enter the root password.
2. **Paste this one line** and press Enter:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/parthgg/parthgg/claude/lucid-fermi-2qugtk/scripts/install-server.sh | sudo bash
   ```

3. **Answer the questions:**
   - **Web address:** press Enter to keep `photos.fureveryouth.in`.
   - **Name:** press Enter to keep `Furever Youth Foundation`.
   - **Admin login:** enter an email and a password (at least 10 characters). This is your login to the admin page.
   - **Google keys:** paste the Client ID and Client secret from Part 3, step 5.
   - **Service account key:** open the downloaded `.json` file in Notepad, copy everything, and paste it. Then press **Enter** and **Ctrl+D**.

At the end the installer prints your admin page address and the **service account email**. Copy that email; you'll need it in Part 5.

If it says the address doesn't point to the server yet, wait 10–30 minutes for the GoDaddy change from Part 2 to spread. The secure `https` connection then sets itself up.

## Part 5: Add the marathon photos

1. In Google Drive, make a folder such as `Marathon 2026 photos` and upload all photos and videos. Sub-folders are fine.
2. Right-click the folder, choose **Share**, and paste the **service account email** from Part 4 with **Viewer** access. Untick "Notify people" and click **Share**.
3. Open `https://photos.fureveryouth.in/admin` and log in.
4. Create an event: name `Your Run. Their Life. 2026`, date `2026-12-20`, and paste the Drive folder link. Click **Create event**.
5. Click **Scan**. A progress bar shows how far it has got. Photos take about a second each, and videos longer.
6. When the scan is done, tick **Live** and click **Save settings**.
7. Copy the **guest link** shown on the page. That link goes into the website's "Find my photos" button.

## Later

- **Update the portal:** run the same one-line installer again. Your settings and data are kept.
- **Settings file:** `/opt/facesearch/.env`. After editing it, run `cd /opt/facesearch && docker compose up -d`.
- **If something looks wrong:** run `cd /opt/facesearch && docker compose logs --tail 50 app`.
