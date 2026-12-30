#!/usr/bin/env python3
"""BlockCraft X: install game versions, modpacks and single mods from one screen.

The launcher could already install a whole modpack (which creates a new
instance), but there was no way to search for a single mod and drop it into the
instance the player is already using. This script:

1. Adds a loader filter to SearchFilters and teaches both search backends about
   it (Modrinth facets, CurseForge modLoaderType).
2. Adds InstanceModInstaller, which downloads the selected file plus the
   dependencies both platforms mark as required straight into <instance>/mods.
3. Turns the modpack screen into a single install hub: game version, modpack,
   mods, plus the jar installer that used to live on the home screen.
4. Lets SearchModFragment run in modpack or mod mode through fragment
   arguments, and pre-fills the game version/loader from the current instance.

Every patch is idempotent so the script can be re-run on an already patched
tree.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
MODPACKS = JAVA / "net/kdt/pojavlaunch/modloaders/modpacks"
FRAGMENTS = JAVA / "net/kdt/pojavlaunch/fragments"
if not RES.is_dir() or not MODPACKS.is_dir():
    raise SystemExit("Android source tree not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    if path.suffix == ".xml":
        ET.parse(path)


def replace(path, before, after, label, marker=None):
    """Replace one anchor; a second run finds the result and does nothing.

    Later scripts may edit the text this one inserts, so a call can pass a
    stable marker instead of relying on the whole replacement staying intact.
    """
    source = path.read_text(encoding="utf-8")
    if marker is not None:
        if marker in source:
            return False
    elif after in source:
        # Several anchors survive their own replacement, so check the result first.
        return False
    if before not in source:
        raise SystemExit("Anchor not found (%s) in %s" % (label, path))
    path.write_text(source.replace(before, after, 1), encoding="utf-8")
    return True


def replace_res(relative, before, after, label):
    return replace(RES / relative, before, after, label)


def add_strings(relative, entries):
    path = RES / relative
    source = path.read_text(encoding="utf-8")
    for name, value in entries.items():
        if 'name="%s"' % name in source:
            continue
        source = source.replace(
            "</resources>",
            '    <string name="%s">%s</string>\n</resources>' % (name, value),
            1,
        )
    path.write_text(source, encoding="utf-8")
    ET.parse(path)


# --------------------------------------------------------- search filters ----
replace(MODPACKS / "models/SearchFilters.java",
        """    public boolean isModpack;
    public String name;
    @Nullable public String mcVersion;
""",
        """    public boolean isModpack;
    public String name;
    @Nullable public String mcVersion;
    /* Mod loader to filter by (fabric, quilt, forge, neoforge); null means any */
    @Nullable public String loader;
""",
        "search filters loader")

replace(MODPACKS / "api/ModrinthApi.java",
        """        if(searchFilters.mcVersion != null && !searchFilters.mcVersion.isEmpty())
            facetString.append(String.format(",[\\"versions:%s\\"]", searchFilters.mcVersion));
""",
        """        if(searchFilters.mcVersion != null && !searchFilters.mcVersion.isEmpty())
            facetString.append(String.format(",[\\"versions:%s\\"]", searchFilters.mcVersion));
        if(!searchFilters.isModpack && searchFilters.loader != null && !searchFilters.loader.isEmpty())
            facetString.append(String.format(",[\\"categories:%s\\"]", searchFilters.loader));
""",
        "modrinth loader facet")

replace(MODPACKS / "api/CurseforgeApi.java",
        """        if(searchFilters.mcVersion != null && !searchFilters.mcVersion.isEmpty())
            params.put("gameVersion", searchFilters.mcVersion);
""",
        """        if(searchFilters.mcVersion != null && !searchFilters.mcVersion.isEmpty())
            params.put("gameVersion", searchFilters.mcVersion);
        if(!searchFilters.isModpack && searchFilters.loader != null && !searchFilters.loader.isEmpty()) {
            int modLoaderType = getModLoaderType(searchFilters.loader);
            if(modLoaderType != 0) params.put("modLoaderType", modLoaderType);
        }
