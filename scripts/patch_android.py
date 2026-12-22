import os,re
m='android/app/src/main/AndroidManifest.xml'
s=open(m).read()
if 'android.permission.CAMERA' not in s:
    s=s.replace('<application','<uses-permission android:name="android.permission.CAMERA" />\n    <uses-feature android:name="android.hardware.camera" android:required="false" />\n    <application',1)
    open(m,'w').write(s)
g='android/app/build.gradle'
t=open(g).read()
run=os.environ.get('RUN_NUMBER','1')
t=re.sub(r'versionCode \d+','versionCode '+run,t,1)
if os.environ.get('KS_PATH'):
    t+='''
android {
    signingConfigs {
        release {
            storeFile file(System.getenv("KS_PATH"))
            storePassword System.getenv("KS_PASS")
            keyAlias System.getenv("KEY_ALIAS")
            keyPassword System.getenv("KEY_PASS")
        }
    }
    buildTypes { release { signingConfig signingConfigs.release } }
}
'''
open(g,'w').write(t)
print('patched')
