#!/usr/bin/env python3
"""Enable a player-visible shared Minecraft directory on Android 11+."""
from pathlib import Path
import xml.etree.ElementTree as ET

JAVA = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
MANIFEST = Path("app_pojavlauncher/src/main/AndroidManifest.xml")

def replace_once(path, old, new):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one patch anchor in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

tools = JAVA / "Tools.java"
replace_once(
    tools,
    '    public static String DIR_GAME_HOME = Environment.getExternalStorageDirectory().getAbsolutePath() + "/games/Amethyst";',
    '    // Resolved during initStorageConstants after storage access has been granted.\n    public static String DIR_GAME_HOME = null;'
)
replace_once(
    tools,
    '''    private static File getPojavStorageRoot(Context ctx) {
        if(SDK_INT >= 29) {
            return ctx.getExternalFilesDir(null);
        }else{
            return new File(Environment.getExternalStorageDirectory(),"games/Amethyst");
        }
    }''',
    '''    private static File getPojavStorageRoot(Context ctx) {
        File sharedRoot = new File(Environment.getExternalStorageDirectory(), "games/BlockCraftX");
        File legacyRoot = ctx.getExternalFilesDir(null);

        // Prefer an already-created shared directory. If an existing installation
        // has game data only in its old app-specific directory, keep using it:
        // never silently abandon or delete a player's existing worlds/mods.
        File sharedGame = new File(sharedRoot, ".minecraft");
        File legacyGame = legacyRoot == null ? null : new File(legacyRoot, ".minecraft");
        if (sharedGame.isDirectory() || legacyGame == null || !legacyGame.isDirectory()) {
            return sharedRoot;
        }
        return legacyRoot;
    }'''
)

test = JAVA / "TestStorageActivity.java"
replace_once(
    test,
    "import android.content.pm.PackageManager;\\nimport android.os.Build;",
    "import android.content.pm.PackageManager;\\nimport android.net.Uri;\\nimport android.os.Build;\\nimport android.provider.Settings;"
)
replace_once(
    test,
    '''    private final int REQUEST_STORAGE_REQUEST_CODE = 1;
    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if(Build.VERSION.SDK_INT >= 23 && Build.VERSION.SDK_INT < 29 && !isStorageAllowed(this)) requestStoragePermission();
        else exit();
    }''',
    '''    private final int REQUEST_STORAGE_REQUEST_CODE = 1;
    private boolean waitingForAllFilesAccess;

    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (Build.VERSION.SDK_INT >= 30) {
            if (!Environment.isExternalStorageManager()) requestAllFilesAccess();
            else exit();
        } else if (Build.VERSION.SDK_INT >= 23 && !isStorageAllowed(this)) {
            requestStoragePermission();
        } else {
            exit();
        }
    }

    private void requestAllFilesAccess() {
        waitingForAllFilesAccess = true;
        try {
            Intent intent = new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                    Uri.parse("package:" + getPackageName()));
            startActivity(intent);
        } catch (Exception ignored) {
            try {
                startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
            } catch (Exception e) {
                waitingForAllFilesAccess = false;
                Toast.makeText(this, "请在系统设置中允许 BlockCraft X 访问所有文件，然后重新打开应用。", Toast.LENGTH_LONG).show();
            }
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (waitingForAllFilesAccess) {
            waitingForAllFilesAccess = false;
            if (Build.VERSION.SDK_INT >= 30 && Environment.isExternalStorageManager()) {
                exit();
            } else {
                Toast.makeText(this, "需要允许文件访问权限才能使用共享游戏目录。", Toast.LENGTH_LONG).show();
            }
        }
    }'''
)

manifest = MANIFEST.read_text(encoding="utf-8")
anchor = '    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />'
if manifest.count(anchor) != 1:
    raise SystemExit("Manifest permission anchor not found uniquely")
manifest = manifest.replace(anchor, anchor + '\\n    <uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE" />', 1)
MANIFEST.write_text(manifest, encoding="utf-8")
ET.parse(MANIFEST)

# Validate that the patched Java source still has balanced structural braces
# at a coarse level; real Java compilation remains a separate build step.
for path in (tools, test):
    text = path.read_text(encoding="utf-8")
    if text.count("{") != text.count("}"):
        raise SystemExit(f"Unbalanced braces after patch: {path}")

print("Configured shared /games/BlockCraftX storage with legacy-data preservation and Android all-files access gate.")