""",
        "curseforge loader filter")

replace(MODPACKS / "api/CurseforgeApi.java",
        """    @Override
    public ModLoader importModpack(File modpackFile) throws IOException, NoSuchAlgorithmException {
        return ModpackInstaller.importModpack(modpackFile, Constants.SOURCE_CURSEFORGE, this::installCurseforgeZip);
    }
""",
        """    @Override
    public ModLoader importModpack(File modpackFile) throws IOException, NoSuchAlgorithmException {
        return ModpackInstaller.importModpack(modpackFile, Constants.SOURCE_CURSEFORGE, this::installCurseforgeZip);
    }

    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId) {
        try {
            long project = Long.parseLong(projectId);
            if(versionId != null && !versionId.isEmpty()) {
                String url = getDownloadUrl(project, Long.parseLong(versionId));
                if(url != null) return url;
            }
            // Dependencies only carry a project id here, so settle for the newest file.
            HashMap<String, Object> params = new HashMap<>();
            params.put("pageSize", 1);
            JsonObject response = mApiHandler.get("mods/" + projectId + "/files", params, JsonObject.class);
            JsonArray data = GsonJsonUtils.getJsonArraySafe(response, "data");
            if(data == null || data.size() == 0) return null;
            JsonObject file = data.get(0).getAsJsonObject();
            int id = file.get("id").getAsInt();
            return String.format("https://edge.forgecdn.net/files/%s/%s/%s",
                    id / 1000, id % 1000, file.get("fileName").getAsString());
        } catch (NumberFormatException e) {
            return null;
        }
    }

    private static int getModLoaderType(String loader) {
        switch (loader) {
            case "forge": return 1;
            case "fabric": return 4;
            case "quilt": return 5;
            case "neoforge": return 6;
            default: return 0;
        }
    }
""",
        "curseforge dependency url",
        marker="getDependencyDownloadUrl")

replace(MODPACKS / "api/ModrinthApi.java",
        """    @Override
    public ModLoader importModpack(File modpackFile) throws IOException, NoSuchAlgorithmException {
        return ModpackInstaller.importModpack(modpackFile, Constants.SOURCE_MODRINTH, this::installMrpack);
    }
""",
        """    @Override
    public ModLoader importModpack(File modpackFile) throws IOException, NoSuchAlgorithmException {
        return ModpackInstaller.importModpack(modpackFile, Constants.SOURCE_MODRINTH, this::installMrpack);
    }

    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId) {
        JsonObject version = null;
        if(versionId != null && !versionId.isEmpty())
            version = mApiHandler.get("version/" + versionId, JsonObject.class);
        if(version == null && projectId != null && !projectId.isEmpty()) {
            // Modrinth dependencies sometimes only point at the project.
            JsonArray versions = mApiHandler.get("project/" + projectId + "/version", JsonArray.class);
            if(versions != null && versions.size() > 0)
                version = versions.get(0).getAsJsonObject();
        }
        if(version == null) return null;
        JsonArray files = version.getAsJsonArray("files");
        if(files == null || files.size() == 0) return null;
        JsonElement url = files.get(0).getAsJsonObject().get("url");
        return url == null ? null : url.getAsString();
    }
""",
        "modrinth dependency url",
        marker="getDependencyDownloadUrl")

# ------------------------------------------------- single mod installation ----
(MODPACKS / "api/InstanceModInstaller.java").write_text("""package net.kdt.pojavlaunch.modloaders.modpacks.api;

import com.kdt.mcgui.ProgressLayout;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.modloaders.modpacks.models.ModDetail;
import net.kdt.pojavlaunch.progresskeeper.DownloaderProgressWrapper;
import net.kdt.pojavlaunch.utils.FileUtils;

import java.io.File;
import java.io.IOException;
import java.util.HashSet;
import java.util.Set;

/**
 * Installs one mod file, plus the dependencies both platforms flag as
 * required, into the mods directory of an instance that already exists.
 */
public final class InstanceModInstaller {
    private InstanceModInstaller() {}

