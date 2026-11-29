#!/usr/bin/env bash
# Reproducible tests for customize_demo.py.
# Usage: bash test_customize_demo.sh [DEMO1.html DEMO2.html]
# Defaults to the two tested demo files at repository root:
#   5-nail-salon.html and 6-perfumery.html (run from the repo directory).
# Exits non-zero on the first failed assertion.
set -u
cd "$(dirname "$0")"
NAILS="${1:-5-nail-salon.html}"
PERFUME="${2:-6-perfumery.html}"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
fails=0

say() { printf '%s\n' "$*"; }
ok()  { say "PASS $1"; }
bad() { say "FAIL $1"; fails=$((fails+1)); }

need_file() { [ -f "$1" ] || { say "missing demo file: $1"; exit 2; }; }
need_file "$NAILS"; need_file "$PERFUME"

cat > "$T/normal.json" <<'JSON'
{
  "current_name": "Glaze",
  "business_name": "Nails by Priya",
  "phone_display": "+91 98000 12345",
  "phone_href": "+919800012345",
  "email": "priya@example.com",
  "address": "22 M.G. Road, Pune 411001",
  "social": { "instagram": "https://instagram.com/nailsbypriya" }
}
JSON

cat > "$T/hostile.json" <<'JSON'
{
  "current_name": "The Resin Cabinet",
  "business_name": "Aroma <script>alert(1)</script> & \"Co\"",
  "phone_display": "\"><img src=x onerror=alert(1)>",
  "phone_href": "+919800012345",
  "email": "a@b.example",
  "address": "5 <b>Test</b> Road"
}
JSON

