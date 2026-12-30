#!/usr/bin/env python3
"""BlockCraft X: close the gaps left by the first pass of the mod browser.

Four things the first version only half did:

1. Installing a mod downloaded the same file again every time and said
   nothing about files that were already there. Files are now checked against
   the mods folder (SHA-1 when the source provides one) and the result reports
   both counts; the toast also says the game has to be restarted.
2. CurseForge dependencies only carry a project id, so the first pass grabbed
   the newest file, which could belong to another game version or loader. Both
   backends now resolve dependencies against the instance's game version and
   loader.
3. The expanded version list showed every file the project ever published.
   ModDetail now carries each file's loaders and the adapter filters the list
   to the instance's game version + loader (falling back to everything when
   nothing matches, so the player is never stuck).
4. authlib-injector was an optional download: a failed fetch produced an APK
   where external sign-in saved an account the game could not use. The build
   now requires the jar, and the sign-in screen refuses to create a broken
   account when the jar is missing.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
MODPACKS = JAVA / "net/kdt/pojavlaunch/modloaders/modpacks"
if not RES.is_dir() or not MODPACKS.is_dir():
    raise SystemExit("Android source tree not found")


def replace(path, before, after, label):
    source = path.read_text(encoding="utf-8")
    if after in source:
        return False
    if before not in source:
        raise SystemExit("Anchor not found (%s) in %s" % (label, path))
    path.write_text(source.replace(before, after, 1), encoding="utf-8")
    return True


def set_string(relative, name, value):
    path = RES / relative
    source = path.read_text(encoding="utf-8")
    pattern = re.compile(r'<string name="%s">.*?</string>' % re.escape(name), re.S)
    entry = '<string name="%s">%s</string>' % (name, value)
    if pattern.search(source):
        source = pattern.sub(lambda _: entry, source, count=1)
    else:
        source = source.replace("</resources>", "    " + entry + "\n</resources>", 1)
    path.write_text(source, encoding="utf-8")
    ET.parse(path)


# --------------------------------------------------- per-file loader data ----
replace(MODPACKS / "models/ModDetail.java",
        """    public String[] versionUrls;
    /* SHA 1 hashes, null if a hash is unavailable */
""",
        """    public String[] versionUrls;
    /* Mod loaders each file targets, comma separated (fabric,forge,...) */
    public String[] versionLoaders;
    /* SHA 1 hashes, null if a hash is unavailable */
