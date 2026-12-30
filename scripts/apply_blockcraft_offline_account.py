#!/usr/bin/env python3
"""BlockCraft X offline accounts, FCL style.

An offline account already existed deep in the launcher, but two gates made it
unreachable for the people who need it most:

  1. SelectAuthFragment ran "you need a Java account" before opening the local
     login screen, so a fresh install could never get there.
  2. LocalLoginFragment swapped straight back to the home screen if no online
     account existed, so even reaching it was pointless.

On top of that, Tools.hasOnlineProfile() required a real Microsoft token, which
meant an offline account could not open game files or install a modpack.

This patch removes all three, so offline play behaves like it does in FCL:
pick a username, launch, everything else works. The two screens are rebuilt in
the design-system language as well.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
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


# ------------------------------------------------------------------- gates ---
# 1. An offline account counts as signed in. Otherwise the launcher keeps
#    telling offline players they need a Java account to touch their own files.
patch_java("net/kdt/pojavlaunch/Tools.java", [(
    """    public static boolean hasOnlineProfile(){
        for (MinecraftAccount accountToCheck : getAllProfiles()) {
            if (!accountToCheck.isLocal() && !accountToCheck.isDemo()) {
                return true;
            }
        }
        return false;
    }""",
    """    /** Whether a usable account exists. Offline (local) accounts count: they
     *  can browse game files, install modpacks and launch the game, which is
     *  what offline play is supposed to do. Only a machine with no account at
     *  all, or a demo profile, is treated as "not signed in". */
    public static boolean hasOnlineProfile(){
        for (MinecraftAccount accountToCheck : getAllProfiles()) {
            if (!accountToCheck.isDemo()) {
                return true;
            }
        }
        return false;
    }""",
)])

# 2. The account picker opens the offline screen directly instead of warning
#    first. There is nothing to warn about: this screen is the normal path for
#    anyone without a Microsoft account.
patch_java("net/kdt/pojavlaunch/fragments/SelectAuthFragment.java", [(
    "        mLocalButton.setOnClickListener(v -> hasNoOnlineProfileDialog(requireActivity(), () -> Tools.swapFragment(requireActivity(), LocalLoginFragment.class, LocalLoginFragment.TAG, null)));",
    "        // Offline accounts are first class, exactly like in FCL.\n"
    "        mLocalButton.setOnClickListener(v -> Tools.swapFragment(requireActivity(), LocalLoginFragment.class, LocalLoginFragment.TAG, null));",
)])

# 3. Stop bouncing the user off the offline screen when no online account is
#    configured -- that is the whole reason they are on it.
patch_java("net/kdt/pojavlaunch/fragments/LocalLoginFragment.java", [(
    """        // This is overkill but meh
        if (!hasOnlineProfile()){
            Tools.swapFragment(requireActivity(), MainMenuFragment.class, MainMenuFragment.TAG, null);
        }
        mUsernameEditText""",
    """        // An offline account has no online profile by definition -- that is
        // the point of this screen. Never bounce the user back home.
        mUsernameEditText""",
)])


# ------------------------------------------------------------------ screens ---
put("layout/fragment_select_auth_method.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app"
 android:paddingStart="20dp" android:paddingEnd="20dp" android:paddingTop="28dp">

 <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
  android:text="选择账号" android:textColor="@color/primary_text"
  android:textSize="20sp" android:textStyle="bold"/>

 <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="6dp" android:lineSpacingExtra="3dp"
  android:text="微软账号可以联机。离线账号只填一个用户名，单人与局域网都能用。"
  android:textColor="@color/secondary_text" android:textSize="12sp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="20dp" android:orientation="vertical"
  android:background="@drawable/bcx_surface">
  <Button android:id="@+id/button_microsoft_authentication"
   android:layout_width="match_parent" android:layout_height="56dp"
   android:background="?attr/selectableItemBackground"
   android:drawableEnd="@drawable/bcx_ic_chevron_right"
   android:gravity="center_vertical|start" android:minHeight="0dp" android:minWidth="0dp"
   android:paddingStart="16dp" android:paddingEnd="16dp"
   android:stateListAnimator="@null" android:text="微软账号"
   android:textAllCaps="false" android:textColor="@color/primary_text"
   android:textSize="15sp"/>
  <View android:layout_width="match_parent" android:layout_height="1dp"
   android:layout_marginStart="16dp" android:background="@color/divider"/>
  <Button android:id="@+id/button_local_authentication"
   android:layout_width="match_parent" android:layout_height="56dp"
   android:background="?attr/selectableItemBackground"
   android:drawableEnd="@drawable/bcx_ic_chevron_right"
   android:gravity="center_vertical|start" android:minHeight="0dp" android:minWidth="0dp"
   android:paddingStart="16dp" android:paddingEnd="16dp"
   android:stateListAnimator="@null" android:text="离线账号"
   android:textAllCaps="false" android:textColor="@color/primary_text"
   android:textSize="15sp"/>
 </LinearLayout>

 <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="10dp" android:paddingHorizontal="2dp"
  android:text="没有微软账号也能玩单人和局域网联机。"
  android:textColor="@color/bcx_text_muted" android:textSize="12sp"/>
</LinearLayout>""")

put("layout/fragment_local_login.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app"
 android:paddingStart="20dp" android:paddingEnd="20dp" android:paddingTop="28dp">

 <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
  android:text="离线账号" android:textColor="@color/primary_text"
  android:textSize="20sp" android:textStyle="bold"/>

 <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="6dp" android:lineSpacingExtra="3dp"
  android:text="用户名会作为游戏内名字。账号只保存在本机，不验证、不联网。"
  android:textColor="@color/secondary_text" android:textSize="12sp"/>

 <EditText android:id="@+id/login_edit_email"
  android:layout_width="match_parent" android:layout_height="52dp"
  android:layout_marginTop="20dp" android:background="@drawable/bcx_input"
  android:ems="10" android:hint="用户名，3-16 位字母、数字或下划线"
  android:imeOptions="flagNoExtractUi" android:importantForAutofill="no"
  android:inputType="textPersonName" android:maxLines="1"
  android:paddingHorizontal="14dp" android:textColor="@color/primary_text"
  android:textColorHint="@color/bcx_text_muted" android:textSize="15sp"/>

 <Button android:id="@+id/login_button"
  android:layout_width="match_parent" android:layout_height="52dp"
  android:layout_marginTop="14dp" android:background="@drawable/bcx_play"
  android:stateListAnimator="@null" android:text="开始游戏"
  android:textAllCaps="false" android:textColor="#FFFFFF" android:textSize="15sp"
  android:textStyle="bold"/>

 <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="12dp" android:paddingHorizontal="2dp"
  android:text="同一个用户名只能创建一次。想换名字就换一个。"
  android:textColor="@color/bcx_text_muted" android:textSize="12sp"/>
</LinearLayout>""")

print("Applied BlockCraft X offline accounts.")
