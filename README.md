# Docs (Android)

1. Create a new GitHub repo and upload **everything in this folder** (keep `.github/workflows/build.yml`, `www/`, `assets/`, `scripts/`, `package.json`, `capacitor.config.json`).
2. Open the **Actions** tab -> "Build Docs Android" runs on every push (or press **Run workflow**).
3. When it finishes, open the run and download **Docs-debug-apk** (a zip containing `app-debug.apk`). Unzip and install on your phone.

## Play Store AAB (optional)
Create a keystore once (keep it safe, you need the same one for every update):
`keytool -genkey -v -keystore release.jks -alias docs -keyalg RSA -keysize 2048 -validity 10000`
Then `base64 -w0 release.jks` and add these repo secrets (Settings -> Secrets -> Actions):
`KEYSTORE_BASE64`, `STORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`.
The next run also produces **Docs-release** with a signed `.aab` and `.apk`.

App id: `com.docsapp.mobile` (change it in `capacitor.config.json` before publishing if you like).
