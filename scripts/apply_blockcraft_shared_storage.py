#!/usr/bin/env python3
"""Configure a player-visible shared game directory for BlockCraft X."""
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
    '    // Resolved by initStorageConstants after storage access has been checked.\n    public static String DIR_GAME_HOME = null;'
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
        // Android 10 (API 29) enforces scoped storage but does not grant the
        // broad filesystem access used by the public /games directory.
        // Keep API 29 on app-specific storage; API 30+ requests all-files access.
        if (SDK_INT == 29) {
            return ctx.getExternalFilesDir(null);
        }

        File externalRoot = Environment.getExternalStorageDirectory();
        File sharedRoot = new File(externalRoot, "games/BlockCraftX");
        File legacyRoot = ctx.getExternalFilesDir(null);

        // An explicit player selection always wins over compatibility fallback.
        String selectedPath = ctx.getSharedPreferences("blockcraft_storage", Context.MODE_PRIVATE)
                .getString("game_home", null);
        if (selectedPath != null && !selectedPath.trim().isEmpty()) {
            try {
                File selected = new File(selectedPath).getCanonicalFile();
                File publicRoot = externalRoot.getCanonicalFile();
                String publicPrefix = publicRoot.getPath() + File.separator;
                if (selected.getPath().startsWith(publicPrefix) && selected.isDirectory()
                        && selected.canRead() && selected.canWrite()) {
                    return selected;
                }
                Log.w("BlockCraftStorage", "Ignoring invalid or inaccessible selected game directory: " + selectedPath);
            } catch (IOException e) {
                Log.w("BlockCraftStorage", "Unable to validate selected game directory", e);
            }
        }

        // Preserve legacy data until the player explicitly chooses another directory.
        File sharedGame = new File(sharedRoot, ".minecraft");
        File legacyGame = legacyRoot == null ? null : new File(legacyRoot, ".minecraft");
        if (legacyGame != null && legacyGame.isDirectory()
                && !(sharedGame.isDirectory() && sharedGame.list() != null && sharedGame.list().length > 0)) {
            return legacyRoot;
        }
        return sharedRoot;
    }

    /** Persist a player-selected public filesystem directory for the next startup. */
    public static boolean setGameHomeDirectory(Context ctx, String path) {
        if (path == null || path.trim().isEmpty()) return false;
        try {
            File selected = new File(path).getCanonicalFile();
            File publicRoot = Environment.getExternalStorageDirectory().getCanonicalFile();
            String publicPrefix = publicRoot.getPath() + File.separator;
            if (!selected.getPath().startsWith(publicPrefix) || !selected.isDirectory()
                    || !selected.canRead() || !selected.canWrite()) return false;
            return ctx.getSharedPreferences("blockcraft_storage", Context.MODE_PRIVATE)
                    .edit().putString("game_home", selected.getPath()).commit();
        } catch (IOException e) {
            Log.w("BlockCraftStorage", "Unable to save selected game directory", e);
            return false;
        }
    }'''
)

activity = JAVA / "TestStorageActivity.java"
replace_once(
    activity,
    '''import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;''',
    '''import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;'''
)
replace_once(
    activity,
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
        } else if (Build.VERSION.SDK_INT >= 23 && Build.VERSION.SDK_INT < 29 && !isStorageAllowed(this)) {
            requestStoragePermission();
        } else {
            exit();
        }
    }

    private void requestAllFilesAccess() {
        waitingForAllFilesAccess = true;
        try {
            startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                    Uri.parse("package:" + getPackageName())));
        } catch (Exception first) {
            try {
                startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
            } catch (Exception second) {
                waitingForAllFilesAccess = false;
                Toast.makeText(this, "请在系统设置中允许 BlockCraft X 访问所有文件。", Toast.LENGTH_LONG).show();
            }
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (waitingForAllFilesAccess) {
            waitingForAllFilesAccess = false;
            if (Environment.isExternalStorageManager()) {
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
manifest = manifest.replace(anchor, anchor + '\n    <uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE" />', 1)
MANIFEST.write_text(manifest, encoding="utf-8")
ET.parse(MANIFEST)

for path in (tools, activity):
    source = path.read_text(encoding="utf-8")
    if source.count("{") != source.count("}"):
        raise SystemExit(f"Unbalanced braces after patch: {path}")

print("Configured shared /games/BlockCraftX storage and Android all-files access.")
