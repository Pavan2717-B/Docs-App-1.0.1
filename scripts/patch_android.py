
import os
import re
from pathlib import Path

# Android project paths
manifest = Path("android/app/src/main/AndroidManifest.xml")
gradle = Path("android/app/build.gradle")

# 1. Camera permissions
s = manifest.read_text(encoding="utf-8")

if "android.permission.CAMERA" not in s:
    s = s.replace(
        "<application",
        '<uses-permission android:name="android.permission.CAMERA" />\n'
        '<uses-feature android:name="android.hardware.camera" '
        'android:required="false" />\n'
        "<application",
        1
    )
    manifest.write_text(s, encoding="utf-8")

# 2. Update version code
t = gradle.read_text(encoding="utf-8")
run = os.environ.get("RUN_NUMBER", "1")

t = re.sub(r'versionCode\s+\d+', 'versionCode ' + run, t, count=1)

# 3. Optional release signing
if os.environ.get("KS_PATH"):
    if "signingConfigs {" not in t:
        t += """
    
android {
    signingConfigs {
        release {
            storeFile file(System.getenv("KS_PATH"))
            storePassword System.getenv("KS_PASS")
            keyAlias System.getenv("KEY_ALIAS")
            keyPassword System.getenv("KEY_PASS")
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.release
        }
    }
}
"""
    gradle.write_text(t, encoding="utf-8")

# 4. Configure native Android immersive fullscreen
java_files = list(Path("android/app/src/main/java").rglob("MainActivity.java"))

if not java_files:
    kotlin_files = list(Path("android/app/src/main/java").rglob("MainActivity.kt"))
    if kotlin_files:
        raise RuntimeError(
            "MainActivity is Kotlin. Java MainActivity was not generated; "
            "Kotlin-specific patch is required."
        )

    package_match = re.search(
        r'applicationId\s+["\']([^"\']+)["\']', t
    )
    if not package_match:
        package_match = re.search(
            r'namespace\s+["\']([^"\']+)["\']', t
        )

    if not package_match:
        raise RuntimeError("Could not determine Android package name.")

    package = package_match.group(1)
    activity_dir = Path("android/app/src/main/java") / package.replace(".", "/")
    activity_dir.mkdir(parents=True, exist_ok=True)
    main = activity_dir / "MainActivity.java"

    main.write_text(
        f"""package {package};

import android.os.Bundle;
import android.view.View;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {{

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {{
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {{
            hideSystemUI();
        }}
    }}

    private void hideSystemUI() {{
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            | View.SYSTEM_UI_FLAG_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
        );
    }}
}}
""",
        encoding="utf-8"
    )
else:
    main = java_files[0]
    code = main.read_text(encoding="utf-8")

    if "IMMERSIVE_STICKY" not in code:
        imports = (
            "import android.view.View;\n"
        )
        if "import android.view.View;" not in code:
            code = code.replace(
                "package ",
                "package ",
                1
            )
            package_end = code.find(";") + 1
            code = code[:package_end] + "\n\n" + imports + code[package_end:]

        methods = """
    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            hideSystemUI();
        }
    }

    private void hideSystemUI() {
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            | View.SYSTEM_UI_FLAG_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
        );
    }
"""
        pos = code.rfind("}")
        code = code[:pos] + methods + code[pos:]
        main.write_text(code, encoding="utf-8")

print("Android immersive fullscreen configured successfully.")
print("Camera permission configured.")
print("Version code:", run)
print("Android patch completed.")