say "== 1. normal config, nail demo =="
out=$(python3 customize_demo.py "$NAILS" "$T/normal.json" -o "$T/out_nails.html" 2>&1); rc=$?
[ $rc -eq 0 ] && ok "exit 0" || { bad "exit $rc"; say "$out"; }
echo "$out" | grep -q "business name:" && ok "name replaced" || bad "name line missing"
echo "$out" | grep -q "PASS SAMPLE DEMO bar kept" && ok "sample bar kept" || bad "sample bar check"
grep -q "Nails by Priya" "$T/out_nails.html" && ok "new name present" || bad "new name absent"
grep -q "tel:+919800012345" "$T/out_nails.html" && ok "phone href replaced" || bad "phone href"
grep -q "mailto:priya@example.com" "$T/out_nails.html" && ok "mailto replaced" || bad "mailto"
grep -q "22 M.G. Road, Pune 411001" "$T/out_nails.html" && ok "address replaced" || bad "address"
grep -q "https://instagram.com/nailsbypriya" "$T/out_nails.html" && ok "social replaced" || bad "social"
echo "$out" | grep -qi "nearby location copy" && ok "address leftover-location warning shown" || bad "no location-copy warning"
# old name must not survive in visible markup (outside scripts/styles/data URIs)
python3 - "$T/out_nails.html" <<'PY' && ok "old name gone from visible markup" || bad "old name still visible"
import re, sys
doc = open(sys.argv[1], encoding='utf-8').read()
prot = re.compile(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|data:[^"\']*)', re.S | re.I)
visible = ''.join(prot.split(doc)[::2])
sys.exit(1 if 'Glaze' in visible else 0)
PY

say "== 2. hostile config, perfumery demo (injection must be escaped) =="
python3 customize_demo.py "$PERFUME" "$T/hostile.json" -o "$T/out_perfume.html" >"$T/hostile.log" 2>&1; rc=$?
[ $rc -eq 0 ] && ok "exit 0" || { bad "exit $rc"; cat "$T/hostile.log"; }
grep -q '<script>alert(1)</script>' "$T/out_perfume.html" && bad "raw script injection survived" || ok "script tag in name escaped"
grep -q '&lt;script&gt;alert(1)&lt;/script&gt;' "$T/out_perfume.html" && ok "escaped name present" || bad "escaped name absent"
grep -q 'onerror=alert(1)>' "$T/out_perfume.html" && bad "attribute injection survived" || ok "attribute injection escaped"
grep -qi 'split across elements' "$T/hostile.log" && ok "segmented-logo warning shown" || bad "segmented-logo warning missing"

say "== 3. blank config ({}): must fail clearly =="
echo '{}' > "$T/blank.json"
python3 customize_demo.py "$NAILS" "$T/blank.json" -o "$T/x.html" >"$T/blank.log" 2>&1; rc=$?
[ $rc -ne 0 ] && grep -qi 'current_name' "$T/blank.log" && ok "blank config rejected" || bad "blank config not rejected"

say "== 4. invalid config (broken JSON): must fail clearly =="
echo '{not json' > "$T/bad.json"
python3 customize_demo.py "$NAILS" "$T/bad.json" -o "$T/x.html" >"$T/badcfg.log" 2>&1; rc=$?
[ $rc -ne 0 ] && grep -qi 'config' "$T/badcfg.log" && ok "invalid JSON rejected" || bad "invalid JSON not rejected"

say "== 5. missing placeholders: warn, do not crash =="
cat > "$T/missing.json" <<'JSON'
{ "current_name": "Glaze", "social": { "pinterest": "https://pinterest.com/example" } }
JSON
python3 customize_demo.py "$NAILS" "$T/missing.json" -o "$T/out_missing.html" >"$T/missing.log" 2>&1; rc=$?
[ $rc -eq 0 ] && ok "exit 0" || { bad "exit $rc"; cat "$T/missing.log"; }
grep -qi 'no placeholder link found' "$T/missing.log" && ok "missing social placeholder warned" || bad "missing-placeholder warning absent"

say "== 6. wrong current_name: must fail =="
cat > "$T/wrong.json" <<'JSON'
{ "current_name": "No Such Business", "business_name": "X" }
JSON
python3 customize_demo.py "$NAILS" "$T/wrong.json" -o "$T/x.html" >"$T/wrong.log" 2>&1; rc=$?
[ $rc -ne 0 ] && ok "wrong current_name rejected" || bad "wrong current_name accepted"

say "== 7. symlinked output path resolving to the input: must fail =="
ln -s "$(realpath "$NAILS")" "$T/link.html"
python3 customize_demo.py "$NAILS" "$T/normal.json" -o "$T/link.html" >"$T/sym.log" 2>&1; rc=$?
[ $rc -ne 0 ] && grep -qi 'symlink\|different file' "$T/sym.log" && ok "symlink output rejected" || bad "symlink output accepted"

say "== 8. social URL validation =="
for u in 'javascript:alert(1)' 'https://' 'https://?x' 'http://instagram.com/x' 'ftp://x.example'; do
  printf '{ "current_name": "Glaze", "social": { "instagram": "%s" } }' "$u" > "$T/su.json"
  python3 customize_demo.py "$NAILS" "$T/su.json" --check >"$T/su.log" 2>&1; rc=$?
  [ $rc -ne 0 ] && ok "rejected $u" || bad "accepted $u"
done

say "== 9b. protected segments byte-identical after customization =="
python3 - "$NAILS" "$T/out_nails.html" <<'PY' && ok "scripts/styles/comments/data URIs byte-identical" || bad "protected segment changed"
import re, sys
prot = re.compile(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|data:[^"\']*)', re.S | re.I)
def segs(p):
    return prot.findall(open(p, encoding='utf-8').read())
sys.exit(0 if segs(sys.argv[1]) == segs(sys.argv[2]) else 1)
PY

say "== 9. missing -o without --check: must fail =="
python3 customize_demo.py "$NAILS" "$T/normal.json" >"$T/noout.log" 2>&1; rc=$?
[ $rc -ne 0 ] && ok "missing -o rejected" || bad "missing -o accepted"

say ""
if [ $fails -eq 0 ]; then say "ALL TESTS PASSED"; else say "$fails ASSERTION(S) FAILED"; exit 1; fi
