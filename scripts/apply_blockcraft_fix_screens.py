#!/usr/bin/env python3
"""BlockCraft X: fix the account bar, the profile-type screen and offline login.

Three separate defects reported on device:

1. mcAccountSpinner painted a full-width teal line under the account bar. It
   is the Microsoft login progress bar, but its initial width was set to the
   whole control, and it was never reset after a login finished.
2. fragment_profile_type stacked nine match_parent MineButtons. MineButton
   forces its own teal gradient in init(), so every entry became a full-bleed
   green bar - nine of them, one under another.
3. fragment_local_login had no scroll container, so on a tall-but-short
   viewport the primary action was pushed off screen.

All view ids used by Java are preserved. The profile-type entries are plain
Views now; upstream binds them with findViewById(...).setOnClickListener(...)
and never casts, so the widget type is free to change.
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
    if path.suffix == ".xml":
        ET.parse(path)


def replace(relative, before, after):
    path = JAVA / relative
    if not path.exists():
        raise SystemExit(f"Expected file missing: {path}")
    source = path.read_text(encoding="utf-8")
    if before not in source:
        # Already patched in a previous run; keep the script idempotent.
        if after in source:
            return False
        raise SystemExit(f"Anchor not found in {path}")
    path.write_text(source.replace(before, after, 1), encoding="utf-8")
    return True


# --------------------------------------------------------- login bar ----
SPINNER = "com/kdt/mcgui/mcAccountSpinner.java"
# The bar used to start at full width, so it read as a permanent underline.
replace(SPINNER,
        "        if(mLoginBarWidth == -1) mLoginBarWidth = getWidth(); // Initial draw",
        "        if(mLoginBarWidth == -1) mLoginBarWidth = 0; // Hidden until a login starts")
# Clear it once the login resolves, otherwise it stays at full width forever.
replace(SPINNER,
        """        mAccountList.add(account.username);
        reloadAccounts(false, mAccountList.size() -1);
    };""",
        """        mAccountList.add(account.username);
        reloadAccounts(false, mAccountList.size() -1);
        setLoginBarWidth(0);
    };""")
replace(SPINNER,
        """        }else {
            Tools.showError(getContext(), errorMessage);
        }
        invalidate();
    };""",
        """        }else {
            Tools.showError(getContext(), errorMessage);
        }
        setLoginBarWidth(0);
        invalidate();
    };""")


# ------------------------------------------------------------- avatar ----
put("drawable/bcx_avatar.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
 <solid android:color="#ECEEF1"/>
 <stroke android:width="1dp" android:color="#DFE3E8"/>
</shape>""")


