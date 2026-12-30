#!/usr/bin/env python3
"""BlockCraft X external sign-in (authlib-injector).

Why this exists: an offline account has no UUID, so the client cannot show a
custom skin -- the skin is handed out by authlib on the session server. The
only way to get a real in-game skin without a Mojang account is to rewrite the
auth endpoints inside the JVM with authlib-injector, pointed at an external
skin service (LittleSkin, etc). That is what FCL does.

What this patch adds:
  * BlockCraftAuthlib: a minimal Yggdrasil client (authenticate + profile pick)
    and the authlib-injector bootstrap helpers;
  * AuthlibLoginFragment + layout: server / email / password screen;
  * a third row in the account picker;
  * MinecraftAccount.authlibServer, so each account remembers its service;
  * -javaagent injection in JREUtils, next to the existing MioLibPatcher one;
  * component unpacking so the jar reaches the runtime;
  * an optional CI download for the jar itself.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


def new_java(relative, source):
    path = JAVA / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")


def new_xml(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)


def patch_text(relative, pairs):
    path = RES / relative
    source = path.read_text(encoding="utf-8")
    for before, after in pairs:
        if after in source:
            continue
        if before not in source:
            raise SystemExit("Pattern not found in %s: %s" % (relative, before))
        source = source.replace(before, after)
    path.write_text(source, encoding="utf-8")
    ET.parse(path)


def patch_java(relative, pairs):
    path = JAVA / relative
    source = path.read_text(encoding="utf-8")
    for before, after in pairs:
        if after in source:
            continue
        if before not in source:
            raise SystemExit("Java pattern not found in %s: %s" % (relative, before))
        source = source.replace(before, after)
    path.write_text(source, encoding="utf-8")


# ------------------------------------------------------------------ client ---
new_java("net/kdt/pojavlaunch/blockcraft/BlockCraftAuthlib.java", """
package net.kdt.pojavlaunch.blockcraft;

import android.content.Context;
import android.util.Log;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import net.kdt.pojavlaunch.PojavProfile;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.value.MinecraftAccount;

import java.io.BufferedReader;
import java.io.File;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

/**
 * Minimal Yggdrasil client plus the authlib-injector bootstrap.
 *
 * loading the injector as a java agent rewrites the auth endpoints inside the
 * JVM, so an external skin service can hand out both the identity and the
 * skin. Nothing here talks to Mojang.
 */
public final class BlockCraftAuthlib {
    private static final String TAG = "BlockCraftAuthlib";
    public static final String DEFAULT_SERVER = "https://littleskin.cn/api/yggdrasil";
    private static final String JAR_NAME = "authlib-injector.jar";

    private BlockCraftAuthlib() { }

    public static File injectorJar() {
        return new File(Tools.DIR_DATA + "/authlib_injector/" + JAR_NAME);
    }

    public static String normalizeServer(String input) {
        if (input == null) return null;
        String server = input.trim();
        if (server.isEmpty()) return null;
        while (server.endsWith("/")) {
            server = server.substring(0, server.length() - 1);
        }
        if (server.isEmpty()) return null;
        return server;
    }

    /** The service configured for the account that is about to be launched. */
    public static String currentServer(Context context) {
        MinecraftAccount account = PojavProfile.getCurrentProfileContent(context, null);
        if (account == null) return null;
        return normalizeServer(account.authlibServer);
    }

    public static final class Session {
        public final String accessToken;
        public final String clientToken;
        public final String uuid;
        public final String name;

        Session(String accessToken, String clientToken, String uuid, String name) {
            this.accessToken = accessToken;
            this.clientToken = clientToken;
            this.uuid = uuid;
            this.name = name;
        }
    }

