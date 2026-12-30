#!/usr/bin/env python3
"""BlockCraft X renderer picker fix.

The picker explains what this build does not ship, then lists what it can run.
Those two things were handed to AlertController as a message and as single
choice items - and AlertController shows one or the other, never both, so on
device the dialog opened with the explanation and no choices at all.

The message and the list are therefore assembled as a single view here, which
keeps the explanation for newcomers and makes every renderer (bundled and
plugin) reachable.
"""
from pathlib import Path

ROOT = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
if not ROOT.is_dir():
    raise SystemExit("Android source tree not found")


def replace_once(path, old, new, label):
    src = path.read_text(encoding="utf-8")
    if old not in src:
        raise SystemExit("%s anchor not found" % label)
    path.write_text(src.replace(old, new, 1), encoding="utf-8")


screen = ROOT / "prefs/screens/LauncherPreferencePerformanceFragment.java"
src = screen.read_text(encoding="utf-8")

if "ListView choices" not in src:
    for needed in ("import android.widget.ArrayAdapter;", "import android.widget.LinearLayout;",
                   "import android.widget.ListView;", "import android.widget.TextView;",
                   "import android.view.ViewGroup;"):
        if needed in src:
            continue
        replace_once(screen, "import android.widget.EditText;\n",
                     "import android.widget.EditText;\n" + needed + "\n",
                     "performance screen import %s" % needed)

    old_method = """    private void showRendererDialog() {
        Context context = requireContext();
        List<String> ids = BlockCraftRenderer.compatibleIds(context);
        String[] labels = new String[ids.size() + 1];
        labels[0] = getString(R.string.bcx_engine_renderer_default,
                BlockCraftRenderer.displayName(context, BlockCraftRenderer.DEFAULT_ID));
        String current = BlockCraftRenderer.currentId(context);
        int checked = 0;
        for (int i = 0; i < ids.size(); i++) {
            String id = ids.get(i);
            labels[i + 1] = getString(R.string.bcx_engine_renderer_item,
                    BlockCraftRenderer.displayName(context, id),
                    BlockCraftRenderer.backendLabel(context, id));
            if (id.equals(current)) checked = i + 1;
        }
        new AlertDialog.Builder(context)
                .setTitle(R.string.bcx_engine_renderer_title)
                .setMessage(rendererDialogMessage(context))
                .setSingleChoiceItems(labels, checked, (dialog, which) -> {
                    String chosen = which == 0 ? null : ids.get(which - 1);
                    boolean saved = BlockCraftRenderer.setCurrent(context, chosen);
                    Toast.makeText(context,
                            saved ? R.string.bcx_engine_renderer_applied
                                    : R.string.bcx_engine_renderer_failed,
                            Toast.LENGTH_LONG).show();
                    refreshRenderer();
                    dialog.dismiss();
                })
                .setNegativeButton(android.R.string.cancel, null)
                .show();
    }
"""
    new_method = """    private void showRendererDialog() {
        Context context = requireContext();
        List<String> ids = BlockCraftRenderer.compatibleIds(context);
        String[] labels = new String[ids.size() + 1];
        labels[0] = getString(R.string.bcx_engine_renderer_default,
                BlockCraftRenderer.displayName(context, BlockCraftRenderer.DEFAULT_ID));
        String current = BlockCraftRenderer.currentId(context);
        int checked = 0;
        for (int i = 0; i < ids.size(); i++) {
            String id = ids.get(i);
            labels[i + 1] = getString(R.string.bcx_engine_renderer_item,
                    BlockCraftRenderer.displayName(context, id),
                    BlockCraftRenderer.backendLabel(context, id));
            if (id.equals(current)) checked = i + 1;
        }
        // AlertController drops the list as soon as a message is set, so the
        // explanation and the choices have to share one custom view.
        float density = getResources().getDisplayMetrics().density;
        int horizontal = Math.round(20 * density);
        LinearLayout body = new LinearLayout(context);
        body.setOrientation(LinearLayout.VERTICAL);
        body.setPadding(horizontal, Math.round(8 * density), horizontal, 0);
        TextView explanation = new TextView(context);
        explanation.setText(rendererDialogMessage(context));
        body.addView(explanation);
        ListView choices = new ListView(context);
        choices.setAdapter(new ArrayAdapter<>(context,
                android.R.layout.simple_list_item_single_choice, labels));
        choices.setChoiceMode(ListView.CHOICE_MODE_SINGLE);
        choices.setItemChecked(checked, true);
        body.addView(choices, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Math.round(168 * density)));
        AlertDialog dialog = new AlertDialog.Builder(context)
                .setTitle(R.string.bcx_engine_renderer_title)
                .setView(body)
                .setNegativeButton(android.R.string.cancel, null)
                .create();
        choices.setOnItemClickListener((parent, view, position, itemId) -> {
            String chosen = position == 0 ? null : ids.get(position - 1);
            boolean saved = BlockCraftRenderer.setCurrent(context, chosen);
            Toast.makeText(context,
                    saved ? R.string.bcx_engine_renderer_applied
                            : R.string.bcx_engine_renderer_failed,
                    Toast.LENGTH_LONG).show();
            refreshRenderer();
            dialog.dismiss();
        });
        dialog.show();
    }
"""
    replace_once(screen, old_method, new_method, "performance screen renderer dialog")

src = screen.read_text(encoding="utf-8")
for marker in ("ListView choices", "setView(body)", "showRendererDialog"):
    if marker not in src:
        raise SystemExit("performance screen missing marker after patch: %s" % marker)

print("Applied BlockCraft X renderer picker fix (explanation and list together).")
