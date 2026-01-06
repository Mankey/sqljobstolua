import re
import json

INPUT_SQL = "jobs.sql"
OUTPUT_LUA = "jobs.lua"

def escape_lua_string(s):
    return s.replace("\\", "\\\\").replace("'", "\\'")

with open(INPUT_SQL, "r", encoding="utf-8", errors="ignore") as f:
    sql = f.read()

# Match: ('jobname', 'jsondata')
pattern = re.compile(
    r"\('([^']+)',\s*'({.*?})'\)",
    re.DOTALL
)

matches = pattern.findall(sql)

lua_jobs = []

for job_name, json_blob in matches:
    try:
        data = json.loads(json_blob)
    except json.JSONDecodeError:
        print(f"⚠️ Skipping {job_name} (invalid JSON)")
        continue

    label = escape_lua_string(data.get("label", job_name.title()))
    grades = data.get("grades", [])

    lua = []
    lua.append(f"['{job_name}'] = {{")
    lua.append(f"    label = '{label}',")
    lua.append("    defaultDuty = true,")
    lua.append("    grades = {")

    for idx, grade in enumerate(grades):
        grade_label = escape_lua_string(grade.get("label", grade.get("name", f"Grade {idx}")))
        salary = grade.get("salary", 0)

        is_boss = grade.get("bossActions", False)

        grade_line = f"        [{idx}] = {{ name = '{grade_label}', payment = {salary}"

        if is_boss:
            grade_line += ", isboss = true, bankAuth = true"

        grade_line += " },"
        lua.append(grade_line)

    lua.append("    },")
    lua.append("},\n")

    lua_jobs.append("\n".join(lua))

with open(OUTPUT_LUA, "w", encoding="utf-8") as f:
    f.write("\n".join(lua_jobs))

print(f"✅ Converted {len(lua_jobs)} jobs → {OUTPUT_LUA}")
