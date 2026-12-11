# Portfolio Backend — Coolify Deployment Guide

## Prerequisites

- A [Coolify](https://coolify.io) instance (self-hosted or cloud)
- A PostgreSQL or MySQL database (can be created in Coolify)
- Backend code pushed to a Git repository (GitHub, GitLab, etc.)

---

## Step 1 — Create the Database in Coolify

1. Go to your Coolify dashboard → **Projects** → select your project
2. Click **+ New Resource** → **Database** → **PostgreSQL** (recommended) or **MySQL**
3. Note the internal connection URL — it will look like:
   ```
   postgresql://postgres:PASSWORD@PROJECT_ID-db:5432/postgres
   ```
4. You'll use this as `DATABASE_URL` in Step 3

---

## Step 2 — Create the Backend Service

1. In the same project, click **+ New Resource** → **Application**
2. Select your Git repository and branch
3. Set **Base Directory** to: `/backend` (if backend and frontend are in the same repo)
4. Set **Build Pack** to: **Dockerfile**
5. Coolify will auto-detect the `Dockerfile` in the backend folder
6. Set **Ports Exposes** to: `8000`

---

## Step 3 — Set Environment Variables

Go to the service **Environment Variables** tab and add:

| Variable | Value | Required |
|---|---|---|
| `SECRET_KEY` | A long random string (use `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`) | **Yes** |
| `DEBUG` | `False` | **Yes** |
| `ALLOWED_HOSTS` | `your-api.yourdomain.com` | **Yes** |
| `DATABASE_URL` | `postgresql://USER:PASS@HOST:5432/DBNAME` (use the internal URL from Step 1) | **Yes** |
| `FRONTEND_URL` | `https://your-frontend.yourdomain.com` | **Yes** |
| `CORS_ALLOWED_ORIGINS` | `https://your-frontend.yourdomain.com` | **Yes** |
| `CLOUDINARY_URL` | `cloudinary://KEY:SECRET@CLOUD` (only if using Cloudinary for media) | No |
| `USE_R2_STORAGE` | `true` (use Cloudflare R2 for media — takes priority over Cloudinary) | No |
| `R2_ACCESS_KEY_ID` | R2 API token access key ID | Required if `USE_R2_STORAGE=true` |
| `R2_SECRET_ACCESS_KEY` | R2 API token secret | Required if `USE_R2_STORAGE=true` |
| `R2_BUCKET_NAME` | R2 bucket name | Required if `USE_R2_STORAGE=true` |
| `R2_ENDPOINT_URL` | `https://YOUR_ACCOUNT_ID.r2.cloudflarestorage.com` | Required if `USE_R2_STORAGE=true` |
| `R2_PUBLIC_URL` | Public bucket URL, e.g. `https://pub-xxxxx.r2.dev` or `https://media.yourdomain.com` | Required if `USE_R2_STORAGE=true` |
| `R2_REGION` | `auto` (default for R2) | No |
| `PUBLIC_API_URL` | `https://your-api.yourdomain.com` (helps build correct absolute media URLs for **local** storage) | Recommended |
| `DB_SSL_REQUIRE` | `true` or `false` (default: `false`) | No |
| `FORCE_HTTPS_MEDIA` | `true` (set if media URLs come out as http) | No |

---

## Step 4 — Configure Domain

1. Go to the **Domains** / **Settings** tab of the service
2. Add your domain: `your-api.yourdomain.com`
3. Enable **HTTPS** (Coolify handles Let's Encrypt automatically)

---

## Step 5 — Deploy

1. Click **Deploy** in Coolify
2. The Dockerfile will:
   - Install Python dependencies
   - Run `python manage.py migrate --noinput` (auto on every deploy)
   - Run `collectstatic`
   - Start Gunicorn on port 8000

---

## Step 6 — Create Superuser (First Time Only)

After the first deploy, open the service **Terminal** in Coolify and run:

```bash
python manage.py createsuperuser
```

---

## Step 7 — Seed Initial Data (Optional, fresh installs only)

On a brand-new, empty database only:

```bash
python manage.py populate_initial_content
```

> **Warning:** never run this with `--force` on a live site. `--force`
> deletes all existing skills, education, hero metrics, social links and
> projects, then reseeds them from `core/content_defaults.py`. Live content
> is managed in the admin panel, not by reseeding.

---

## Persistent Media Storage

Choose **one** of these options:

### Option A — Cloudflare R2 (recommended for production)

No Coolify volume mount needed. Files are stored in R2 and served from your public R2 URL.

1. In [Cloudflare Dashboard](https://dash.cloudflare.com) → **R2** → **Create bucket**
2. Open the bucket → **Settings** → enable **Public access**:
   - Use the default `*.r2.dev` subdomain, **or**
   - Connect a custom domain (e.g. `media.yourdomain.com`)
3. **R2** → **Manage R2 API Tokens** → **Create API token**
   - Permissions: **Object Read & Write**
   - Scope: your bucket
4. Copy:
   - Access Key ID → `R2_ACCESS_KEY_ID`
   - Secret Access Key → `R2_SECRET_ACCESS_KEY`
   - Account ID (from R2 overview) → used in endpoint URL
5. Set backend env vars in Coolify:

```env
USE_R2_STORAGE=true
R2_ACCESS_KEY_ID=your_access_key_id
R2_SECRET_ACCESS_KEY=your_secret_access_key
R2_BUCKET_NAME=your-bucket-name
R2_ENDPOINT_URL=https://YOUR_ACCOUNT_ID.r2.cloudflarestorage.com
R2_PUBLIC_URL=https://pub-xxxxx.r2.dev
R2_REGION=auto
```

Replace `YOUR_ACCOUNT_ID` with your Cloudflare account ID.  
Replace `R2_PUBLIC_URL` with your r2.dev URL or custom media domain.

After deploy, uploaded images return URLs like:

```text
https://pub-xxxxx.r2.dev/profiles/your-image.png
```

You do **not** need `PUBLIC_API_URL` or a volume mount when R2 is enabled.

---

### Option B — Local disk (default)

If you are **not** using R2 or Cloudinary, add a **Volume Mount** in Coolify so uploaded files survive redeploys.

Use these exact values:

- `Type`: `Volume Mount`
- `Name`: `portfolio-backend-media`
- `Source Path`: leave empty if Coolify allows it, or keep the default Docker-managed volume path
- `Destination Path`: `/app/media`

Important:

- The only really important field here is `Destination Path = /app/media`
- Do **not** use `/tmp/root`
- Do **not** mount to `/app` or `/root`
- Do **not** use `File Mount`, `Host File Mount`, or `Directory Mount` for this case

Step by step in Coolify:

1. Open your backend resource
2. Go to **Persistent Storage**
3. Click **Add**
4. Choose **Volume Mount**
5. Set `Name` to something like `portfolio-backend-media`
6. Set `Destination Path` to `/app/media`
7. Save
8. Redeploy the backend

After that, Django uploads stored with local media will persist across redeploys.

Also set this env var on the backend (local storage only):

```env
PUBLIC_API_URL=https://api.yourdomain.com
```

This makes the API return full image URLs like:

```text
https://api.yourdomain.com/api/media/profiles/your-image.png
```

---

### Option C — Cloudinary

Set `CLOUDINARY_URL` only (do **not** set `USE_R2_STORAGE`). R2 takes priority if both are set.

```env
CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME
```

---

## Media not showing on frontend?

1. **Redeploy backend** after pulling the latest code.
2. Confirm volume is mounted to **`/app/media`**.
3. Set backend env:
   ```env
   PUBLIC_API_URL=https://api.yourdomain.com
   ```
4. Test the new media URL format directly in browser:
   ```text
   https://api.yourdomain.com/api/media/profiles/your-image.png
   ```
   Old `/media/...` URLs also still work after redeploy.
5. **Re-upload the image** in admin if the file was uploaded before the volume was mounted.
6. In Coolify backend terminal, verify the file exists:
   ```bash
   ls -la /app/media/profiles/
   ```

If `ls` shows your file but the URL still 404s, share the exact filename from `ls` and the URL from the API response.

---

## Health Check (Optional)

You can set the health check URL in Coolify to:

```
/api/profile/public/
```

This endpoint is public and returns a JSON response.

---

## Updating

Push to your Git branch → Coolify auto-deploys (if auto-deploy is enabled) or click **Deploy** manually.
