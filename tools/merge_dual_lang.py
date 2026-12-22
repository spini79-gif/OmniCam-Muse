import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ORIG_MAIN = Path("work/orig_src/app/src/main")
PL_MAIN = Path("app/src/main")

SKIP_LINE_PREFIXES = (
    "package ",
    "import ",
    "@",
    "case ",
    "const val ",
    "static final ",
)

def read_xml_strings(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    root = ET.parse(path).getroot()
    return {
        el.attrib["name"]: "".join(el.itertext())
        for el in root.findall("string")
        if "name" in el.attrib
    }

def write_xml_strings(path: Path, data: dict[str, str]) -> None:
    if not data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    for key, val in data.items():
        esc = val.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        lines.append(f'    <string name="{key}">{esc}</string>')
    lines.append("</resources>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def is_ui_file(p: Path) -> bool:
    rel_parts = p.relative_to(PL_MAIN).parts
    if "hook" in rel_parts or "omnicam" in rel_parts:
        return False
    return p.suffix in (".kt", ".java") and p.name != "LangSwitch.java"

def collect_pairs(orig_file: Path, pl_file: Path, lit_re: re.Pattern[str], pl_to_en: dict[str, str]) -> None:
    if not orig_file.exists():
        return
    o_lits = lit_re.findall(orig_file.read_text(encoding="utf-8", errors="ignore"))
    p_lits = lit_re.findall(pl_file.read_text(encoding="utf-8", errors="ignore"))
    if len(o_lits) != len(p_lits):
        return
    for en_s, pl_s in zip(o_lits, p_lits):
        if en_s == pl_s or "$" in pl_s or "$" in en_s:
            continue
        if en_s.startswith(("http", "com.", "android.", "/")):
            continue
        pl_to_en[pl_s] = en_s

def main() -> None:
    orig_xml = read_xml_strings(ORIG_MAIN / "res/values/strings.xml")
    pl_xml = read_xml_strings(PL_MAIN / "res/values/strings.xml")

    write_xml_strings(PL_MAIN / "res/values-en/strings.xml", orig_xml)
    write_xml_strings(PL_MAIN / "res/values-pl/strings.xml", pl_xml)

    pl_to_en: dict[str, str] = {}
    for key, en_val in orig_xml.items():
        pl_val = pl_xml.get(key)
        if pl_val and pl_val != en_val:
            pl_to_en[pl_val] = en_val

    lit_re = re.compile(r'"((?:[^"\\]|\\.){2,})"')
    src_files = [p for p in PL_MAIN.rglob("*") if is_ui_file(p)]

    for pl_file in src_files:
        orig_file = ORIG_MAIN / pl_file.relative_to(PL_MAIN)
        collect_pairs(orig_file, pl_file, lit_re, pl_to_en)

    helper_dir = PL_MAIN / "java/omnicam/lang"
    helper_dir.mkdir(parents=True, exist_ok=True)
    puts = "\n".join(
        f"        PL_TO_EN.put({json.dumps(pl, ensure_ascii=False)}, {json.dumps(en, ensure_ascii=False)});"
        for pl, en in sorted(pl_to_en.items())
    )

    helper_java = f"""package omnicam.lang;

import android.app.Activity;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.Switch;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

public final class LangSwitch {{
    private static final String PREFS = "omnicam_lang";
    private static final String KEY = "lang";
    private static final Map<String, String> PL_TO_EN = new HashMap<>();

    static {{
{puts}
    }}

    private LangSwitch() {{}}

    public static boolean isPolish(Context ctx) {{
        SharedPreferences sp = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        return "pl".equals(sp.getString(KEY, "pl"));
    }}

    public static String t(String text) {{
        if (text == null || "pl".equals(Locale.getDefault().getLanguage())) {{
            return text;
        }}
        String en = PL_TO_EN.get(text);
        return en != null ? en : text;
    }}

    public static Context wrap(Context base) {{
        String code = isPolish(base) ? "pl" : "en";
        Locale locale = new Locale(code);
        Locale.setDefault(locale);
        Configuration cfg = new Configuration(base.getResources().getConfiguration());
        cfg.setLocale(locale);
        return base.createConfigurationContext(cfg);
    }}

    public static void attachSwitch(final Activity activity) {{
        final ViewGroup root = (ViewGroup) activity.getWindow().getDecorView();
        if (root == null || root.findViewWithTag("omnicam_lang_switch") != null) {{
            return;
        }}
        final Switch sw = new Switch(activity);
        sw.setTag("omnicam_lang_switch");
        final boolean polish = isPolish(activity);
        sw.setChecked(polish);
        sw.setText(polish ? "PL " : "EN ");
        sw.setTextColor(Color.WHITE);
        sw.setElevation(50f);
        sw.setPadding(28, 12, 20, 12);

        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.parseColor("#E61E1E1E"));
        bg.setCornerRadius(40f);
        sw.setBackground(bg);

        sw.setOnCheckedChangeListener((buttonView, isChecked) -> {{
            activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                .edit()
                .putString(KEY, isChecked ? "pl" : "en")
                .apply();
            activity.recreate();
        }});

        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.WRAP_CONTENT,
            ViewGroup.LayoutParams.WRAP_CONTENT,
            Gravity.TOP | Gravity.END
        );
        lp.topMargin = 135;
        lp.rightMargin = 32;
        root.addView(sw, lp);
    }}
}}
"""
    (helper_dir / "LangSwitch.java").write_text(helper_java, encoding="utf-8")

    if pl_to_en:
        pattern = re.compile(
            r'"(' + "|".join(re.escape(k) for k in sorted(pl_to_en, key=len, reverse=True)) + r')"'
        )
        for pl_file in src_files:
            out_lines = []
            changed = False
            for line in pl_file.read_text(encoding="utf-8", errors="ignore").splitlines(keepends=True):
                stripped = line.lstrip()
                if stripped.startswith(SKIP_LINE_PREFIXES):
                    out_lines.append(line)
                    continue
                new_line = pattern.sub(r'omnicam.lang.LangSwitch.t("\1")', line)
                if new_line != line:
                    changed = True
                out_lines.append(new_line)
            if changed:
                pl_file.write_text("".join(out_lines), encoding="utf-8")

    manifest_txt = (PL_MAIN / "AndroidManifest.xml").read_text(encoding="utf-8")
    act_match = re.search(r'<activity[^>]*android:name="([^"]+)"', manifest_txt)
    if act_match:
        act_cls = act_match.group(1).split(".")[-1]
        for f in src_files:
            if f.stem != act_cls:
                continue
            code = f.read_text(encoding="utf-8", errors="ignore")
            if "LangSwitch.attachSwitch" in code:
                break
            if f.suffix == ".kt":
                code = re.sub(
                    r"(super\.onCreate\([^)]*\))",
                    r"\1\n        window.decorView.post { omnicam.lang.LangSwitch.attachSwitch(this) }",
                    code,
                    count=1,
                )
                if "override fun attachBaseContext" not in code:
                    code = re.sub(
                        r"(class\s+" + re.escape(act_cls) + r"[^{]*\{)",
                        r"\1\n    override fun attachBaseContext(newBase: android.content.Context) {\n        super.attachBaseContext(omnicam.lang.LangSwitch.wrap(newBase))\n    }\n",
                        code,
                        count=1,
                    )
            else:
                code = re.sub(
                    r"(super\.onCreate\([^)]*\);)",
                    r"\1\n        getWindow().getDecorView().post(() -> omnicam.lang.LangSwitch.attachSwitch(this));",
                    code,
                    count=1,
                )
                if "void attachBaseContext(" not in code:
                    code = re.sub(
                        r"(class\s+" + re.escape(act_cls) + r"[^{]*\{)",
                        r"\1\n    @Override\n    protected void attachBaseContext(android.content.Context newBase) {\n        super.attachBaseContext(omnicam.lang.LangSwitch.wrap(newBase));\n    }\n",
                        code,
                        count=1,
                    )
            f.write_text(code, encoding="utf-8")
            break

    print(f"Polaczono {len(pl_to_en)} par PL <-> EN i dodano suwak jezyka.")

if __name__ == "__main__":
    main()