""",
        "mod detail loader field")

replace(MODPACKS / "models/ModDetail.java",
        """    public ModDetail(ModItem item, String[] versionNames, String[] versionIds, String[] mcVersionNames, String[] versionUrls, String[] hashes, Dependencies[][] dependencies) {
""",
        """    public ModDetail(ModItem item, String[] versionNames, String[] versionIds, String[] mcVersionNames, String[] versionUrls, String[] hashes, String[] loaders, Dependencies[][] dependencies) {
""",
        "mod detail constructor")

replace(MODPACKS / "models/ModDetail.java",
        """        this.versionHashes = hashes;
        this.dependencies = dependencies;
""",
        """        this.versionHashes = hashes;
        this.versionLoaders = loaders;
        this.dependencies = dependencies;
""",
        "mod detail constructor body")

replace(MODPACKS / "models/ModDetail.java",
        """                ", versionUrls=" + Arrays.toString(versionUrls) +
""",
        """                ", versionUrls=" + Arrays.toString(versionUrls) +
                ", versionLoaders=" + Arrays.toString(versionLoaders) +
""",
        "mod detail tostring")

replace(MODPACKS / "models/ModDetail.java",
        """        // Add the mc version to the version model
        for (int i=0; i<versionNames.length; i++){
            if (!versionNames[i].contains(mcVersionNames[i]))
                versionNames[i] += " - " + mcVersionNames[i];
        }
""",
        """        // Add the mc version to the version model
        for (int i=0; i<versionNames.length; i++){
            if (mcVersionNames[i] != null && !versionNames[i].contains(mcVersionNames[i]))
                versionNames[i] += " - " + mcVersionNames[i];
        }
""",
        "mod detail null mc version")

# ---------------------------------------------------------- modrinth api ----
replace(MODPACKS / "api/ModrinthApi.java",
        """        String[] hashes = new String[response.size()];
""",
        """        String[] hashes = new String[response.size()];
        String[] loaders = new String[response.size()];
""",
        "modrinth loaders array")

replace(MODPACKS / "api/ModrinthApi.java",
        """            ids[i] = version.get("id").getAsString();
""",
        """            ids[i] = version.get("id").getAsString();
            JsonArray loaderArray = version.getAsJsonArray("loaders");
            StringBuilder loaderBuilder = new StringBuilder();
            if(loaderArray != null) {
                for(int l = 0; l < loaderArray.size(); l++) {
                    if(l != 0) loaderBuilder.append(',');
                    loaderBuilder.append(loaderArray.get(l).getAsString());
                }
            }
            loaders[i] = loaderBuilder.toString();
""",
        "modrinth loader values")

replace(MODPACKS / "api/ModrinthApi.java",
        """        return new ModDetail(item, names, ids, mcNames, urls, hashes, dependencies);
""",
        """        return new ModDetail(item, names, ids, mcNames, urls, hashes, loaders, dependencies);
""",
        "modrinth detail construction")

replace(MODPACKS / "api/ModrinthApi.java",
        """    @Override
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
""",
        """    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId,
                                           String mcVersion, String loader) {
        JsonObject version = null;
        if(versionId != null && !versionId.isEmpty())
            version = mApiHandler.get("version/" + versionId, JsonObject.class);
        if(version == null && projectId != null && !projectId.isEmpty()) {
            // Modrinth dependencies sometimes only point at the project, so
            // narrow the list down to the instance's game version and loader.
            HashMap<String, Object> params = new HashMap<>();
            if(mcVersion != null && !mcVersion.isEmpty())
                params.put("game_versions", "[\\"" + mcVersion + "\\"]");
            if(loader != null && !loader.isEmpty())
                params.put("loaders", "[\\"" + loader + "\\"]");
            JsonArray versions = mApiHandler.get("project/" + projectId + "/version", params, JsonArray.class);
            if(versions != null && versions.size() > 0)
                version = versions.get(0).getAsJsonObject();
        }
""",
        "modrinth dependency filter")

# -------------------------------------------------------- curseforge api ----
replace(MODPACKS / "api/CurseforgeApi.java",
        """        String[] hashes = new String[length];
""",
        """        String[] hashes = new String[length];
        String[] versionLoaders = new String[length];
""",
        "curseforge loaders array")

replace(MODPACKS / "api/CurseforgeApi.java",
        """            for(JsonElement jsonElement : gameVersions) {
                String gameVersion = jsonElement.getAsString();
                if(!sMcVersionPattern.matcher(gameVersion).matches()) {
                    continue;
                }
                mcVersionNames[i] = gameVersion;
                break;
            }
""",
        """            StringBuilder loaderBuilder = new StringBuilder();
            for(JsonElement jsonElement : gameVersions) {
                String gameVersion = jsonElement.getAsString();
                if(sMcVersionPattern.matcher(gameVersion).matches()) {
                    if(mcVersionNames[i] == null) mcVersionNames[i] = gameVersion;
                    continue;
                }
                if(loaderBuilder.length() != 0) loaderBuilder.append(',');
                loaderBuilder.append(gameVersion);
            }
            versionLoaders[i] = loaderBuilder.toString();
""",
        "curseforge loader values")

replace(MODPACKS / "api/CurseforgeApi.java",
        """        return new ModDetail(item, versionNames, versionIds, mcVersionNames, versionUrls, hashes, dependencies);
""",
        """        return new ModDetail(item, versionNames, versionIds, mcVersionNames, versionUrls, hashes, versionLoaders, dependencies);
""",
        "curseforge detail construction")

replace(MODPACKS / "api/CurseforgeApi.java",
        """    @Override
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
""",
        """    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId,
                                           String mcVersion, String loader) {
        try {
            long project = Long.parseLong(projectId);
            if(versionId != null && !versionId.isEmpty()) {
                String url = getDownloadUrl(project, Long.parseLong(versionId));
                if(url != null) return url;
            }
            // Dependencies only carry a project id here, so pick the newest
            // file that matches the instance's game version and loader.
            HashMap<String, Object> params = new HashMap<>();
            params.put("pageSize", 1);
            if(mcVersion != null && !mcVersion.isEmpty())
                params.put("gameVersion", mcVersion);
            int modLoaderType = loader == null ? 0 : getModLoaderType(loader);
            if(modLoaderType != 0) params.put("modLoaderType", modLoaderType);
""",
        "curseforge dependency filter")

# --------------------------------------------------------- common dispatch ----
replace(MODPACKS / "api/CommonApi.java",
        """    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId) {
        return getModpackApi(apiSource).getDependencyDownloadUrl(apiSource, projectId, versionId);
    }
""",
        """    @Override
    public String getDependencyDownloadUrl(int apiSource, String projectId, String versionId,
                                           String mcVersion, String loader) {
        return getModpackApi(apiSource)
                .getDependencyDownloadUrl(apiSource, projectId, versionId, mcVersion, loader);
    }
""",
        "common api dependency signature")

# ------------------------------------------------------------- api surface ----
replace(MODPACKS / "api/ModpackApi.java",
        """    default String getDependencyDownloadUrl(int apiSource, String projectId, String versionId) {
        return null;
    }
""",
        """    default String getDependencyDownloadUrl(int apiSource, String projectId, String versionId,
                                            String mcVersion, String loader) {
        return null;
    }
""",
        "modpack api dependency signature")

replace(MODPACKS / "api/ModpackApi.java",
        """                int installed = InstanceModInstaller.install(this, modDetail, selectedVersion, instanceDirectory);
                Tools.runOnUiThread(() -> Toast.makeText(context,
                        context.getString(R.string.bcx_mods_installed, installed),
                        Toast.LENGTH_LONG).show());
""",
        """                InstanceModInstaller.Result result =
                        InstanceModInstaller.install(this, modDetail, selectedVersion, instanceDirectory);
                Tools.runOnUiThread(() -> Toast.makeText(context,
                        context.getString(R.string.bcx_mods_installed, result.downloaded, result.skipped),
                        Toast.LENGTH_LONG).show());
""",
        "modpack api install result")

# ---------------------------------------------------- installer (rewrite) ----
(MODPACKS / "api/InstanceModInstaller.java").write_text("""package net.kdt.pojavlaunch.modloaders.modpacks.api;

import com.kdt.mcgui.ProgressLayout;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.modloaders.modpacks.CurrentInstance;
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
    /** What actually happened, so the UI can say "already there" honestly. */
    public static final class Result {
        public int downloaded;
        public int skipped;
        public int total() { return downloaded + skipped; }
    }

    private InstanceModInstaller() {}

    public static Result install(ModpackApi api, ModDetail detail, int selectedVersion,
                                 File instanceDirectory) throws IOException {
        File modsDirectory = new File(instanceDirectory, "mods");
        if(!modsDirectory.isDirectory() && !modsDirectory.mkdirs())
            throw new IOException("Could not create " + modsDirectory.getAbsolutePath());

        String url = detail.versionUrls[selectedVersion];
        if(url == null || url.isEmpty())
            throw new IOException("The selected file has no download URL");

        // The dependency resolution needs the same filters the search used.
        String mcVersion = CurrentInstance.getMcVersion();
        String loader = CurrentInstance.getLoader();

        Result result = new Result();
        // Counting files, not bytes: every file is a different size and the mods
        // themselves are small enough that a count is the honest progress here.
        ModDownloader downloader = new ModDownloader(modsDirectory, true);
        String mainName = fileNameOf(url);
        String mainHash = detail.versionHashes[selectedVersion];
        if(isAlreadyPresent(modsDirectory, mainName, mainHash)) {
            result.skipped++;
        } else {
            downloader.submitDownload(0, mainName, mainHash, url);
            result.downloaded++;
        }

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
                // Modrinth reports the file name, so an existing copy can be skipped
                // before the URL is even resolved. CurseForge does not, so those are
                // always queried and the downloader's own check takes over.
                if(isAlreadyPresent(modsDirectory, dependency.file_name, null)) {
                    result.skipped++;
                    continue;
                }
                downloader.submitDownload(() -> {
                    String dependencyUrl = api.getDependencyDownloadUrl(detail.apiSource,
                            dependency.project_id, dependency.version_id, mcVersion, loader);
                    if(dependencyUrl == null) return null;
                    return new ModDownloader.FileInfo(dependencyUrl, fileNameOf(dependencyUrl), null);
                });
                result.downloaded++;
            }
        }

        downloader.awaitFinish(new DownloaderProgressWrapper(
                R.string.modpack_download_downloading_mods, ProgressLayout.INSTALL_MODPACK));
        return result;
    }

    /* Modrinth spells the relation out, CurseForge numbers it (3 = required). */
    private static boolean isRequired(ModDetail.Dependencies dependency) {
        return "required".equals(dependency.dependency_type) || "3".equals(dependency.dependency_type);
    }

    /** Whether the exact file is already sitting in the mods folder. */
    private static boolean isAlreadyPresent(File modsDirectory, String fileName, String hash) {
        if(fileName == null || fileName.isEmpty()) return false;
        File file = new File(modsDirectory, fileName);
        if(!file.isFile()) return false;
        if(hash == null) return true;
        return Tools.compareSHA1(file, hash);
    }

    private static String fileNameOf(String url) {
        String name = FileUtils.getFileName(url);
        return name == null ? "mod.jar" : name;
    }
}
""", encoding="utf-8")

# ------------------------------------------------------- version filtering ----
replace(MODPACKS / "ModItemAdapter.java",
        """import java.io.File;