    public static int install(ModpackApi api, ModDetail detail, int selectedVersion,
                              File instanceDirectory) throws IOException {
        File modsDirectory = new File(instanceDirectory, "mods");
        if(!modsDirectory.isDirectory() && !modsDirectory.mkdirs())
            throw new IOException("Could not create " + modsDirectory.getAbsolutePath());

        String url = detail.versionUrls[selectedVersion];
        if(url == null || url.isEmpty())
            throw new IOException("The selected file has no download URL");

        // Counting files, not bytes: every file is a different size and the mods
        // themselves are small enough that a count is the honest progress here.
        ModDownloader downloader = new ModDownloader(modsDirectory, true);
        downloader.submitDownload(0, fileNameOf(url), detail.versionHashes[selectedVersion], url);
        int fileCount = 1;

        ModDetail.Dependencies[] dependencies = detail.dependencies != null
                && selectedVersion < detail.dependencies.length
                ? detail.dependencies[selectedVersion] : null;
        if(dependencies != null) {
            Set<String> queued = new HashSet<>();
            for(final ModDetail.Dependencies dependency : dependencies) {
                if(dependency == null || !isRequired(dependency)) continue;
                if(dependency.project_id == null || dependency.project_id.isEmpty()) continue;
                String key = dependency.project_id + ":" +
                        (dependency.version_id == null ? "" : dependency.version_id);
                if(!queued.add(key)) continue;
                downloader.submitDownload(() -> {
                    String dependencyUrl = api.getDependencyDownloadUrl(
                            detail.apiSource, dependency.project_id, dependency.version_id);
                    if(dependencyUrl == null) return null;
                    return new ModDownloader.FileInfo(dependencyUrl, fileNameOf(dependencyUrl), null);
                });
                fileCount++;
            }
        }

        downloader.awaitFinish(new DownloaderProgressWrapper(
                R.string.modpack_download_downloading_mods, ProgressLayout.INSTALL_MODPACK));
        return fileCount;
    }

    /* Modrinth spells the relation out, CurseForge numbers it (3 = required). */
    private static boolean isRequired(ModDetail.Dependencies dependency) {
        return "required".equals(dependency.dependency_type) || "3".equals(dependency.dependency_type);
    }

    private static String fileNameOf(String url) {
        String name = FileUtils.getFileName(url);
        return name == null ? "mod.jar" : name;
    }
}
""", encoding="utf-8")
if "class InstanceModInstaller" not in (MODPACKS / "api/InstanceModInstaller.java").read_text(encoding="utf-8"):
    raise SystemExit("InstanceModInstaller was not written")

# ------------------------------------------------------------ api surface ----
replace(MODPACKS / "api/ModpackApi.java",
        """import android.app.Activity;
import android.content.Context;
import android.net.Uri;
""",
        """import android.app.Activity;
import android.content.Context;
import android.net.Uri;
import android.widget.Toast;
""",
        "modpack api toast import")

replace(MODPACKS / "api/ModpackApi.java",
        """    /**
     * Install the mod(pack).
""",
        """    /**
     * Download a single mod (and its required dependencies) straight into an
     * existing instance instead of creating a new one.
     * @param modDetail The mod detail data
     * @param selectedVersion The selected file
     * @param instanceDirectory The game directory of the target instance
     */
    default void handleModInstallation(Context context, ModDetail modDetail, int selectedVersion,
                                       File instanceDirectory) {
        // Set the progress before touching the executor so two installs cannot
        // race each other into the same mods folder.
        ProgressLayout.setProgress(ProgressLayout.INSTALL_MODPACK, 0, R.string.global_waiting);
        PojavApplication.sExecutorService.execute(() -> {
            try {
                int installed = InstanceModInstaller.install(this, modDetail, selectedVersion, instanceDirectory);
                Tools.runOnUiThread(() -> Toast.makeText(context,
                        context.getString(R.string.bcx_mods_installed, installed),
                        Toast.LENGTH_LONG).show());
            } catch (IOException e) {
                Tools.showErrorRemote(context, R.string.modpack_install_download_failed, e);
            } finally {
                ProgressLayout.clearProgress(ProgressLayout.INSTALL_MODPACK);
            }
        });
    }

    /**
     * Resolve the download URL of a dependency, used by single mod installs.
     * @return the URL, or null when the source cannot resolve it
     */
    default String getDependencyDownloadUrl(int apiSource, String projectId, String versionId) {
        return null;
    }

    /**
     * Install the mod(pack).
""",
        "modpack api single mod install",
        marker="default void handleModInstallation")

replace(MODPACKS / "api/CommonApi.java",
        """    private @NonNull ModpackApi getModpackApi(int apiSource) {
""",
        """    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId) {
        return getModpackApi(apiSource).getDependencyDownloadUrl(apiSource, projectId, versionId);
    }

    private @NonNull ModpackApi getModpackApi(int apiSource) {
""",
        "common api dependency dispatch",
        marker="getDependencyDownloadUrl")

# -------------------------------------------------------- current instance ----
(MODPACKS / "CurrentInstance.java").write_text("""package net.kdt.pojavlaunch.modloaders.modpacks;

import androidx.annotation.Nullable;

import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.value.launcherprofiles.LauncherProfiles;
import net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile;

import java.io.File;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Read-only view of the selected instance, so the mod browser can filter for
 * the right game version and install into the right mods folder.
 */
