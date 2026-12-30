#!/usr/bin/env python3
"""BlockCraft X project news on the home screen.

The home screen carried two launcher-wide links: "project news", pointing at
the Amethyst wiki, and "community", pointing at the upstream Discord. This is
BlockCraft X's own build, so the community entry is removed and the news entry
now reads this project's GitHub repository: a tap opens the repository, a long
press opens the release list, and the line under the button shows the newest
release tag once the GitHub API answers.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

JAVA = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
RES = Path("app_pojavlauncher/src/main/res")
LAYOUT = RES / "layout/fragment_launcher.xml"
if not JAVA.is_dir() or not LAYOUT.is_file():
    raise SystemExit("Android source tree not found")


def replace_once(path, old, new, label):
    src = path.read_text(encoding="utf-8")
    if old not in src:
        raise SystemExit("%s anchor not found" % label)
    path.write_text(src.replace(old, new, 1), encoding="utf-8")


def add_strings(relative, entries):
    path = RES / relative
    src = path.read_text(encoding="utf-8")
    for name, value in entries.items():
        if 'name="%s"' % name in src:
            continue
        src = src.replace(
            "</resources>",
            '    <string name="%s">%s</string>\n</resources>' % (name, value),
            1,
        )
    path.write_text(src, encoding="utf-8")
    ET.parse(path)


add_strings("values/strings.xml", {
    "bcx_news_summary_loading": "Reading GitHub updates...",
    "bcx_news_summary_available": "Open source - tap for the latest build",
    "bcx_news_summary_release": "Latest release %1$s - %2$s",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_news_summary_loading": "正在读取 GitHub 更新…",
    "bcx_news_summary_available": "开源仓库 · 点按查看最新构建",
    "bcx_news_summary_release": "最新版本 %1$s · %2$s",
})

# ---------------------------------------------------------------- layout ----
layout_src = LAYOUT.read_text(encoding="utf-8")
if "project_news_summary" not in layout_src:
    old_block = """      <com.kdt.mcgui.LauncherMenuButton android:id="@+id/news_button"
       style="@style/LauncherMenuButton.Universal"
       android:layout_width="0dp" android:layout_weight="1"
       android:drawableStart="@drawable/bcx_ic_news" android:text="项目资讯" android:layout_marginEnd="5dp"/>
      <com.kdt.mcgui.LauncherMenuButton android:id="@+id/discord_button"
       style="@style/LauncherMenuButton.Universal"
       android:layout_width="0dp" android:layout_weight="1"
       android:drawableStart="@drawable/bcx_ic_community" android:text="社区" android:layout_marginStart="5dp"/>
     </LinearLayout>
"""
    new_block = """      <com.kdt.mcgui.LauncherMenuButton android:id="@+id/news_button"
       style="@style/LauncherMenuButton.Universal"
       android:layout_width="match_parent" android:layout_weight="1"
       android:drawableStart="@drawable/bcx_ic_news" android:text="项目资讯"/>
     </LinearLayout>
     <TextView android:id="@+id/project_news_summary"
      android:layout_width="match_parent" android:layout_height="wrap_content"
      android:layout_marginTop="4dp" android:paddingHorizontal="6dp"
      android:text="@string/bcx_news_summary_loading" android:textColor="#93A3B0"
      android:textSize="9sp"/>