    public static Session authenticate(String server, String email, String password) throws Exception {
        JsonObject agent = new JsonObject();
        agent.addProperty("name", "Minecraft");
        agent.addProperty("version", 1);

        JsonObject body = new JsonObject();
        body.add("agent", agent);
        body.addProperty("username", email);
        body.addProperty("password", password);
        body.addProperty("requestUser", false);

        JsonObject json = JsonParser.parseString(
                post(normalizeServer(server) + "/authserver/authenticate", body.toString()))
                .getAsJsonObject();

        if (!json.has("accessToken")) {
            throw new IllegalStateException("the service did not return an access token");
        }
        String accessToken = json.get("accessToken").getAsString();
        String clientToken = json.has("clientToken")
                ? json.get("clientToken").getAsString() : accessToken;

        JsonObject profile = null;
        if (json.has("selectedProfile") && json.get("selectedProfile").isJsonObject()) {
            profile = json.getAsJsonObject("selectedProfile");
        } else if (json.has("availableProfiles")) {
            JsonArray available = json.getAsJsonArray("availableProfiles");
            if (available.size() > 0 && available.get(0).isJsonObject()) {
                profile = available.get(0).getAsJsonObject();
            }
        }
        if (profile == null) {
            throw new IllegalStateException("this account owns no Minecraft character");
        }

        return new Session(accessToken, clientToken,
                profile.get("id").getAsString(), profile.get("name").getAsString());
    }

    private static String post(String endpoint, String payload) throws Exception {
        HttpURLConnection connection = (HttpURLConnection) new URL(endpoint).openConnection();
        connection.setRequestMethod("POST");
        connection.setConnectTimeout(15000);
        connection.setReadTimeout(15000);
        connection.setDoOutput(true);
        connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
        connection.setRequestProperty("Accept", "application/json");
        try (OutputStream out = connection.getOutputStream()) {
            out.write(payload.getBytes(StandardCharsets.UTF_8));
        }

        int code = connection.getResponseCode();
        InputStream stream = (code >= 200 && code < 300)
                ? connection.getInputStream() : connection.getErrorStream();
        StringBuilder builder = new StringBuilder();
        if (stream != null) {
            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(stream, StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    builder.append(line);
                }
            }
        }
        if (code < 200 || code >= 300) {
            Log.w(TAG, "authlib request failed: " + code + " " + builder);
            throw new IllegalStateException("the service returned " + code);
        }
        return builder.toString();
    }
}
""")


# ------------------------------------------------------------------ screen ---
new_xml("layout/fragment_authlib_login.xml", """<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:background="@color/background_app" android:fillViewport="true">

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="vertical"
  android:paddingStart="20dp" android:paddingEnd="20dp" android:paddingTop="28dp">

  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text="外置登录" android:textColor="@color/primary_text"
   android:textSize="20sp" android:textStyle="bold"/>

  <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginTop="6dp" android:lineSpacingExtra="3dp"
   android:text="用皮肤站账号登录，游戏内会显示该站的皮肤。需要填写皮肤站的 Yggdrasil API 地址。"
   android:textColor="@color/secondary_text" android:textSize="12sp"/>

  <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginTop="20dp" android:text="服务器地址"
   android:textColor="@color/secondary_text" android:textSize="12sp"/>
  <EditText android:id="@+id/authlib_server"
   android:layout_width="match_parent" android:layout_height="52dp"
   android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
   android:hint="https://littleskin.cn/api/yggdrasil"
   android:importantForAutofill="no" android:inputType="textUri" android:maxLines="1"
   android:paddingHorizontal="14dp" android:textColor="@color/primary_text"
   android:textColorHint="@color/bcx_text_muted" android:textSize="14sp"/>

  <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginTop="16dp" android:text="邮箱"
   android:textColor="@color/secondary_text" android:textSize="12sp"/>
  <EditText android:id="@+id/authlib_email"
   android:layout_width="match_parent" android:layout_height="52dp"
   android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
   android:importantForAutofill="no" android:inputType="textEmailAddress"
   android:maxLines="1" android:paddingHorizontal="14dp"
   android:textColor="@color/primary_text" android:textColorHint="@color/bcx_text_muted"
   android:textSize="14sp"/>

  <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginTop="16dp" android:text="密码"
   android:textColor="@color/secondary_text" android:textSize="12sp"/>
  <EditText android:id="@+id/authlib_password"
   android:layout_width="match_parent" android:layout_height="52dp"
   android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
   android:importantForAutofill="no" android:inputType="textPassword"
   android:maxLines="1" android:paddingHorizontal="14dp"
   android:textColor="@color/primary_text" android:textColorHint="@color/bcx_text_muted"
   android:textSize="14sp"/>

  <Button android:id="@+id/authlib_login_button"
   android:layout_width="match_parent" android:layout_height="52dp"
   android:layout_marginTop="20dp" android:background="@drawable/bcx_play"
   android:stateListAnimator="@null" android:text="登录"
   android:textAllCaps="false" android:textColor="#FFFFFF" android:textSize="15sp"
   android:textStyle="bold"/>

  <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginTop="12dp" android:lineSpacingExtra="3dp"
   android:text="密码只发送给你填写的服务器，不会经过本应用或 Mojang。"
   android:textColor="@color/bcx_text_muted" android:textSize="12sp"/>
 </LinearLayout>