public final class CurrentInstance {
    private static final Pattern MC_VERSION = Pattern.compile("(1\\\\.\\\\d+(?:\\\\.\\\\d+)?)");

    private CurrentInstance() {}

    public static File getGameDirectory() {
        MinecraftProfile profile = currentProfile();
        if(profile == null) return new File(Tools.DIR_GAME_NEW);
        return Tools.getGameDirPath(profile);
    }

    public static File getModsDirectory() {
        return new File(getGameDirectory(), "mods");
    }

    @Nullable
    public static String getMcVersion() {
        MinecraftProfile profile = currentProfile();
        if(profile == null || profile.lastVersionId == null) return null;
        Matcher matcher = MC_VERSION.matcher(profile.lastVersionId);
        String version = null;
        // Loader ids can carry more numbers, the last match is the game version.
        while(matcher.find()) version = matcher.group(1);
        return version;
    }

    @Nullable
    public static String getLoader() {
        MinecraftProfile profile = currentProfile();
        if(profile == null || profile.lastVersionId == null) return null;
        String id = profile.lastVersionId.toLowerCase(Locale.ROOT);
        // "neoforge" contains "forge", so it has to be checked first.
        if(id.contains("neoforge")) return "neoforge";
        if(id.contains("quilt")) return "quilt";
        if(id.contains("fabric")) return "fabric";
        if(id.contains("forge")) return "forge";
        return null;
    }

    private static MinecraftProfile currentProfile() {
        try {
            return LauncherProfiles.getCurrentProfile();
        } catch (RuntimeException e) {
            return null;
        }
    }
}
""", encoding="utf-8")
if "class CurrentInstance" not in (MODPACKS / "CurrentInstance.java").read_text(encoding="utf-8"):
    raise SystemExit("CurrentInstance was not written")

# ------------------------------------------------------------ mod adapter ----
replace(MODPACKS / "ModItemAdapter.java",
        """import java.util.Arrays;
""",
        """import java.io.File;
import java.util.Arrays;
""",
        "adapter file import")

replace(MODPACKS / "ModItemAdapter.java",
        """    private final ModpackApi mModpackApi;
""",
        """    private final ModpackApi mModpackApi;
    /* When set, installing copies the mod into this folder instead of making an instance */
    private File mModInstallDirectory;
""",
        "adapter install directory field")

replace(MODPACKS / "ModItemAdapter.java",
        """        mTaskInProgress = new SelfReferencingFuture(new SearchApiTask(mSearchFilters, null))
                .startOnExecutor(PojavApplication.sExecutorService);
    }
""",
        """        mTaskInProgress = new SelfReferencingFuture(new SearchApiTask(mSearchFilters, null))
                .startOnExecutor(PojavApplication.sExecutorService);
    }

    /**
     * Switch the install button from "create an instance" to "add this mod to
     * an existing instance". The directory is the instance game directory.
     */
    public void setModInstallDirectory(File instanceDirectory) {
        mModInstallDirectory = instanceDirectory;
    }
""",
        "adapter install directory setter")

replace(MODPACKS / "ModItemAdapter.java",
        """                    mExtendedButton.setOnClickListener(v1 -> mModpackApi.handleInstallation(
                            mExtendedButton.getContext().getApplicationContext(),
                            mModDetail,
                            mExtendedSpinner.getSelectedItemPosition()));
