#!/usr/bin/env python3
"""customize_demo.py - user-safe placeholder customization for packed sample demos.

Scope (deliberately narrow): replaces ONLY the standardized contact/name/social
placeholders that the demo packs share:
  - business name (exact string supplied as current_name)
  - phone display "+00 000 000 0000" and href "tel:+000000000000"
  - email "hello@example.invalid" (text and mailto:)
  - address line "14 Example Street" (only when a new address is supplied;
    the "(sample address)" marker goes away only together with the address
    it described, because the new address is a genuine replacement)

It never touches: prices, opening hours, staff names/bios, photos, maps,
reviews, the booking/contact form (which stays demo-only), or the SAMPLE DEMO
bar and "(sample ...)" markers. Those stay until you edit the HTML yourself.

All user values are escaped for their context (text vs attribute vs href).
Usage:
  python3 customize_demo.py DEMO.html CONFIG.json -o OUT.html [--check]
CONFIG.json:
  {
    "current_name": "Glaze",                # required: the demo's fictional name
    "business_name": "Nails by Priya",      # optional
    "phone_display": "+91 98000 12345",     # optional
    "phone_href": "+919800012345",          # optional, digits and leading +
    "email": "priya@example.com",           # optional
    "address": "22 M.G. Road, Pune",        # optional, replaces the sample address
    "social": {"instagram": "https://instagram.com/nailsbypriya"}  # optional
  }
--check: do not write; print the replacement report only.
"""
import html, json, re, sys, os, urllib.parse

def die(msg):
    sys.exit(f"error: {msg}")