# -------------------------------------------------- profile type screen ----
# Nine teal bars became two grouped lists. Same ids, same click targets.
put("layout/fragment_profile_type.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg">

 <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:clipToPadding="false"
  android:paddingStart="16dp" android:paddingEnd="16dp"
  android:paddingBottom="20dp">

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="vertical">

   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="16dp"
    android:text="安装新游戏" android:textColor="#1F2937"
    android:textSize="20sp" android:textStyle="bold"/>

   <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="4dp"
    android:text="选择要创建的实例类型，之后还能再装模组。"
    android:textColor="#6B7280" android:textSize="12sp"/>

   <!-- Vanilla -->
   <TextView android:id="@+id/title_textview"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="20dp" android:layout_marginBottom="8dp"
    android:text="@string/create_profile_vanilla_like_versions"
    android:textColor="#6B7280" android:textSize="12sp" android:textStyle="bold"/>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical"
    android:background="@drawable/bcx_card_static">

    <LinearLayout android:id="@+id/vanilla_profile"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">

     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="@string/create_profile_vanilla"
       android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="只装游戏本体"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>

     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:id="@+id/view" android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/optifine_profile"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">

     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="@string/create_profile_optifine"
       android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="原版 + 光影与性能优化"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>

     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>
   </LinearLayout>

   <!-- Modded -->
   <TextView android:id="@+id/title_modded_textview"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="20dp" android:layout_marginBottom="8dp"
    android:text="@string/create_profile_modded_versions"
    android:textColor="#6B7280" android:textSize="12sp" android:textStyle="bold"/>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical"
    android:background="@drawable/bcx_card_static">

    <LinearLayout android:id="@+id/modded_profile_fabric"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="@string/modloader_dl_install_fabric"
       android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="轻量，模组生态最活跃"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/modded_profile_quilt"
     android:layout_width="match_parent" android:layout_height="56dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <TextView android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:text="@string/modloader_dl_install_quilt"
      android:textColor="#1F2937" android:textSize="14sp"/>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/modded_profile_forge"
     android:layout_width="match_parent" android:layout_height="56dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <TextView android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:text="@string/modloader_dl_install_forge"
      android:textColor="#1F2937" android:textSize="14sp"/>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/modded_profile_neoforge"
     android:layout_width="match_parent" android:layout_height="56dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <TextView android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:text="@string/modloader_dl_install_neoforge"
      android:textColor="#1F2937" android:textSize="14sp"/>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:id="@+id/view_modded" android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/modded_profile_modpack"
     android:layout_width="match_parent" android:layout_height="60dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:orientation="vertical">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="@string/modpack_install_button"
       android:textColor="#1F2937" android:textSize="14sp"/>
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:layout_marginTop="2dp" android:text="浏览平台整合包，或导入本地 .mrpack"
       android:textColor="#6B7280" android:textSize="12sp"/>
     </LinearLayout>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/modded_profile_lwjgl3ify"
     android:layout_width="match_parent" android:layout_height="56dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <TextView android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:text="@string/create_lwjgl3ify_profile"
      android:textColor="#1F2937" android:textSize="14sp"/>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>

    <View android:layout_width="match_parent" android:layout_height="1dp"
     android:layout_marginStart="16dp" android:background="#E6E8EB"/>

    <LinearLayout android:id="@+id/modded_profile_bta"
     android:layout_width="match_parent" android:layout_height="56dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="16dp" android:paddingEnd="12dp"
     android:background="?attr/selectableItemBackground">
     <TextView android:layout_width="0dp" android:layout_height="wrap_content"
      android:layout_weight="1" android:text="@string/create_bta_profile"
      android:textColor="#1F2937" android:textSize="14sp"/>
     <ImageView android:layout_width="16dp" android:layout_height="16dp"
      android:src="@drawable/bcx_ic_chevron_right" android:contentDescription="@null"/>
    </LinearLayout>
   </LinearLayout>
  </LinearLayout>
 </ScrollView>
</LinearLayout>""")


# ------------------------------------------------------- offline login ----
# Was: one non-scrolling column, so the action fell off the bottom edge.
# Now: scrolling form with the primary action pinned to the bottom.
put("layout/fragment_local_login.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg">

 <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:clipToPadding="false"
  android:paddingStart="20dp" android:paddingEnd="20dp">

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="vertical" android:paddingTop="20dp" android:paddingBottom="12dp">

   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="离线账号" android:textColor="#1F2937"
    android:textSize="20sp" android:textStyle="bold"/>

   <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="4dp" android:lineSpacingExtra="2dp"
    android:text="用户名会作为游戏内名字。账号只保存在本机，不验证、不联网。"
    android:textColor="#6B7280" android:textSize="12sp"/>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="20dp" android:gravity="center_vertical"
    android:orientation="horizontal">

    <ImageView android:id="@+id/login_skin_preview"
     android:layout_width="56dp" android:layout_height="56dp"
     android:background="@drawable/bcx_avatar"
     android:clipToOutline="true" android:scaleType="centerCrop"
     android:contentDescription="账号头像"/>

    <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
     android:layout_weight="1" android:layout_marginStart="14dp" android:orientation="vertical">
     <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
      android:text="头像" android:textColor="#1F2937" android:textSize="14sp"/>
     <TextView android:id="@+id/login_skin_button"
      android:layout_width="wrap_content" android:layout_height="32dp"
      android:layout_marginTop="2dp" android:gravity="center_vertical"
      android:text="选择图片" android:textColor="#2F7D8A" android:textSize="13sp"
      android:background="?attr/selectableItemBackground"/>
    </LinearLayout>
   </LinearLayout>

   <EditText android:id="@+id/login_edit_email"
    android:layout_width="match_parent" android:layout_height="52dp"
    android:layout_marginTop="20dp" android:background="@drawable/bcx_input"
    android:ems="10" android:hint="用户名，3-16 位字母、数字或下划线"
    android:imeOptions="flagNoExtractUi" android:importantForAutofill="no"
    android:inputType="textPersonName" android:maxLines="1"
    android:paddingStart="14dp" android:paddingEnd="14dp"
    android:textColor="#1F2937" android:textColorHint="#9CA3AF"
    android:textSize="15sp"/>

   <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="10dp" android:paddingStart="2dp"
    android:text="同一个用户名只能创建一次。想换名字就换一个。"
    android:textColor="#9CA3AF" android:textSize="12sp"/>
  </LinearLayout>
 </ScrollView>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="vertical"
  android:paddingStart="20dp" android:paddingEnd="20dp"
  android:paddingTop="8dp" android:paddingBottom="16dp">

  <Button android:id="@+id/login_button"
   android:layout_width="match_parent" android:layout_height="52dp"
   android:background="@drawable/bcx_play"
   android:stateListAnimator="@null" android:text="开始游戏"
   android:textAllCaps="false" android:textColor="#FFFFFF" android:textSize="15sp"
   android:textStyle="bold"/>
 </LinearLayout>
</LinearLayout>""")

print("Applied BlockCraft X fixes: login bar, profile types, offline login.")