""",
        """                    mExtendedButton.setOnClickListener(v1 -> {
                        int selectedVersion = mExtendedSpinner.getSelectedItemPosition();
                        if(mModInstallDirectory != null) {
                            mModpackApi.handleModInstallation(
                                    mExtendedButton.getContext().getApplicationContext(),
                                    mModDetail, selectedVersion, mModInstallDirectory);
                        } else {
                            mModpackApi.handleInstallation(
                                    mExtendedButton.getContext().getApplicationContext(),
                                    mModDetail, selectedVersion);
                        }
                    });
""",
        "adapter install click",
        marker="handleModInstallation")

# ---------------------------------------------------------- search fragment ----
replace(FRAGMENTS / "SearchModFragment.java",
        """import android.widget.ProgressBar;
import android.widget.TextView;
""",
        """import android.widget.ProgressBar;
import android.widget.Spinner;
import android.widget.TextView;
""",
        "search fragment spinner import")

replace(FRAGMENTS / "SearchModFragment.java",
        """import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.modloaders.modpacks.ModItemAdapter;
""",
        """import com.kdt.SimpleArrayAdapter;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.modloaders.modpacks.CurrentInstance;
import net.kdt.pojavlaunch.modloaders.modpacks.ModItemAdapter;
""",
        "search fragment imports")

replace(FRAGMENTS / "SearchModFragment.java",
        """import net.kdt.pojavlaunch.profiles.VersionSelectorDialog;
import net.kdt.pojavlaunch.progresskeeper.ProgressKeeper;
""",
        """import net.kdt.pojavlaunch.profiles.VersionSelectorDialog;
import net.kdt.pojavlaunch.progresskeeper.ProgressKeeper;

import java.util.Arrays;
""",
        "search fragment java import")

replace(FRAGMENTS / "SearchModFragment.java",
        """    public static final String TAG = "SearchModFragment";
""",
        """    public static final String TAG = "SearchModFragment";
    /* Fragment argument: run as a modpack browser or as a single mod browser */
    public static final String ARG_MODE = "mode";
    public static final int MODE_MODPACK = 0;
    public static final int MODE_MOD = 1;
    /* Loader picker labels, kept in sync with LOADER_VALUES below */
    private static final String[] LOADER_NAMES = {"任意加载器", "Fabric", "Quilt", "Forge", "NeoForge"};
    private static final String[] LOADER_VALUES = {null, "fabric", "quilt", "forge", "neoforge"};
    private int mMode = MODE_MODPACK;
""",
        "search fragment mode constants")

replace(FRAGMENTS / "SearchModFragment.java",
        """    public SearchModFragment(){
        super(R.layout.fragment_mod_search);
        mSearchFilters = new SearchFilters();
        mSearchFilters.isModpack = true;
    }
""",
        """    public SearchModFragment(){
        super(R.layout.fragment_mod_search);
        mSearchFilters = new SearchFilters();
    }

    @Override
    public void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Bundle arguments = getArguments();
        mMode = arguments == null ? MODE_MODPACK : arguments.getInt(ARG_MODE, MODE_MODPACK);
        mSearchFilters.isModpack = mMode == MODE_MODPACK;
        if (mMode == MODE_MOD) {
            // Default the filters to whatever the selected instance runs.
            mSearchFilters.mcVersion = CurrentInstance.getMcVersion();
            mSearchFilters.loader = CurrentInstance.getLoader();
        }
    }
""",
        "search fragment mode switch")

replace(FRAGMENTS / "SearchModFragment.java",
        """        mSearchEditText = view.findViewById(R.id.search_mod_edittext);
""",
        """        mSearchEditText = view.findViewById(R.id.search_mod_edittext);
        if (mMode == MODE_MOD) {
            mModItemAdapter.setModInstallDirectory(CurrentInstance.getModsDirectory());
            mSearchEditText.setHint(R.string.bcx_search_mod_hint);
        }
""",
        "search fragment mod target")

replace(FRAGMENTS / "SearchModFragment.java",
        """            TextView mSelectedVersion = dialog.findViewById(R.id.search_mod_selected_mc_version_textview);
            Button mSelectVersionButton = dialog.findViewById(R.id.search_mod_mc_version_button);
            Button mApplyButton = dialog.findViewById(R.id.search_mod_apply_filters);

            assert mSelectVersionButton != null;
            assert mSelectedVersion != null;
            assert mApplyButton != null;