def main():
    args = sys.argv[1:]
    check = '--check' in args
    args = [a for a in args if a != '--check']
    out = None
    if '-o' in args:
        i = args.index('-o'); out = args[i+1]; del args[i:i+2]
    if len(args) != 2:
        die("usage: customize_demo.py DEMO.html CONFIG.json -o OUT.html [--check]")
    demo_path, cfg_path = args
    if not check and not out:
        die("output path required (-o) unless --check")
    if out and os.path.abspath(out) == os.path.abspath(demo_path):
        die("output must be a different file than the input demo")
    cfg = json.load(open(cfg_path))
    doc = open(demo_path, encoding='utf-8').read()
    report, warnings = [], []

    def esc_text(s): return html.escape(s, quote=True)  # safe in text AND attribute contexts; renders identically in text
    def esc_attr(s): return html.escape(s, quote=True)

    # --- business name ---
    # Replace only in visible markup: never inside <script>, <style>, HTML
    # comments or data: URIs (embedded base64 assets can contain any letter
    # sequence, so a global string replace could corrupt them).
    cur = cfg.get('current_name')
    if not cur:
        die("config needs current_name (the demo's existing fictional name)")
    new = cfg.get('business_name')
    if new:
        if cur not in doc:
            die(f"current_name {cur!r} not found in {demo_path} - wrong demo or typo?")
        protected = re.compile(
            r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|data:[^"\']*)',
            re.S | re.I)
        parts = protected.split(doc)
        n = 0
        for i in range(0, len(parts), 2):  # odd indices are the protected segments
            c = parts[i].count(cur)
            if c:
                n += c
                parts[i] = parts[i].replace(cur, esc_text(new))
        if n == 0:
            die(f"{cur!r} appears only inside protected segments (scripts/assets); refusing to replace")
        doc = ''.join(parts)
        report.append(f"business name: {n} visible occurrence(s) of {cur!r} -> {new!r} (scripts/styles/data URIs untouched)")
        # segmented occurrences (logo split across elements) cannot be safely
        # replaced without breaking the layout - detect and report them
        words = [re.escape(w) for w in cur.split()]
        if len(words) > 1:
            seg = re.compile(r'(?:</?[a-zA-Z][^>]*>\s*)+'.join(words))
            left = seg.findall(doc)
            if left:
                warnings.append(f"{len(left)} occurrence(s) of {cur!r} are split across elements (e.g. the logo); NOT replaced - edit the HTML manually")

    # --- phone ---
    pd, ph = cfg.get('phone_display'), cfg.get('phone_href')
    if pd or ph:
        if not (pd and ph):
            die("phone_display and phone_href must be given together")
        if not re.fullmatch(r'\+\d{6,15}', ph):
            die("phone_href must be digits with a leading + (6-15 digits)")
        n1 = doc.count('+00 000 000 0000')
        n2 = doc.count('tel:+000000000000')
        if n1 + n2 == 0:
            warnings.append("no standard phone placeholder found; phone not changed")
        doc = doc.replace('+00 000 000 0000', esc_text(pd))
        doc = doc.replace('tel:+000000000000', 'tel:' + ph)
        report.append(f"phone: {n1} display + {n2} link occurrence(s) replaced")

    # --- email ---
    em = cfg.get('email')
    if em:
        if not re.fullmatch(r'[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+', em):
            die("email looks invalid")
        n1 = len(re.findall(r'(?<!mailto:)hello@example\.invalid', doc))
        n2 = doc.count('mailto:hello@example.invalid')
        if n1 + n2 == 0:
            warnings.append("no standard email placeholder found; email not changed")
        doc = doc.replace('mailto:hello@example.invalid', 'mailto:' + urllib.parse.quote(em, safe='@.'))
        doc = re.sub(r'(?<!mailto:)hello@example\.invalid', esc_text(em), doc)
        report.append(f"email: {n1} text + {n2} mailto occurrence(s) replaced")

    # --- address ---
    ad = cfg.get('address')
    if ad:
        # replace the full sample address line including its marker
        pat = re.compile(r'14 Example Street(?:(?!\(sample address\))[\s\S]){0,80}?\(sample address\)')
        n = len(pat.findall(doc))
        if n == 0:
            warnings.append("no '14 Example Street ... (sample address)' placeholder found; address not changed")
        doc = pat.sub(lambda m: esc_text(ad), doc)
        report.append(f"address: {n} sample address line(s) replaced (its '(sample address)' marker went with it)")

    # --- social links (only obvious placeholder targets) ---
    soc = cfg.get('social') or {}
    for net, url in soc.items():
        if not re.fullmatch(r'https://[^"<>\s]+', url):
            die(f"social.{net} must be an https:// URL")
        # replace only empty/example social hrefs
        n = 0
        for pat in (r'href="https://(?:www\.)?' + re.escape(net) + r'\.com/?"',):
            n += len(re.findall(pat, doc))
            doc = re.sub(pat, 'href="' + esc_attr(url) + '"', doc)
        if n:
            report.append(f"social {net}: {n} placeholder link(s) -> {url}")
        else:
            warnings.append(f"social {net}: no placeholder link found in this demo; skipped")

    # --- safety verification ---
    checks = []
    checks.append(('SAMPLE DEMO bar kept', 'SAMPLE DEMO' in doc))
    checks.append(('demo-only form wording kept', 'Demo only' in doc))
    remaining = len(re.findall(r'\(sample', doc))
    checks.append(('sample markers preserved', remaining > 0))
    if new:
        unprotected_left = protected.split(doc)[::2] if new else []
        checks.append(('old name fully replaced in visible markup', all(cur not in p for p in unprotected_left)))
    for label, ok in checks:
        report.append(('PASS ' if ok else 'FAIL ') + label)
        if not ok:
            warnings.append('safety check failed: ' + label)
    report.append(f"remaining '(sample ...)' markers: {remaining} (prices, hours, staff etc. stay sample until you edit the HTML)")

    print('\n'.join(report))
    for w in warnings:
        print('warning:', w)
    if any(w.startswith('safety check failed') for w in warnings):
        die("safety checks failed; not writing output")
    if not check:
        open(out, 'w', encoding='utf-8').write(doc)
        print(f"wrote {out} ({len(doc.encode('utf-8'))} bytes)")

if __name__ == '__main__':
    main()
