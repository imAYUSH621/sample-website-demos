# Customizing the sample demos

`customize_demo.py` rewrites the standardized placeholders in a demo pack: business name, phone, email, address, social links, the sample map area (in packs that have one), the embedded hero video (every pack has exactly one) and individual embedded photos (by number). Everything else stays as shipped: prices, hours, staff names and reviews remain visible sample content until you edit the HTML yourself.

The tool never silently leaves a placeholder behind. Every field you set is verified against the file; when a demo does not contain that field's placeholder the tool prints an explicit warning and leaves the field unchanged. Safety checks (SAMPLE DEMO bar, demo-only form wording, remaining sample markers, complete name replacement) are reported as PASS/FAIL on every run.

## Usage

```
python3 customize_demo.py DEMO.html CONFIG.json -o OUT.html
```

Config keys (all optional except `current_name`):

```json
{
  "current_name": "Oriel (sample goldsmith website)",
  "business_name": "Kala Studio",
  "phone_display": "+91 98000 12345",
  "phone_href": "+919800012345",
  "email": "hello@kalastudio.example.com",
  "address": "5 MG Road, Pune",
  "map_query": "MG Road, Pune",
  "social": {
    "instagram": "https://instagram.com/kalastudio"
  },
  "hero_video": "kala-studio-clip.mp4",
  "video_caption": "A look inside the Kala Studio workroom",
  "photos": {"2": "kala-hero.jpg", "5": {"file": "kala-work.jpg", "alt": "work in progress at Kala Studio"}},
  "replace_text": {
    "From £1,450": "From Rs 1,20,000",
    "Sample description of the piece.": "Kala Jewels bridal set, made to order."
  }
}
```

- `current_name`: the demo's exact current title text (copy it from the `<title>` tag). Required when `business_name` is set.
- `phone_display` and `phone_href` must be given together. `phone_href` is digits with a leading + (6-15 digits).
- `social`: object of network -> full https URL. Known networks: instagram, facebook, tiktok, youtube, linkedin, pinterest, twitter.
- `map_query`: replaces the sample map area with a live Google Maps embed for that address, and turns a sample map link into a real Google Maps link. Only use this for a business you are allowed to point at; the shipped demos deliberately show no real place.
- `hero_video`: path to a local .mp4/.m4v/.webm file. Replaces the demo's single embedded sample video with your client's clip - this is the "just drop a video in" personalization. Requires `video_caption`. See the next section.
- `video_caption`: the caption that replaces every sample-video caption and credit on the page. REQUIRED with `hero_video`: without it the tool refuses to run, because the page would keep a caption describing (or crediting) the sample video next to the client's clip. Write a caption that truthfully describes the clip you are dropping in; the tool inserts exactly what you supply and adds nothing itself, so do not claim the footage is the client's own unless it actually is.

## Replacing the hero video

Every demo in the library embeds exactly one video (the atmospheric clip near the top). `hero_video` + `video_caption` swap it for a client clip:

1. Keep the clip short and small. Aim for 10 seconds, 1280px wide, a few MB at most. Compress with:
   `ffmpeg -i client-clip.mp4 -vf scale=1280:-2 -t 10 -c:v libx264 -crf 27 -pix_fmt yuv420p -an client-clip-small.mp4`
   The tool warns when the file is over 3 MB; a heavy video makes the page slow to load.