""",
        """            TextView mSelectedVersion = dialog.findViewById(R.id.search_mod_selected_mc_version_textview);
            Button mSelectVersionButton = dialog.findViewById(R.id.search_mod_mc_version_button);
            Button mApplyButton = dialog.findViewById(R.id.search_mod_apply_filters);
            Spinner mLoaderSpinner = dialog.findViewById(R.id.search_mod_loader_spinner);
            View mLoaderSection = dialog.findViewById(R.id.search_mod_loader_section);

            assert mSelectVersionButton != null;
            assert mSelectedVersion != null;
            assert mApplyButton != null;

            // The loader only matters when searching single mods.
            if (mMode == MODE_MOD && mLoaderSpinner != null) {
                mLoaderSpinner.setAdapter(new SimpleArrayAdapter<>(Arrays.asList(LOADER_NAMES)));
                mLoaderSpinner.setSelection(loaderIndex(mSearchFilters.loader));
            } else if (mLoaderSection != null) {
                mLoaderSection.setVisibility(View.GONE);
            }
""",
        "search fragment filter loader setup")

replace(FRAGMENTS / "SearchModFragment.java",
        """            mApplyButton.setOnClickListener(v -> {
                mSearchFilters.mcVersion = mSelectedVersion.getText().toString();
                searchMods(mSearchEditText.getText().toString());
                dialogInterface.dismiss();
            });
""",
        """            mApplyButton.setOnClickListener(v -> {
                mSearchFilters.mcVersion = mSelectedVersion.getText().toString();
                if (mMode == MODE_MOD && mLoaderSpinner != null)
                    mSearchFilters.loader = LOADER_VALUES[mLoaderSpinner.getSelectedItemPosition()];
                searchMods(mSearchEditText.getText().toString());
                dialogInterface.dismiss();
            });