"""
    replace_once(LAYOUT, old_block, new_block, "launcher layout news row")
    ET.parse(LAYOUT)

# ------------------------------------------------------------ news source ----
news_java = r'''package net.kdt.pojavlaunch.blockcraft;

import android.content.Context;
import android.util.Log;
import android.widget.TextView;

import net.kdt.pojavlaunch.R;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

/**
 * Ties the home screen news row to this project's GitHub repository.
 *
 * The row is not a feed: it shows the newest published release, which is the
 * only thing a player needs from the repository before installing anything.
 * The request runs off the main thread and every failure falls back to a
 * plain "tap to open" line, so a missing network never blocks the launcher.
 */
public final class BlockCraftProjectNews {
    public static final String REPOSITORY_URL = "https://github.com/zhaoxicong/BlockCraft-X-Android";
    public static final String RELEASES_URL = REPOSITORY_URL + "/releases";

    private static final String TAG = "BCXProjectNews";
    private static final String LATEST_RELEASE_API =
            "https://api.github.com/repos/zhaoxicong/BlockCraft-X-Android/releases/latest";

    private BlockCraftProjectNews() {}

    /** Fills the row with the latest release, or with the fallback line. */
    public static void bind(final TextView summary) {
        if (summary == null) return;
        final Context context = summary.getContext();
        summary.setText(R.string.bcx_news_summary_loading);
        new Thread(() -> {
            final String text = fetch(context);
            summary.post(() -> summary.setText(text));
        }, "bcx-project-news").start();
    }

    private static String fetch(Context context) {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection) new URL(LATEST_RELEASE_API).openConnection();
            connection.setConnectTimeout(6000);
            connection.setReadTimeout(6000);
            connection.setRequestProperty("Accept", "application/vnd.github+json");
            connection.setRequestProperty("User-Agent", "BlockCraftX-Android");
            if (connection.getResponseCode() != HttpURLConnection.HTTP_OK) {
                return context.getString(R.string.bcx_news_summary_available);
            }
            StringBuilder body = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(new InputStreamReader(
                    connection.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) body.append(line);
            }
            JSONObject release = new JSONObject(body.toString());
            String tag = release.optString("tag_name", "");
            String date = release.optString("published_at", "");
            if (date.length() >= 10) date = date.substring(0, 10);
            if (tag.isEmpty()) return context.getString(R.string.bcx_news_summary_available);
            return context.getString(R.string.bcx_news_summary_release, tag, date);
        } catch (Exception error) {
            Log.w(TAG, "Could not read the latest release", error);
            return context.getString(R.string.bcx_news_summary_available);
        } finally {
            if (connection != null) connection.disconnect();
        }
    }
}
'''
news_path = JAVA / "blockcraft/BlockCraftProjectNews.java"
news_path.parent.mkdir(parents=True, exist_ok=True)
news_path.write_text(news_java, encoding="utf-8")
for marker in ("class BlockCraftProjectNews", "REPOSITORY_URL", "RELEASES_URL", "public static void bind"):
    if marker not in news_java:
        raise SystemExit("project news source missing marker: %s" % marker)

# ------------------------------------------------------------ home screen ----
menu = JAVA / "fragments/MainMenuFragment.java"
menu_src = menu.read_text(encoding="utf-8")
if "BlockCraftProjectNews" not in menu_src:
    replace_once(
        menu,
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftPreflight;\n",
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftPreflight;\n"
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftProjectNews;\n",
        "home screen import",
    )
    replace_once(
        menu,
        "        Button mDiscordButton = view.findViewById(R.id.discord_button);\n",
        "",
        "home screen community lookup",
    )
    replace_once(
        menu,
        "        mDiscordButton.setOnClickListener(v -> Tools.openURL(requireActivity(), getString(R.string.discord_invite)));\n",
        "",
        "home screen community click",
    )
    replace_once(
        menu,
        "        mNewsButton.setOnClickListener(v -> Tools.openURL(requireActivity(), Tools.URL_HOME));",
        "        mNewsButton.setOnClickListener(v ->\n"
        "                Tools.openURL(requireActivity(), BlockCraftProjectNews.REPOSITORY_URL));",
        "home screen news click",
    )
    replace_once(
        menu,
        "        mNewsButton.setOnLongClickListener((v)->{\n"
        "            Tools.swapFragment(requireActivity(), GamepadMapperFragment.class, GamepadMapperFragment.TAG, null);\n"
        "            return true;\n"
        "        });",
        "        mNewsButton.setOnLongClickListener((v) -> {\n"
        "            Tools.openURL(requireActivity(), BlockCraftProjectNews.RELEASES_URL);\n"
        "            return true;\n"
        "        });",
        "home screen news long press",
    )
    replace_once(
        menu,
        "        mShareLogsButton.setOnClickListener((v) -> shareLog(requireContext()));\n",
        "        mShareLogsButton.setOnClickListener((v) -> shareLog(requireContext()));\n"
        "        BlockCraftProjectNews.bind(view.findViewById(R.id.project_news_summary));\n",
        "home screen news binding",
    )

menu_src = menu.read_text(encoding="utf-8")
for marker in ("BlockCraftProjectNews.bind(view.findViewById(R.id.project_news_summary))",
               "BlockCraftProjectNews.REPOSITORY_URL", "BlockCraftProjectNews.RELEASES_URL"):
    if marker not in menu_src:
        raise SystemExit("MainMenuFragment missing marker after patch: %s" % marker)
if "R.id.discord_button" in menu_src:
    raise SystemExit("community button still referenced after patch")

print("Applied BlockCraft X project news row and removed the community button.")