2. Set both keys in the config and run the tool. It replaces the video AND every verified sample-video caption target (the caption line, the credit line and the video's accessibility label). If a demo carries a caption the tool does not recognize, it refuses to change the video at all.
3. Three demos (Restaurant, Bakery, Florist) show no video caption on the page; the tool reports "nothing to replace" and swaps only the video. That is expected, not a failure.
4. Tested on all 19 current packs: exactly one embedded video found and replaced in each, captions replaced on the 16 that have them, all safety checks PASS, video verified playing in a browser after the swap.

## Replacing photos

Photos are embedded images; the tool swaps them BY NUMBER, never by guessing content:

1. List a demo's photos: `python3 customize_demo.py --list-photos DEMO.html`
   It prints every embedded photo with its number, size and the text near it
   (product name, section heading, testimonial, hero area), so you can tell
   which is which. Numbers are document order.
2. Set `"photos": {"2": "client-hero.jpg"}` (number as a string, value a local
   .jpg/.jpeg/.png/.webp). Compress large photos first (the tool warns over
   1.5 MB). To set the image's alt text at the same time, use the object form:
   `"photos": {"2": {"file": "client-hero.jpg", "alt": "rings on the Kala Studio bench"}}`.
3. Alt text is never left stale: when a swapped image has an alt describing the
   OLD photo and you did not supply a new one, the tool CLEARS it (alt="") and
   prints the old text so you can re-add a description by hand.
4. The tool prints the visible text found near each swapped photo ("nearby text
   to review"). Read those lines: if a caption or credit near the photo still
   describes the old image, fix it by hand.
5. After running, OPEN the output and confirm each new image shows where you
   expected it. The swap is positional; the eyeball check is part of the flow.

## Free text edits (menus, prices, reviews, manual addresses)

`replace_text` changes any exact string in the page's visible markup: menu
items, prices, review text, the address line on templates the matrix marks
"not present" for Address. It replaces EVERY occurrence and reports the count.

- Keys are exact matches against the HTML SOURCE, not the rendered page: copy
  them from view-source or the file. Mind `&` (often `&amp;` in source),
  typographic quotes and dashes. A key split across elements (letters in
  separate spans, e.g. a logo) cannot be matched; the tool says so.
- Replacement text is escaped, never interpreted as HTML.
- Not-found keys produce a warning and are left unchanged; nothing is silently
  skipped. Very short keys (<8 chars) get an extra caution because they can
  match unintended places.
- Always open the output and read the edited sections before using the page.

## Tested field coverage per template

Measured by running the tool over all 19 current packs (November 2026). "Photos" = embedded images swappable by number via --list-photos + the photos config. "yes (n)" = n placeholders replaced. "not present" = the demo has no placeholder for that field; the tool warns and skips it. Address replacement only works on the 5 templates using the standard sample-address line; on the other 14 the tool warns and you must edit the address in the HTML by hand.

| Template | Name | Phone | Email | Address | Social | Map | Video | Photos |
|---|---|---|---|---|---|---|---|---|
| Travel agency (Binario Tre) | yes | yes (2) | yes (2) | yes (2) | not present | not present | yes (caption replaced) | 18 embedded |
| Design studio (Onda) | yes | yes (3) | yes (3) | not present | yes (2) | not present | yes (caption replaced) | 28 embedded |
| Cocktail bar (Patefon) | yes | not present | not present | not present | not present | not present | yes (caption replaced) | 20 embedded |
| Dental studio (Brighthollow) | yes | yes (6) | yes (1) | not present | not present | not present | yes (caption replaced) | 3 embedded |
| Home renovation (Blueline) | yes | yes (6) | yes (2) | not present | yes (2) | not present | yes (caption replaced) | 14 embedded |
| Goldsmith (Oriel) | yes | yes (5) | not present | not present | not present | yes (1) | yes (caption replaced) | 24 embedded |
| Boutique hotel (Hotel Ostro) | yes | yes (4) | yes (3) | not present | not present | not present | yes (caption replaced) | 31 embedded |
| Brewery (Loud Kettle) | yes | yes (1) | yes (1) | not present | not present | yes (1) | yes (caption replaced) | 25 embedded |
| Pizzeria (Monella) | yes | yes (3) | yes (2) | yes (1) | not present | not present | yes (caption replaced) | 22 embedded |
| Restaurant (Sample Brasserie) | yes | yes (2) | yes (1) | not present | yes (2) | yes (1) | yes (no caption on page) | 23 embedded |
| Interior studio (Pervenche) | yes | yes (1) | yes (2) | not present | not present | yes (1) | yes (caption replaced) | 8 embedded |
| Veterinary (Meadowlark) | yes | yes (4) | yes (3) | not present | yes (1) | yes (2) | yes (caption replaced) | 23 embedded |
| Bakery (Sample Bakehouse) | yes | yes (1) | yes (1) | not present | yes (2) | yes (1) | yes (no caption on page) | 22 embedded |
| Pilates (Centred) | yes | yes (2) | yes (2) | not present | not present | not present | yes (caption replaced) | 18 embedded |
| Florist (Sample & Stem) | yes | yes (3) | yes (2) | not present | yes (2) | yes (1) | yes (no caption on page) | 28 embedded |
| Fitness club (Arcline) | yes | yes (1) | not present | not present | yes (2) | yes (1) | yes (caption replaced) | 21 embedded |
| Nail salon (Glaze) | yes | yes (3) | yes (2) | yes (3) | yes (1) | not present | yes (caption replaced) | 15 embedded |
| Perfumery (The Resin Cabinet) | yes | yes (1) | yes (2) | yes (3) | not present | not present | yes (caption replaced) | 26 embedded |
| Wedding planner (Aubade) | yes | yes (3) | yes (3) | yes (2) | yes (2) | not present | yes (caption replaced) | 24 embedded |

Notes:
- Cocktail bar (Patefon): name only. It has no phone, email, address, social or map placeholders by design (bilingual Hebrew/English demo).
- Goldsmith (Oriel) and Fitness club (Arcline): no email placeholder; contact is form-only in these templates.
- Veterinary (Meadowlark): map activation replaces the sample map area with an embed and the sample address link with a Google Maps link.

## Warnings you may see

- `no standard phone/email placeholder found` - this template has no such placeholder; the field was left unchanged.
- `no address placeholder found ...` - address is only auto-replaced on templates using the standard sample-address line (Pizzeria, Nail salon, Perfumery, Wedding planner, Travel agency). Edit the HTML by hand for the others.
- `only the address line itself was replaced ...` - nearby copy (directions, neighbourhood names) still describes the sample location; read the contact section and edit it.
- `social <network>: no placeholder link found` - that network's placeholder link is not in this demo; skipped.
- `map_query given but no data-cz="map" placeholder found` - this demo has no sample map area; map not changed.
- `occurrence(s) of <name> are split across elements ... NOT replaced` - the name appears inside a split logo lockup; edit those letters/spans by hand.
- `hero_video: expected exactly 1 embedded video ... video NOT changed` - this demo's video layout is unusual; no change made (none of the 19 current templates shows this).
- `hero_video is N MB ...` - the clip is heavy; compress it (see Replacing the hero video).
- `hero_video requires video_caption` - the tool refuses to swap a video without a replacement caption (the old caption would mis-describe or mis-credit the client's clip).
- `this demo carries a sample-video caption the tool does not recognize` - the video was NOT changed; edit the caption by hand or report the template.
- `a replaced caption also carried a 'fictional business' note` - the SAMPLE DEMO bar still carries the disclosure; re-add the note near the video by hand if wanted.
- `manual 'Replace video/...' instruction line was only partially replaced` - read the film section and delete the leftover `video/...` fragment by hand.

## Self-test

A small marker-pack fixture plus config is included at the end of this file. Run:

```
python3 customize_demo.py fixture.html fixture.config.json -o out.html
```

Expected: business name, phone display + link, email text + mailto, address line, instagram link and map placeholder all replaced; four PASS lines; no FAIL lines; no `href="#"` placeholder links left in out.html.

fixture.html:
```html
<!doctype html><html><head><title>Fixture Salon</title></head><body>
<div class="dm-bar">SAMPLE DEMO - fictional business</div>
<h1>Fixture Salon</h1>
<a href="#" data-cz="phone">+00 000 000 0000</a>
<p>Call us: +00 000 000 0000</p>
<a href="mailto:hello@example.invalid">hello@example.invalid</a>
<span data-cz="address">12 Example Street (sample address)</span>
<a href="#" data-cz="social-instagram">Instagram</a>
<div class="mapbox" data-cz="map">Location preview (sample)</div>
<form action="#">Demo only - this form does not send anything.</form>
<p>Haircut Rs 500 (sample price)</p>
</body></html>
```

fixture.config.json:
```json
{"current_name":"Fixture Salon","business_name":"Kala Studio","phone_display":"+91 98000 11111","phone_href":"+919800011111","email":"kala@example.com","address":"5 MG Road, Pune","map_query":"MG Road, Pune","social":{"instagram":"https://instagram.com/kalastudio"}}
```