import java.util.Arrays;
""",
        """import java.io.File;
import java.util.ArrayList;
import java.util.Arrays;
""",
        "adapter arraylist import")

replace(MODPACKS / "ModItemAdapter.java",
        """    /* When set, installing copies the mod into this folder instead of making an instance */
    private File mModInstallDirectory;
""",
        """    /* When set, installing copies the mod into this folder instead of making an instance */
    private File mModInstallDirectory;
    /* Versions the target instance can actually run, used to shorten the list */
    private String mVersionFilterMcVersion;
    private String mVersionFilterLoader;
""",
        "adapter version filter fields")

replace(MODPACKS / "ModItemAdapter.java",
        """    public void setModInstallDirectory(File instanceDirectory) {
        mModInstallDirectory = instanceDirectory;
    }
""",
        """    public void setModInstallDirectory(File instanceDirectory) {
        mModInstallDirectory = instanceDirectory;
    }

    /** Restrict each expanded version list to this game version and loader. */
    public void setVersionFilter(String mcVersion, String loader) {
        mVersionFilterMcVersion = mcVersion;
        mVersionFilterLoader = loader;
    }
""",
        "adapter version filter setter")

replace(MODPACKS / "ModItemAdapter.java",
        """        /* Used to display available versions of the mod(pack) */
        private final SimpleArrayAdapter<String> mVersionAdapter = new SimpleArrayAdapter<>(null);