</ScrollView>""")

new_java("net/kdt/pojavlaunch/fragments/AuthlibLoginFragment.java", """
package net.kdt.pojavlaunch.fragments;

import android.content.Context;
import android.os.Bundle;
import android.view.View;
import android.widget.EditText;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;

import com.kdt.mcgui.mcAccountSpinner;

import net.kdt.pojavlaunch.PojavApplication;
import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.blockcraft.BlockCraftAuthlib;
import net.kdt.pojavlaunch.value.MinecraftAccount;

public class AuthlibLoginFragment extends Fragment {
    public static final String TAG = "AUTHLIB_LOGIN_FRAGMENT";

    public AuthlibLoginFragment(){
        super(R.layout.fragment_authlib_login);
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        EditText serverField = view.findViewById(R.id.authlib_server);
        EditText emailField = view.findViewById(R.id.authlib_email);
        EditText passwordField = view.findViewById(R.id.authlib_password);

        serverField.setText(BlockCraftAuthlib.DEFAULT_SERVER);

        view.findViewById(R.id.authlib_login_button).setOnClickListener(v -> {
            String server = BlockCraftAuthlib.normalizeServer(serverField.getText().toString());
            String email = emailField.getText().toString().trim();
            String password = passwordField.getText().toString();
            if (server == null || email.isEmpty() || password.isEmpty()) {
                Toast.makeText(requireContext(), "Fill in the server, the email and the password", Toast.LENGTH_SHORT).show();
                return;
            }

            Toast.makeText(requireContext(), "Signing in...", Toast.LENGTH_SHORT).show();
            PojavApplication.sExecutorService.execute(() -> {
                try {
                    BlockCraftAuthlib.Session session = BlockCraftAuthlib.authenticate(server, email, password);

                    MinecraftAccount account = new MinecraftAccount();
                    account.username = session.name;
                    account.accessToken = session.accessToken;
                    account.clientToken = session.clientToken;
                    account.profileId = session.uuid;
                    account.authlibServer = server;
                    account.save();

                    Tools.runOnUiThread(() -> {
                        View spinner = requireActivity().findViewById(R.id.account_spinner);
                        if (spinner instanceof mcAccountSpinner) {
                            ((mcAccountSpinner) spinner).reloadFromFiles(session.name);
                        }
                        Tools.swapFragment(requireActivity(), MainMenuFragment.class, MainMenuFragment.TAG, null);
                    });
                } catch (Exception e) {
                    Context context = getContext();
                    if (context == null) return;
                    Tools.runOnUiThread(() -> Tools.showError(context, "Sign in failed", e));
                }
            });
        });
    }
}
""")


# ------------------------------------------------------------------ wiring ---
# Each account remembers which Yggdrasil service issued it. Old account files
# simply deserialize this as null and keep using Mojang.
patch_java("net/kdt/pojavlaunch/value/MinecraftAccount.java", [(
    "    public String skinFaceBase64;",
    "    public String skinFaceBase64;\n"
    "    // Non-null when this account came from an external Yggdrasil service.\n"
    "    public String authlibServer;",
)])

# The account spinner only refreshed on start-up; external sign-in creates an
# account while the launcher is already running.
patch_java("com/kdt/mcgui/mcAccountSpinner.java", [(
    "    public void removeCurrentAccount(){",
    """    /** Reload from disk and select an account by name, used after an
     *  external sign-in created one while the launcher was running. */
    public void reloadFromFiles(String selectUsername){
        reloadAccounts(true, 0);
        int index = mAccountList.indexOf(selectUsername);
        if (index > 0) setSelection(index);
    }

    public void removeCurrentAccount(){""",
)])

# Third entry in the account picker.
AUTHLIB_ROW = """  <Button android:id="@+id/button_authlib_authentication"
   android:layout_width="match_parent" android:layout_height="56dp"
   android:background="?attr/selectableItemBackground"
   android:drawableEnd="@drawable/bcx_ic_chevron_right"
   android:gravity="center_vertical|start" android:minHeight="0dp" android:minWidth="0dp"
   android:paddingStart="16dp" android:paddingEnd="16dp"
   android:stateListAnimator="@null" android:text="外置登录"
   android:textAllCaps="false" android:textColor="@color/primary_text"
   android:textSize="15sp"/>
  <View android:layout_width="match_parent" android:layout_height="1dp"
   android:layout_marginStart="16dp" android:background="@color/divider"/>"""

patch_text("layout/fragment_select_auth_method.xml", [(
    '  <Button android:id="@+id/button_local_authentication"',
    AUTHLIB_ROW + '\n  <Button android:id="@+id/button_local_authentication"',
)])

patch_java("net/kdt/pojavlaunch/fragments/SelectAuthFragment.java", [(
    "        mLocalButton.setOnClickListener",
    """        Button mAuthlibButton = view.findViewById(R.id.button_authlib_authentication);
        mAuthlibButton.setOnClickListener(v -> Tools.swapFragment(requireActivity(), AuthlibLoginFragment.class, AuthlibLoginFragment.TAG, null));

        mLocalButton.setOnClickListener""",
)])

# The jar has to reach the runtime before the JVM is started.
patch_java("net/kdt/pojavlaunch/tasks/AsyncAssetManager.java", [(
    '                unpackComponent(ctx, "MioLibPatcher", true);',
    """                unpackComponent(ctx, "MioLibPatcher", true);
                try {
                    unpackComponent(ctx, "authlib_injector", true);
                } catch (IOException e) {
                    Log.w("AsyncAssetManager", "authlib-injector not bundled, external sign-in will not apply skins");
                }""",
)])

patch_java("net/kdt/pojavlaunch/utils/JREUtils.java", [(
    "        if(LauncherPreferences.PREF_ARC_CAPES) {",
    """        // authlib-injector rewrites the auth endpoints inside the JVM, which is
        // the only way an external account gets a real in-game skin. Loaded
        // after MioLibPatcher, which insists on being the first agent.
        String authlibServer = net.kdt.pojavlaunch.blockcraft.BlockCraftAuthlib.currentServer(activity);
        if (authlibServer != null) {
            java.io.File authlibAgent = net.kdt.pojavlaunch.blockcraft.BlockCraftAuthlib.injectorJar();
            if (authlibAgent.isFile()) {
                userArgs.add("-javaagent:" + authlibAgent.getAbsolutePath() + "=" + authlibServer);
            } else {
                Logger.appendToLog("authlib-injector is missing, launching without the external skin service");
            }
        }

        if(LauncherPreferences.PREF_ARC_CAPES) {""",
)])

print("Applied BlockCraft X external sign-in.")