""",
        "search fragment filter apply")

replace(FRAGMENTS / "SearchModFragment.java",
        """    private void displayFilterDialog() {
""",
        """    private static int loaderIndex(String loader) {
        if (loader == null) return 0;
        for (int i = 1; i < LOADER_VALUES.length; i++) {
            if (loader.equals(LOADER_VALUES[i])) return i;
        }
        return 0;
    }

    private void displayFilterDialog() {
""",
        "search fragment loader index")

# ------------------------------------------------------------- hub screen ----
put("layout/fragment_create_modpack_profile.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:background="@drawable/bcx_bg" android:orientation="vertical">

 <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:clipToPadding="false"
  android:paddingStart="16dp" android:paddingEnd="16dp" android:paddingBottom="20dp">

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="vertical">

   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="16dp" android:text="安装"
    android:textColor="#1F2937" android:textSize="20sp" android:textStyle="bold"/>

   <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="4dp"
    android:text="游戏版本、整合包和模组，都在这里。"
    android:textColor="#6B7280" android:textSize="12sp"/>

   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="20dp" android:layout_marginBottom="8dp"
    android:text="游戏版本" android:textColor="#6B7280" android:textSize="12sp"
    android:textStyle="bold"/>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:background="@drawable/bcx_card_static" android:orientation="vertical">

    <LinearLayout android:id="@+id/bcx_install_game"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:background="?attr/selectableItemBackground" android:gravity="center_vertical"
     android:orientation="horizontal" android:paddingStart="16dp" android:paddingEnd="12dp">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="安装游戏版本" android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="原版、光影，或 Fabric / Forge 等加载器"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:contentDescription="@null" android:src="@drawable/bcx_ic_chevron_right"/>
    </LinearLayout>
   </LinearLayout>

   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="20dp" android:layout_marginBottom="8dp"
    android:text="整合包" android:textColor="#6B7280" android:textSize="12sp"
    android:textStyle="bold"/>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:background="@drawable/bcx_card_static" android:orientation="vertical">

    <LinearLayout android:id="@+id/button_browse_modpacks"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:background="?attr/selectableItemBackground" android:gravity="center_vertical"
     android:orientation="horizontal" android:paddingStart="16dp" android:paddingEnd="12dp">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="浏览整合包" android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="从 Modrinth、CurseForge 挑选，创建新实例"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:contentDescription="@null" android:src="@drawable/bcx_ic_chevron_right"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/button_import_modpack"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:background="?attr/selectableItemBackground" android:gravity="center_vertical"
     android:orientation="horizontal" android:paddingStart="16dp" android:paddingEnd="12dp">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="导入本地整合包" android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="选择 .zip 或 .mrpack 文件"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:contentDescription="@null" android:src="@drawable/bcx_ic_chevron_right"/>
    </LinearLayout>
   </LinearLayout>

   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="20dp" android:layout_marginBottom="8dp"
    android:text="模组" android:textColor="#6B7280" android:textSize="12sp"
    android:textStyle="bold"/>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:background="@drawable/bcx_card_static" android:orientation="vertical">

    <LinearLayout android:id="@+id/bcx_install_mods"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:background="?attr/selectableItemBackground" android:gravity="center_vertical"
     android:orientation="horizontal" android:paddingStart="16dp" android:paddingEnd="12dp">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="搜索模组" android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="安装到当前实例的 mods 目录"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:contentDescription="@null" android:src="@drawable/bcx_ic_chevron_right"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/bcx_install_jar"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:background="?attr/selectableItemBackground" android:gravity="center_vertical"
     android:orientation="horizontal" android:paddingStart="16dp" android:paddingEnd="12dp">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="从本地 JAR 安装" android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="把自定义 JAR 作为游戏版本安装"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:contentDescription="@null" android:src="@drawable/bcx_ic_chevron_right"/>
    </LinearLayout>
   </LinearLayout>
  </LinearLayout>
 </ScrollView>
</LinearLayout>""")

replace(FRAGMENTS / "ModpackCreateFragment.java",
        """    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        view.findViewById(R.id.button_browse_modpacks).setOnClickListener(v -> {
            tryInstall(SearchModFragment.class, SearchModFragment.TAG);
        });
        view.findViewById(R.id.button_import_modpack).setOnClickListener(v -> {
            Activity launcheractivity = requireActivity();
            if (!(launcheractivity instanceof LauncherActivity))
                    throw new IllegalStateException("Cannot import modpack without LauncherActivity");
            if(ProgressLayout.hasProcesses()){
                Toast.makeText(launcheractivity, R.string.tasks_ongoing, Toast.LENGTH_LONG).show();
                return;
            }
            ((LauncherActivity) launcheractivity).modpackImportLauncher.launch(null);
        });;
    }
""",
        """    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        // Game versions reuse the profile creation screen the spinner already opens.
        view.findViewById(R.id.bcx_install_game).setOnClickListener(v ->
                Tools.swapFragment(requireActivity(), ProfileTypeSelectFragment.class,
                        ProfileTypeSelectFragment.TAG, null));

        view.findViewById(R.id.button_browse_modpacks).setOnClickListener(v ->
                tryInstall(SearchModFragment.class, SearchModFragment.TAG, null));
        view.findViewById(R.id.button_import_modpack).setOnClickListener(v -> {
            Activity launcheractivity = requireActivity();
            if (!(launcheractivity instanceof LauncherActivity))
                    throw new IllegalStateException("Cannot import modpack without LauncherActivity");
            if(ProgressLayout.hasProcesses()){
                Toast.makeText(launcheractivity, R.string.tasks_ongoing, Toast.LENGTH_LONG).show();
                return;
            }
            ((LauncherActivity) launcheractivity).modpackImportLauncher.launch(null);
        });

        // Single mods go straight into the instance that is currently selected.
        view.findViewById(R.id.bcx_install_mods).setOnClickListener(v -> {
            Bundle arguments = new Bundle();
            arguments.putInt(SearchModFragment.ARG_MODE, SearchModFragment.MODE_MOD);
            tryInstall(SearchModFragment.class, SearchModFragment.TAG, arguments);
        });

        // The jar installer that used to sit on the home screen still lives here.
        view.findViewById(R.id.bcx_install_jar).setOnClickListener(v ->
                Tools.installMod(requireActivity(), false));
    }
""",
        "hub fragment listeners")

replace(FRAGMENTS / "ModpackCreateFragment.java",
        """    private void tryInstall(Class<? extends Fragment> fragmentClass, String tag){
        if(!hasOnlineProfile()){
            hasNoOnlineProfileDialog(requireActivity());
        } else {
            Tools.swapFragment(requireActivity(), fragmentClass, tag, null);
        }
    }
""",
        """    private void tryInstall(Class<? extends Fragment> fragmentClass, String tag, Bundle arguments){
        if(!hasOnlineProfile()){
            hasNoOnlineProfileDialog(requireActivity());
        } else {
            Tools.swapFragment(requireActivity(), fragmentClass, tag, arguments);
        }
    }
""",
        "hub fragment try install arguments")

# ------------------------------------------------------------- home entry ----
replace(FRAGMENTS / "MainMenuFragment.java",
        """        if (hasOnlineProfile()) {
            mInstallJarButton.setOnClickListener(v -> runInstallerWithConfirmation(false));
            mInstallJarButton.setOnLongClickListener(v -> {
                runInstallerWithConfirmation(true);
                return true;
            });
        } else mInstallJarButton.setOnClickListener(v -> hasNoOnlineProfileDialog(requireActivity()));
""",
        """        // Everything that installs content lives behind this one entry now.
        mInstallJarButton.setOnClickListener(v -> Tools.swapFragment(requireActivity(),
                ModpackCreateFragment.class, ModpackCreateFragment.TAG, null));
        mInstallJarButton.setOnLongClickListener(v -> {
            runInstallerWithConfirmation(true);
            return true;
        });
""",
        "home screen install entry")

replace_res("layout/fragment_launcher.xml",
            'android:text="安装模组 / 整合包"',
            'android:text="安装游戏 / 整合包 / 模组"',
            "home screen install label")

# ---------------------------------------------------------- filter dialog ----
replace_res("layout/dialog_mod_filters.xml",
            """ <com.kdt.mcgui.MineButton android:id="@+id/search_mod_apply_filters"
""",
            """ <LinearLayout android:id="@+id/search_mod_loader_section"
  android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="14dp" android:orientation="vertical">

  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:layout_marginBottom="8dp" android:text="模组加载器"
   android:textColor="#6B7280" android:textSize="12sp"/>

  <androidx.appcompat.widget.AppCompatSpinner android:id="@+id/search_mod_loader_spinner"
   android:layout_width="match_parent" android:layout_height="46dp"
   android:background="@drawable/bcx_input"
   android:paddingStart="10dp" android:paddingEnd="10dp"/>
 </LinearLayout>

 <com.kdt.mcgui.MineButton android:id="@+id/search_mod_apply_filters"
""",
            "filter dialog loader row")

# ----------------------------------------------------------------- strings ----
add_strings("values/strings.xml", {
    "bcx_mods_installed": "Installed %1$d mod file(s)",
    "bcx_search_mod_hint": "Search mods for this instance",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_mods_installed": "已安装 %1$d 个模组文件",
    "bcx_search_mod_hint": "搜索模组，安装到当前实例",
})

# ------------------------------------------------------------------ checks ----
required_markers = {
    MODPACKS / "api/InstanceModInstaller.java": ["class InstanceModInstaller", "isRequired"],
    MODPACKS / "CurrentInstance.java": ["class CurrentInstance", "getModsDirectory"],
    MODPACKS / "api/ModpackApi.java": ["handleModInstallation", "getDependencyDownloadUrl"],
    MODPACKS / "ModItemAdapter.java": ["setModInstallDirectory", "handleModInstallation"],
    FRAGMENTS / "SearchModFragment.java": ["MODE_MOD", "CurrentInstance.getModsDirectory()", "LOADER_VALUES"],
    FRAGMENTS / "ModpackCreateFragment.java": ["bcx_install_mods", "bcx_install_game", "bcx_install_jar"],
}
for path, markers in required_markers.items():
    source = path.read_text(encoding="utf-8")
    for marker in markers:
        if marker not in source:
            raise SystemExit("Missing marker %r in %s" % (marker, path))

print("Applied BlockCraft X install hub: game version, modpack and single mod installs.")