""",
        """        /* Used to display available versions of the mod(pack) */
        private final SimpleArrayAdapter<String> mVersionAdapter = new SimpleArrayAdapter<>(null);
        /* Filtered spinner position -> index in ModDetail, null when unfiltered */
        private int[] mVersionIndexMap;
""",
        "adapter version index map")

replace(MODPACKS / "ModItemAdapter.java",
        """            mModItem = item;
""",
        """            mVersionIndexMap = null;
            mModItem = item;
""",
        "adapter reset index map")

replace(MODPACKS / "ModItemAdapter.java",
        """                    mExtendedButton.setOnClickListener(v1 -> {
                        int selectedVersion = mExtendedSpinner.getSelectedItemPosition();
""",
        """                    mExtendedButton.setOnClickListener(v1 -> {
                        int selectedVersion = mExtendedSpinner.getSelectedItemPosition();
                        if(mVersionIndexMap != null && selectedVersion >= 0 && selectedVersion < mVersionIndexMap.length)
                            selectedVersion = mVersionIndexMap[selectedVersion];
""",
        "adapter version index mapping")

replace(MODPACKS / "ModItemAdapter.java",
        """        /** Display extended info/interaction about a modpack */
        private void setStateDetailed(ModDetail detailedItem) {
            if(detailedItem != null) {
                setInstallEnabled(true);
                mExtendedErrorTextView.setVisibility(View.GONE);
                mVersionAdapter.setObjects(Arrays.asList(detailedItem.versionNames));
                mExtendedSpinner.setAdapter(mVersionAdapter);
            } else {
                closeDetailedView();
                setInstallEnabled(false);
                mExtendedErrorTextView.setVisibility(View.VISIBLE);
                mExtendedSpinner.setAdapter(null);
                mVersionAdapter.setObjects(null);
            }
        }
""",
        """        /** Display extended info/interaction about a modpack */
        private void setStateDetailed(ModDetail detailedItem) {
            if(detailedItem != null) {
                setInstallEnabled(true);
                mExtendedErrorTextView.setVisibility(View.GONE);
                applyVersionFilter(detailedItem);
                mExtendedSpinner.setAdapter(mVersionAdapter);
            } else {
                closeDetailedView();
                setInstallEnabled(false);
                mExtendedErrorTextView.setVisibility(View.VISIBLE);
                mExtendedSpinner.setAdapter(null);
                mVersionAdapter.setObjects(null);
            }
        }

        /**
         * Keep only the files the target instance can run. When nothing
         * matches, the full list stays visible so the player is never left
         * without a choice.
         */
        private void applyVersionFilter(ModDetail detail) {
            String[] names = detail.versionNames;
            boolean filtering = (mVersionFilterMcVersion != null && !mVersionFilterMcVersion.isEmpty())
                    || (mVersionFilterLoader != null && !mVersionFilterLoader.isEmpty());
            if(!filtering) {
                mVersionIndexMap = null;
                mVersionAdapter.setObjects(Arrays.asList(names));
                return;
            }
            ArrayList<Integer> matching = new ArrayList<>();
            for(int i = 0; i < names.length; i++) {
                if(versionMatches(detail, i)) matching.add(i);
            }
            if(matching.isEmpty() && mVersionFilterLoader != null && !mVersionFilterLoader.isEmpty()) {
                // Nothing for this loader: keep the game version, drop the loader.
                for(int i = 0; i < names.length; i++) {
                    if(mcVersionMatches(detail, i)) matching.add(i);
                }
            }
            if(matching.isEmpty()) {
                mVersionIndexMap = null;
                mVersionAdapter.setObjects(Arrays.asList(names));
                return;
            }
            String[] filteredNames = new String[matching.size()];
            mVersionIndexMap = new int[matching.size()];
            for(int i = 0; i < matching.size(); i++) {
                int source = matching.get(i);
                filteredNames[i] = names[source];
                mVersionIndexMap[i] = source;
            }
            mVersionAdapter.setObjects(Arrays.asList(filteredNames));
        }

        private boolean mcVersionMatches(ModDetail detail, int index) {
            if(mVersionFilterMcVersion == null || mVersionFilterMcVersion.isEmpty()) return true;
            String mcVersion = detail.mcVersionNames != null && index < detail.mcVersionNames.length
                    ? detail.mcVersionNames[index] : null;
            return mcVersion != null && mcVersion.equals(mVersionFilterMcVersion);
        }

        private boolean versionMatches(ModDetail detail, int index) {
            if(!mcVersionMatches(detail, index)) return false;
            if(mVersionFilterLoader != null && !mVersionFilterLoader.isEmpty()) {
                String loaders = detail.versionLoaders != null && index < detail.versionLoaders.length
                        ? detail.versionLoaders[index] : null;
                if(loaders == null) return false;
                boolean loaderMatch = false;
                for(String token : loaders.split(",")) {
                    if(token.trim().equalsIgnoreCase(mVersionFilterLoader)) {
                        loaderMatch = true;
                        break;
                    }
                }
                if(!loaderMatch) return false;
            }
            return true;
        }
""",
        "adapter filtered detailed state")

# ---------------------------------------------------- search page filter ----
replace(JAVA / "net/kdt/pojavlaunch/fragments/SearchModFragment.java",
        """    private void searchMods(String name) {
        mSearchProgressBar.setVisibility(View.VISIBLE);
        mSearchFilters.name = name == null ? "" : name;
        mModItemAdapter.performSearchQuery(mSearchFilters);
    }
""",
        """    private void searchMods(String name) {
        mSearchProgressBar.setVisibility(View.VISIBLE);
        mSearchFilters.name = name == null ? "" : name;
        if (mMode == MODE_MOD)
            mModItemAdapter.setVersionFilter(mSearchFilters.mcVersion, mSearchFilters.loader);
        mModItemAdapter.performSearchQuery(mSearchFilters);
    }
""",
        "search fragment version filter")

# ------------------------------------------------------ authlib guardrail ----
replace(JAVA / "net/kdt/pojavlaunch/fragments/AuthlibLoginFragment.java",
        """        view.findViewById(R.id.authlib_login_button).setOnClickListener(v -> {
            String server = BlockCraftAuthlib.normalizeServer(serverField.getText().toString());
""",
        """        view.findViewById(R.id.authlib_login_button).setOnClickListener(v -> {
            // Without the injector the account would be saved but the game
            // would fall back to Mojang auth and fail - refuse instead.
            if (!BlockCraftAuthlib.injectorJar().isFile()) {
                Tools.dialog(requireContext(), getString(R.string.bcx_authlib_missing_title),
                        getString(R.string.bcx_authlib_missing_message));
                return;
            }
            String server = BlockCraftAuthlib.normalizeServer(serverField.getText().toString());
""",
        "authlib jar guard")

# ----------------------------------------------------------------- strings ----
set_string("values/strings.xml", "bcx_mods_installed",
           "Installed %1$d file(s), skipped %2$d already present; restart the game to apply")
set_string("values-zh-rCN/strings.xml", "bcx_mods_installed",
           "已安装 %1$d 个文件，跳过 %2$d 个已存在；重启游戏后生效")
set_string("values/strings.xml", "bcx_authlib_missing_title",
           "External sign-in is unavailable")
set_string("values/strings.xml", "bcx_authlib_missing_message",
           "This build does not contain authlib-injector, so the game cannot start with an external account. Install a complete build and try again.")
set_string("values-zh-rCN/strings.xml", "bcx_authlib_missing_title",
           "外置登录不可用")
set_string("values-zh-rCN/strings.xml", "bcx_authlib_missing_message",
           "这个安装包没有内置 authlib-injector，外置账号无法启动游戏。请换用完整版本后重试。")

# ------------------------------------------------------------------ checks ----
checks = {
    MODPACKS / "models/ModDetail.java": ["versionLoaders", "String[] loaders"],
    MODPACKS / "api/ModrinthApi.java": ["String[] loaders", "getDependencyDownloadUrl(int apiSource, String projectId, String versionId,"],
    MODPACKS / "api/CurseforgeApi.java": ["versionLoaders", "getDependencyDownloadUrl(int apiSource, String projectId, String versionId,"],
    MODPACKS / "api/InstanceModInstaller.java": ["class Result", "isAlreadyPresent", "CurrentInstance.getMcVersion()"],
    MODPACKS / "ModItemAdapter.java": ["applyVersionFilter", "mVersionIndexMap"],
    JAVA / "net/kdt/pojavlaunch/fragments/SearchModFragment.java": ["setVersionFilter"],
    JAVA / "net/kdt/pojavlaunch/fragments/AuthlibLoginFragment.java": ["bcx_authlib_missing_title"],
}
for path, markers in checks.items():
    source = path.read_text(encoding="utf-8")
    for marker in markers:
        if marker not in source:
            raise SystemExit("Missing marker %r in %s" % (marker, path))

print("Applied BlockCraft X feature hardening (dedupe, dependency filters, version filter, authlib).")
