# Customizing the sample demos

`customize_demo.py` rewrites the standardized placeholders in a demo pack: business name, phone, email, address, social links and (in packs that have one) the sample map area. Everything else stays as shipped: prices, hours, staff names and reviews remain visible sample content until you edit the HTML yourself.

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
  }
}
```

- `current_name`: the demo's exact current title text (copy it from the `<title>` tag). Required when `business_name` is set.
- `phone_display` and `phone_href` must be given together. `phone_href` is digits with a leading + (6-15 digits).
- `social`: object of network -> full https URL. Known networks: instagram, facebook, tiktok, youtube, linkedin, pinterest, twitter.
- `map_query`: replaces the sample map area with a live Google Maps embed for that address, and turns a sample map link into a real Google Maps link. Only use this for a business you are allowed to point at; the shipped demos deliberately show no real place.

## Tested field coverage per template

Measured by running the tool over all 19 current packs (November 2026). "yes (n)" = n placeholders replaced. "not present" = the demo has no placeholder for that field; the tool warns and skips it. Address replacement only works on the 5 templates using the standard sample-address line; on the other 14 the tool warns and you must edit the address in the HTML by hand.

| Template | Name | Phone | Email | Address | Social | Map |
|---|---|---|---|---|---|---|
| Travel agency (Binario Tre) | yes | yes (2) | yes (2) | yes (2) | not present | not present |
| Design studio (Onda) | yes | yes (3) | yes (3) | not present | yes (2) | not present |
| Cocktail bar (Patefon) | yes | not present | not present | not present | not present | not present |
| Dental studio (Brighthollow) | yes | yes (6) | yes (1) | not present | not present | not present |
| Home renovation (Blueline) | yes | yes (6) | yes (2) | not present | yes (2) | not present |
| Goldsmith (Oriel) | yes | yes (5) | not present | not present | not present | yes (1) |
| Boutique hotel (Hotel Ostro) | yes | yes (4) | yes (3) | not present | not present | not present |
| Brewery (Loud Kettle) | yes | yes (1) | yes (1) | not present | not present | yes (1) |
| Pizzeria (Monella) | yes | yes (3) | yes (2) | yes (1) | not present | not present |
| Restaurant (Sample Brasserie) | yes | yes (2) | yes (1) | not present | yes (2) | yes (1) |
| Interior studio (Pervenche) | yes | yes (1) | yes (2) | not present | not present | yes (1) |
| Veterinary (Meadowlark) | yes | yes (4) | yes (3) | not present | yes (1) | yes (2) |
| Bakery (Sample Bakehouse) | yes | yes (1) | yes (1) | not present | yes (2) | yes (1) |
| Pilates (Centred) | yes | yes (2) | yes (2) | not present | not present | not present |
| Florist (Sample & Stem) | yes | yes (3) | yes (2) | not present | yes (2) | yes (1) |
| Fitness club (Arcline) | yes | yes (1) | not present | not present | yes (2) | yes (1) |
| Nail salon (Glaze) | yes | yes (3) | yes (2) | yes (3) | yes (1) | not present |
| Perfumery (The Resin Cabinet) | yes | yes (1) | yes (2) | yes (3) | not present | not present |
| Wedding planner (Aubade) | yes | yes (3) | yes (3) | yes (2) | yes (2) | not present |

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
