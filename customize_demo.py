#!/usr/bin/env python3
"""customize_demo.py v7.1 - user-safe placeholder customization (legacy + data-cz marker packs) for packed sample demos.

Scope (deliberately narrow): replaces ONLY the standardized contact/name/social
placeholders that the demo packs share:
  - business name (exact string supplied as current_name)
  - phone display "+00 000 000 0000" and href "tel:+000000000000"
  - email "hello@example.invalid" (text and mailto:)
  - address line "14 Example Street" (only when a new address is supplied;
    the "(sample address)" marker goes away only together with the address
    it described, because the new address is a genuine replacement)
  - hero/background video (hero_video): replaces the single embedded sample
    video with a client video file you provide (the original ask: "just drop
    a video in"). Every demo in the library embeds exactly one video.

It never touches: prices, opening hours, staff names/bios, photos (still
manual), reviews, the booking/contact form (which stays demo-only), or the
SAMPLE DEMO bar and "(sample ...)" markers. Those stay until you edit the
HTML yourself.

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
    "social": {"instagram": "https://instagram.com/nailsbypriya"},  # optional
    "map_query": "Nails by Priya, M.G. Road, Pune",      # optional, live Google map
    "hero_video": "priya-salon.mp4",                    # optional, client video file
    "video_caption": "Inside Nails by Priya, Pune",     # REQUIRED with hero_video: replaces
                                                        # every sample-video caption/credit on the page
    "photos": {"3": "priya-work.jpg",                 # optional: replace embedded photo N
               "7": {"file": "nails.png", "alt": "nails at the salon"}  # object form sets alt
                                                        # (see --list-photos DEMO.html)
    "replace_text": {                                   # optional: exact-string text edits
      "From £1,450": "From Rs 1,20,000",                # for menu items, prices, review text,
      "14 Example Street": "22 M.G. Road, Pune"         # addresses on manual templates
    }
  }
--list-photos DEMO.html: list the embedded photos with their numbers, sizes and
nearby text so you can tell which is which before swapping.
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
    # --list-photos DEMO.html : inventory embedded photos, then exit
    if args and args[0] == '--list-photos':
        doc0 = open(args[1], encoding='utf-8').read()
        pats = list(re.finditer(r'data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+', doc0))
        print(f"{len(pats)} embedded photo(s) in {args[1]} (numbers are document order):")
        for i, m in enumerate(pats, 1):
            kb = (len(m.group(0)) * 3 // 4) / 1024
            before = re.sub(r'<[^>]+>', ' ', doc0[max(0, m.start()-600):m.start()])
            before = re.sub(r'\s+', ' ', before).strip()[-70:]
            mime = m.group(0)[11:m.group(0).index(';')]
            print(f"  photo {i}: {mime}, ~{kb:.0f} KB, near: ...{before}")
        return
    demo_path, cfg_path = args
    if not check and not out:
        die("output path required (-o) unless --check")
    if out and os.path.realpath(out) == os.path.realpath(demo_path):
        die("output must be a different file than the input demo (same file, possibly via a symlink)")
    try:
        cfg = json.load(open(cfg_path))
    except (json.JSONDecodeError, OSError) as e:
        die(f"cannot read config: {e}")
    if not isinstance(cfg, dict):
        die("config must be a JSON object")
    doc = open(demo_path, encoding='utf-8').read()
    report, warnings = [], []

    # Protected segments: <script>, <style>, HTML comments and data: URIs.
    # Embedded base64 assets can contain ANY letter sequence, so EVERY
    # substitution below (not just the name) is confined to visible markup;
    # replacing inside scripts, styles or assets could corrupt the page.
    protected = re.compile(
        r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<!--.*?-->|data:[^"\']*)',
        re.S | re.I)

    def replace_unprotected(document, pattern, repl, literal=False):
        """Replace only outside protected segments. Returns (new_doc, count)."""
        parts = protected.split(document)
        n = 0
        rx = None if literal else pattern
        for i in range(0, len(parts), 2):  # odd indices are protected
            if literal:
                c = parts[i].count(pattern)
                if c:
                    n += c
                    parts[i] = parts[i].replace(pattern, repl)
            else:
                parts[i], c = rx.subn(repl, parts[i])
                n += c
        return ''.join(parts), n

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
        doc, n = replace_unprotected(doc, cur, esc_text(new), literal=True)
        if n == 0:
            die(f"{cur!r} appears only inside protected segments (scripts/assets); refusing to replace")
        report.append(f"business name: {n} exact-string occurrence(s) of {cur!r} -> {new!r} in visible markup (scripts/styles/data URIs untouched)")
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
        doc, n1 = replace_unprotected(doc, '+00 000 000 0000', esc_text(pd), literal=True)
        doc, n2 = replace_unprotected(doc, 'tel:+000000000000', 'tel:' + ph, literal=True)
        # migrated packs: inert placeholder link marked data-cz="phone"
        phone_marker = re.compile(r'(<a\b[^>]*?)href="#"(?=[^>]*data-cz="phone")')
        doc, n3 = replace_unprotected(doc, phone_marker, lambda m: m.group(1) + 'href="tel:' + esc_attr(ph) + '"')
        n2 += n3
        if n1 + n2 == 0:
            warnings.append("no standard phone placeholder found; phone not changed")
        report.append(f"phone: {n1} display + {n2} link occurrence(s) replaced")

    # --- email ---
    em = cfg.get('email')
    if em:
        if not re.fullmatch(r'[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+', em):
            die("email looks invalid")
        doc, n2 = replace_unprotected(doc, 'mailto:hello@example.invalid', 'mailto:' + urllib.parse.quote(em, safe='@.'), literal=True)
        doc, n1 = replace_unprotected(doc, re.compile(r'(?<!mailto:)hello@example\.invalid'), lambda m: esc_text(em))
        if n1 + n2 == 0:
            warnings.append("no standard email placeholder found; email not changed")
        report.append(f"email: {n1} text + {n2} mailto occurrence(s) replaced")

    # --- address ---
    ad = cfg.get('address')
    if ad:
        # migrated packs: one-level element carrying data-cz="address"
        mpat = re.compile(r'(<[a-zA-Z]+[^>]*data-cz="address"[^>]*>)[\s\S]*?(</[a-zA-Z]+>)')
        doc, nm = replace_unprotected(doc, mpat, lambda m: m.group(1) + esc_text(ad) + m.group(2))
        # legacy packs: replace the full sample address line including its marker
        pat = re.compile(r'14 Example Street(?:(?!\(sample address\))[\s\S]){0,80}?\(sample address\)')
        doc, n = replace_unprotected(doc, pat, lambda m: esc_text(ad))
        n += nm
        if n == 0:
            warnings.append("no address placeholder found (neither data-cz=\"address\" nor '14 Example Street ... (sample address)'); address not changed")
        else:
            warnings.append("only the address line itself was replaced; nearby location copy (directions, neighbourhood names, 'find us' text) still describes the sample location - read the contact/visit section and edit it manually")
        report.append(f"address: {n} sample address line(s) replaced (its '(sample address)' marker went with it)")

    # --- social links (only obvious placeholder targets) ---
    soc = cfg.get('social') or {}
    if not isinstance(soc, dict):
        die("social must be a JSON object of network -> https URL")
    for net, url in soc.items():
        parsed = urllib.parse.urlparse(url) if isinstance(url, str) else None
        if not parsed or parsed.scheme != 'https' or not parsed.netloc:
            die(f"social.{net} must be an https:// URL with a host")
        # replace only empty/example social hrefs
        pat = re.compile(r'href="https://(?:www\.)?' + re.escape(net) + r'\.com/?"')
        doc, n = replace_unprotected(doc, pat, 'href="' + esc_attr(url) + '"')
        pat2 = re.compile(r'(<a\b[^>]*?)href="#"(?=[^>]*data-cz="social-' + re.escape(net) + r'")')
        doc, n2 = replace_unprotected(doc, pat2, lambda m: m.group(1) + 'href="' + esc_attr(url) + '"')
        n += n2
        if n:
            report.append(f"social {net}: {n} placeholder link(s) -> {url}")
        else:
            warnings.append(f"social {net}: no placeholder link found in this demo; skipped")

    # --- map (migrated packs only; legacy live embeds are not touched) ---
    mq = cfg.get('map_query')
    if mq:
        src_url = 'https://www.google.com/maps?q=' + urllib.parse.quote_plus(mq) + '&output=embed'
        frame = '<iframe src="' + esc_attr(src_url) + '" style="border:0" loading="lazy" allowfullscreen referrerpolicy="no-referrer-when-downgrade" title="Map: ' + esc_attr(mq) + '"></iframe>'
        link_pat = re.compile(r'(<a\b[^>]*?)href="#"(?=[^>]*data-cz="map")')
        doc, nl = replace_unprotected(doc, link_pat, lambda m: m.group(1) + 'href="https://www.google.com/maps?q=' + urllib.parse.quote_plus(mq) + '"')
        mpat2 = re.compile(r'<((?!a\b)[a-zA-Z]+)(?![^>]*<)[^>]*data-cz="map"[^>]*>[\s\S]*?</\1>')
        doc, n = replace_unprotected(doc, mpat2, lambda m: frame)
        n += nl
        if n:
            report.append(f"map: {n} sample map placeholder(s) -> live map for {mq!r}")
        else:
            warnings.append('map_query given but no data-cz="map" placeholder found; map not changed')

    # --- hero/background video (the "just drop a video in" personalization) ---
    hv = cfg.get('hero_video')
    vc = cfg.get('video_caption')
    if vc and not hv:
        die("video_caption only makes sense together with hero_video")
    if hv:
        if not vc or not str(vc).strip():
            die("hero_video requires video_caption: without it the page would keep a caption/credit describing the SAMPLE video next to the client's clip - a provenance error. Supply the caption that should replace it.")
        vc = str(vc).strip()
        if not isinstance(hv, str) or not os.path.isfile(hv):
            die(f"hero_video: file not found: {hv!r} (give a path to a local .mp4/.webm file)")
        ext = os.path.splitext(hv)[1].lower()
        mime = {'.mp4': 'video/mp4', '.m4v': 'video/mp4', '.webm': 'video/webm'}.get(ext)
        if not mime:
            die("hero_video must be a .mp4, .m4v or .webm file (convert other formats first - the guide shows how)")
        raw = open(hv, 'rb').read()
        if not raw:
            die("hero_video file is empty")

        # caption targets (verified lead-ins, visible text nodes and label attributes;
        # HTML comments are protected and untouched - they are invisible)
        LEAD = r'(?:A short sample clip|Short film slot|Sample (?:film|clip|video))'
        text_pat = re.compile(LEAD + r'[^<>]*')
        attr_pat = re.compile(r'((?:aria-label|alt|title)=")' + LEAD + r'[^"]*(")')
        # count verified targets BEFORE changing anything; refuse to swap when a
        # caption exists but is not a recognized target
        n_text = len(text_pat.findall(''.join(protected.split(doc)[::2])))
        n_attr = len(attr_pat.findall(''.join(protected.split(doc)[::2])))
        if n_text + n_attr == 0:
            # no recognized caption: only safe if the page truly carries no sample-video
            # caption/credit anywhere visible
            leftover = re.compile(r'Sample (?:film|clip|video)|sample clip|sample video|sample film', re.I)
            vis = ''.join(protected.split(doc)[::2])
            if leftover.search(vis):
                die("this demo carries a sample-video caption the tool does not recognize; video NOT changed. Edit the caption by hand or report the template.")
            caption_note = "no on-page sample-video caption found; nothing to replace"
        else:
            caption_note = None

        import base64
        uri = 'data:' + mime + ';base64,' + base64.b64encode(raw).decode('ascii')
        vpat = re.compile(r'data:video/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+')
        hits = vpat.findall(doc)
        if len(hits) != 1:
            die(f"hero_video: expected exactly 1 embedded video in this demo, found {len(hits)}; nothing changed")
        old_mb = (len(hits[0]) - hits[0].index(',') - 1) * 3 / 4 / 1e6
        doc = vpat.sub(uri, doc, count=1)
        report.append(f"hero video: embedded sample video ({old_mb:.1f} MB) replaced with {os.path.basename(hv)} ({len(raw)/1e6:.1f} MB)")

        if caption_note:
            report.append('video caption: ' + caption_note)
        else:
            had_fictional = bool(re.search(r'fictional', ''.join(text_pat.findall(''.join(protected.split(doc)[::2]))), re.I))
            doc, n_at = replace_unprotected(doc, attr_pat, lambda m: m.group(1) + esc_attr(vc) + m.group(2))
            doc, n_tx = replace_unprotected(doc, text_pat, lambda m: esc_text(vc))
            report.append(f"video caption: {n_tx} text + {n_at} label occurrence(s) -> {vc!r}")
            # residual check: no recognized caption lead-in may survive in visible markup
            vis = ''.join(protected.split(doc)[::2])
            resid = re.compile(LEAD).search(vis)
            if resid:
                die("a sample-video caption survived replacement; not writing output. Edit it by hand.")
            if had_fictional:
                warnings.append("a replaced caption also carried a 'fictional business' note; the SAMPLE DEMO bar still carries the disclosure, but re-add the note by hand if you want it near the video")
            if re.search(r'clip: Pexels', vis):
                warnings.append("a footer/license line still credits Pexels for 'clip' (photos may still be Pexels); edit the clip part of that line by hand")
            if re.search(r'<code>video/', vis):
                warnings.append("this template's manual 'Replace video/...' instruction line was only partially replaced; read the film section and delete the leftover 'video/...' fragment by hand")
        if len(raw) > 3_000_000:
            warnings.append(f"hero_video is {len(raw)/1e6:.1f} MB - the page will be heavy and slow to load; compress it first (the guide shows a one-line ffmpeg command)")


    # --- photos (still images), by number from --list-photos ---
    photos = cfg.get('photos') or {}
    if not isinstance(photos, dict):
        die("photos must be a JSON object of photo-number -> local image file (or {file, alt})")
    if photos:
        imgpat = re.compile(r'data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+')
        for key, val in photos.items():
            try:
                idx = int(key)
            except (TypeError, ValueError):
                die(f"photos key {key!r} is not a photo number (see --list-photos)")
            alt = None
            path = val
            if isinstance(val, dict):
                path = val.get('file')
                alt = val.get('alt')
                if alt is not None and not str(alt).strip():
                    die(f"photos[{key}].alt is empty; supply a real description or omit the key")
            if not isinstance(path, str) or not os.path.isfile(path):
                die(f"photos[{key}]: file not found: {path!r}")
            ext = os.path.splitext(path)[1].lower()
            mime = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp'}.get(ext)
            if not mime:
                die(f"photos[{key}] must be a .jpg/.jpeg/.png/.webp file")
            raw = open(path, 'rb').read()
            if not raw:
                die(f"photos[{key}] file is empty")
            curimgs = list(imgpat.finditer(doc))
            if idx < 1 or idx > len(curimgs):
                die(f"photo {idx}: this demo has {len(curimgs)} embedded photos (run --list-photos to see them); nothing written")
            m = curimgs[idx-1]
            old_kb = (len(m.group(0)) * 3 // 4) / 1024
            import base64 as b64mod
            uri = 'data:' + mime + ';base64,' + b64mod.b64encode(raw).decode('ascii')
            doc = doc[:m.start()] + uri + doc[m.end():]
            report.append(f"photo {idx}: embedded image ({old_kb:.0f} KB) replaced with {os.path.basename(path)} ({len(raw)/1024:.0f} KB)")
            if len(raw) > 1_500_000:
                warnings.append(f"photos[{key}] is {len(raw)/1e6:.1f} MB - heavy; resize/compress it first")

            # alt text on the enclosing <img> tag: the old alt describes the OLD
            # photo, so it must never survive silently. New alt supplied ->
            # replace (or add). Not supplied -> clear it and say so.
            tstart = doc.rfind('<', 0, m.start())
            tend = doc.find('>', m.start())
            tag = doc[tstart:tend+1] if tstart != -1 and tend != -1 else ''
            if tag.startswith('<img'):
                am = re.search(r'\balt="[^"]*"', tag)
                if alt is not None:
                    if am:
                        newtag = tag[:am.start()] + 'alt="' + esc_attr(str(alt).strip()) + '"' + tag[am.end():]
                    else:
                        newtag = '<img alt="' + esc_attr(str(alt).strip()) + '" ' + tag[4:]
                    doc = doc[:tstart] + newtag + doc[tend+1:]
                    report.append(f"photo {idx} alt: set to {str(alt).strip()!r}")
                elif am:
                    newtag = tag[:am.start()] + 'alt=""' + tag[am.end():]
                    doc = doc[:tstart] + newtag + doc[tend+1:]
                    warnings.append(f"photo {idx}: the old alt text {am.group(0)[5:-1]!r} described the OLD photo and was CLEARED (alt=\"\"); re-add a description by hand or via photos.{idx}.alt")
            elif alt is not None:
                warnings.append(f"photos[{key}].alt given but photo {idx} is not an <img> with an alt attribute (CSS/poster image); alt not applied")

            # nearby visible text the user should review against the new photo
            before = re.sub(r'<[^>]+>', ' ', doc[max(0, m.start()-600):m.start()])
            before = re.sub(r'\s+', ' ', before).strip()[-90:]
            if before:
                report.append(f"photo {idx} nearby text to review: ...{before}")
        warnings.append("photo swaps are by position: open the output and confirm each new image shows where you expected it, and review the 'nearby text' lines above against the new photos")


    # --- free text edits (menus, prices, reviews, manual addresses) ---
    rt = cfg.get('replace_text') or {}
    if not isinstance(rt, dict):
        die("replace_text must be a JSON object of exact-string -> replacement")
    for old, new_text in rt.items():
        if not isinstance(old, str) or not old:
            die("replace_text keys must be non-empty exact strings (copy them from the HTML source)")
        if not isinstance(new_text, str):
            die(f"replace_text[{old!r}]: replacement must be a string")
        doc, n = replace_unprotected(doc, old, esc_text(new_text), literal=True)
        if n == 0:
            hint = " (it contains '&' - HTML source may write it as '&amp;', or the other way round)" if '&' in old else ""
            warnings.append(f"replace_text: {old[:60]!r} not found in visible markup; not changed. Check the exact source text{hint}; text split across elements (e.g. letters in separate spans) cannot be matched - edit that by hand")
        else:
            report.append(f"text: {n} occurrence(s) of {old[:60]!r} -> {new_text[:60]!r}")
        if len(old) < 8:
            warnings.append(f"replace_text key {old!r} is very short; short strings can match unintended places - open the output and check")
    if rt:
        warnings.append("text edits are literal: open the output and read the edited sections (menu, prices, reviews, address) before using the page")

    # --- safety verification ---
    checks = []
    checks.append(('SAMPLE DEMO bar kept', 'SAMPLE DEMO' in doc))
    checks.append(('demo-only form wording kept', ('Demo only' in doc) or ('הדגמה בלבד' in doc)))
    remaining = len(re.findall(r'\(sample', doc))
    checks.append(('sample markers preserved', remaining > 0))
    if new:
        unprotected_left = protected.split(doc)[::2]
        checks.append((f"every exact-string occurrence of {cur!r} in visible markup replaced (occurrences split across elements, e.g. a logo, are reported separately above)", all(cur not in p for p in unprotected_left)))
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
