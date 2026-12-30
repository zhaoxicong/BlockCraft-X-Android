#!/usr/bin/env python3
"""BlockCraft X custom skin for offline accounts.

A local account has no Minecraft profile, so the launcher never had a picture
for it: MinecraftAccount.getSkinFace() returned null for every local account.
This patch gives offline accounts a user-picked head, cropped through the same
CropperUtils flow the instance editor already uses.

Scope, stated plainly: this is the launcher-side head. A vanilla offline client
cannot change the in-game skin, because the skin is served by the authlib of
the session server. Changing that needs either an authlib-injector proxy or
CustomSkinLoader inside the instance -- separate work with its own download.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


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


# ------------------------------------------------------------------ screen ---
SKIN_BLOCK = """<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="20dp" android:gravity="center_vertical"
  android:orientation="horizontal">

  <ImageView android:id="@+id/login_skin_preview"
   android:layout_width="56dp" android:layout_height="56dp"
   android:background="@drawable/background_icon_edit"
   android:clipToOutline="true" android:scaleType="centerCrop"
   android:contentDescription="账号头像"/>

  <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:layout_marginStart="14dp" android:orientation="vertical">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="头像" android:textColor="@color/secondary_text" android:textSize="12sp"/>
   <Button android:id="@+id/login_skin_button"
    android:layout_width="wrap_content" android:layout_height="40dp"
    android:layout_marginTop="4dp" android:background="@drawable/bcx_tile"
    android:minHeight="0dp" android:minWidth="0dp" android:paddingHorizontal="16dp"
    android:stateListAnimator="@null" android:text="选择图片"
    android:textAllCaps="false" android:textColor="@color/bcx_accent"
    android:textSize="14sp"/>
  </LinearLayout>
 </LinearLayout>"""

patch_text("layout/fragment_local_login.xml", [(
    ' <EditText android:id="@+id/login_edit_email"',
    ' ' + SKIN_BLOCK + '\n\n <EditText android:id="@+id/login_edit_email"',
)])


# ------------------------------------------------------------ account model ---
patch_java("net/kdt/pojavlaunch/value/MinecraftAccount.java", [
    # Local accounts used to return null here, which is why every offline
    # account had a blank head in the picker.
    ("""    public Bitmap getSkinFace(){
        if(isLocal()) return null;
""",
     """    public Bitmap getSkinFace(){
        // Local accounts have no Minecraft profile to query, but the user can
        // still pick a head for them. See setCustomSkinFace.
"""),
    ("""    public static Bitmap getSkinFace(String username) {""",
     """    /** Stores a head picked by the user for an offline account. A local
     *  account has no profile to query, so this file is the only source. */
    public static void setCustomSkinFace(String username, Bitmap bitmap) {
        File out = new File(Tools.DIR_CACHE, username + ".png");
        try (FileOutputStream fos = new FileOutputStream(out)) {
            bitmap.compress(Bitmap.CompressFormat.PNG, 100, fos);
        } catch (IOException e) {
            Log.w("SkinLoader", "Could not save the custom skin face", e);
        }
    }

    public static Bitmap getSkinFace(String username) {"""),
])


# ---------------------------------------------------------------- the screen --
(JAVA / "net/kdt/pojavlaunch/fragments/LocalLoginFragment.java").write_text(
    """package net.kdt.pojavlaunch.fragments;

import android.content.Context;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.util.Log;
import android.view.View;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.Toast;

import androidx.activity.result.ActivityResultLauncher;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.extra.ExtraConstants;
import net.kdt.pojavlaunch.extra.ExtraCore;
import net.kdt.pojavlaunch.utils.CropperUtils;
import net.kdt.pojavlaunch.value.MinecraftAccount;

import java.io.File;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class LocalLoginFragment extends Fragment implements CropperUtils.CropperListener {
    public static final String TAG = "LOCAL_LOGIN_FRAGMENT";

    private final Pattern mUsernameValidationPattern;
    private EditText mUsernameEditText;
    private ImageView mSkinPreview;
    private Bitmap mSkinBitmap = null;
    private final ActivityResultLauncher<?> mCropperLauncher = CropperUtils.registerCropper(this, this);

    public LocalLoginFragment(){
        super(R.layout.fragment_local_login);
        mUsernameValidationPattern = Pattern.compile("^[a-zA-Z0-9_]*$");
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        // An offline account has no online profile by definition -- that is
        // the point of this screen. Never bounce the user back home.
        mUsernameEditText = view.findViewById(R.id.login_edit_email);
        mSkinPreview = view.findViewById(R.id.login_skin_preview);
        view.findViewById(R.id.login_skin_button)
                .setOnClickListener(v -> CropperUtils.startCropper(mCropperLauncher));

        view.findViewById(R.id.login_button).setOnClickListener(v -> {
            if(!checkEditText()) {
                Context context = v.getContext();
                Tools.dialog(context, context.getString(R.string.local_login_bad_username_title), context.getString(R.string.local_login_bad_username_text));
                return;
            }

            String username = mUsernameEditText.getText().toString();
            // The head is keyed by username, so it can be written before the
            // account json exists.
            if (mSkinBitmap != null) {
                MinecraftAccount.setCustomSkinFace(username, mSkinBitmap);
            }

            ExtraCore.setValue(ExtraConstants.MOJANG_LOGIN_TODO, new String[]{ username, "" });

            Tools.swapFragment(requireActivity(), MainMenuFragment.class, MainMenuFragment.TAG, null);
        });
    }

    @Override
    public void onCropped(Bitmap contentBitmap) {
        mSkinBitmap = contentBitmap;
        if (mSkinPreview != null) mSkinPreview.setImageBitmap(contentBitmap);
    }

    @Override
    public void onFailed(Exception exception) {
        Log.w(TAG, "Could not crop the selected image", exception);
        Context context = getContext();
        if (context != null) {
            Toast.makeText(context, "Could not read that image", Toast.LENGTH_SHORT).show();
        }
    }

    /** @return Whether the username is eligible to create an offline account */
    private boolean checkEditText(){

        String text = mUsernameEditText.getText().toString();

        Matcher matcher = mUsernameValidationPattern.matcher(text);
        return !(text.isEmpty()
                || text.length() < 3
                || text.length() > 16
                || !matcher.find()
                || new File(Tools.DIR_ACCOUNT_NEW + "/" + text + ".json").exists()
        );
    }
}
""",
    encoding="utf-8")

print("Applied BlockCraft X custom skin for offline accounts.")
