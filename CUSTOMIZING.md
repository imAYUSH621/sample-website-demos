# Customizing your website demos

Each demo in this library is a **single HTML file** you can copy, host and adapt. There is **no admin panel**: customizing means editing the HTML file directly, as described below. For the standard placeholders (business name, phone, email, address, social links) there is also a small Python tool that does that first pass for you, covered in the next section; everything else is still manual editing. If you are not comfortable editing HTML, hand the file to whoever maintains your website; everything here is standard editing they will know.

The demos live at https://imayush621.github.io/sample-website-demos/ and the files are in https://github.com/imAYUSH621/sample-website-demos (open any file, then use the download button).

## What is inside a demo file, and what is not

Embedded inside the HTML file itself:

- All layout and styling (CSS) and all behaviour (JavaScript).
- Every photo and the short video clip, encoded as base64 data.

Loaded from outside services each time the page is viewed:

- **Fonts**, from Google Fonts (fonts.gstatic.com). If Google Fonts is unreachable the page still works, but text falls back to a system font and looks plainer.
- **The map**, in demos that show one, from Google Maps. If it cannot load, the rest of the page is unaffected.

So a demo needs an internet connection to look exactly as designed. There is no offline guarantee.

Each page opens with a dark "SAMPLE DEMO" bar across the top, and sample details are flagged with markers like "(sample)", "(SAMPLE)" or "Sample quote". These mark fictional content so a visitor never mistakes the demo for a real business.

## The customization tool (the quick, partial way)

The repository includes a small Python tool, `customize_demo.py`, that replaces the standard contact and name placeholders for you. It is a shortcut, not a full customization: it changes only the fields listed below and deliberately leaves everything else as sample content.

**Prerequisite:** Python 3.8 or newer (no packages to install), a copy of the packed demo file (for example `13-nail-salon.html`), and a small config file describing your business.

**Config file** (save as `my-business.json`, edit the values):

```json
{
  "current_name": "Glaze",
  "business_name": "Nails by Priya",
  "phone_display": "+91 98000 12345",
  "phone_href": "+919800012345",
  "email": "priya@example.com",
  "address": "22 M.G. Road, Pune 411001",
  "social": {
    "instagram": "https://instagram.com/nailsbypriya"
  }
}
```

`current_name` must be the demo's existing fictional name exactly as written on the page (for example "Glaze" or "The Resin Cabinet"). Every other field is optional; leave one out and the tool leaves that placeholder untouched.

**Command:**

```
python3 customize_demo.py 13-nail-salon.html my-business.json -o my-website.html
```

The tool prints a report: how many occurrences of each field it replaced, any fields it could not find (a warning, not a failure), and how many "(sample ...)" markers remain. Substitutions are designed to stay in visible page text and skip scripts, stylesheets, comments and embedded assets. In the two tested demo packs, every substitution left the page's code and media intact (the test script verifies this); because the tool edits by pattern-matching, treat that as tested behaviour on those packs, not a guarantee on every file. A test script, `test_customize_demo.sh`, ships alongside it so you can re-run those tests yourself: `bash test_customize_demo.sh` from the repository directory.

**What it replaces:** the business name in visible text, the phone number (text and `tel:` link), the email (text and `mailto:` links), the full sample address line, and social-media placeholder links when the demo has them.

**What it never touches:** the booking/contact form (it stays demo-only and sends nothing), prices, opening hours, staff names and biographies, photos, the video, the map, reviews, the SAMPLE DEMO bar, and "(sample ...)" markers other than the address it genuinely replaced. It also does not touch the wording around the address: directions, neighbourhood names and "find us" copy still describe the sample location, and the tool warns you about this when it replaces an address. A logo that is split across several elements (for example "The Resin Cabinet" set on three lines) cannot be safely auto-replaced; the tool warns you when it finds one, and you edit that occurrence by hand.

**After running it**, do everything in "How to make one your own" below that the tool did not cover, then run the hosting checks at the end of this guide. The tool was tested against the nail-salon and perfumery demo packs only. All other demos are UNTESTED with it: it may find fewer placeholders or none, so read the report it prints and check the result yourself rather than assuming it worked.

## How to make one your own

Open the HTML file in any text editor (Notepad, TextEdit, VS Code). Everything below is search-and-replace or a small edit.

### 1. Read the whole page first

The "(sample)" markers are **an aid, not a guarantee**. They flag the sample details that were noticed when the demo was built, but they are not a complete list of everything fictional: wording, names, claims and details differ per demo, and some sample content may not carry a marker. Before any version goes live, read the entire page end to end and check every name, price, hour, date, quote, statistic and claim yourself.

### 2. Business name and wording

Search for the fictional business name (for example "Monella") and replace it with the real one. Headings, paragraphs and button labels are plain text inside the file; edit them like a document. Keep the tone consistent: short sentences, concrete details.

### 3. Prices, hours, address, phone, email

Search for the markers `(SAMPLE)`, `(sample address)`, `(Sample hours.)`, `(Sample schedule.)` to find the spots that were flagged, replace each detail with the real one, and delete the marker. Then keep hunting: any number, time or claim that is still fictional must go, marker or not.

Phone numbers are placeholders: `+00 000 000 0000` in the text and `tel:+000000000000` in the link. Replace both with the real number (the `tel:` version has no spaces, for example `tel:+919876543210`).

Email placeholders use `hello@example.invalid`. Replace with the real address. Social links labelled "sample link" can be pointed at real profiles or deleted.

### 4. Photos

Photos are embedded as base64 text inside `src="data:image/jpeg;base64,..."`. To swap one:

1. Pick a replacement photo you have the right to use (your own photos are simplest).
2. Resize it to roughly the same shape as the original and keep it under ~1 MB so the page stays fast.
3. Convert it to base64. Any "image to base64" tool works; on a computer with Python installed, this one line does it:
   `python3 -c "import base64;print(base64.b64encode(open('photo.jpg','rb').read()).decode())" > photo.txt`
4. In the HTML, find the `data:image/jpeg;base64,` string for the photo you are replacing (each one has an `alt="..."` text nearby describing it) and replace everything after `base64,` up to the closing quote with your new string.
5. Update the `alt="..."` text so it describes your new photo, and update any "(sample ...)" caption.

### 5. Video clip

Each demo has one short looping clip. In the HTML it looks like:

`<video ... poster="data:image/jpeg;base64,..."> <source src="data:video/mp4;base64,..." type="video/mp4"></video>`

To replace it, either embed a new mp4 the same base64 way as photos (keep clips under ~15 MB), or host the mp4 anywhere and point `src` at its URL instead, for example `src="https://yoursite.com/clip.mp4"`. Replace the poster image the same way as a photo; the poster is what shows while the clip loads. Update the caption that names the clip.

### 6. Map

Demos about fictional places show a dashed "Location preview (sample)" panel instead of a real map. To put a real map in its place:

1. In Google Maps, search the address, click Share, then "Embed a map", and copy the `<iframe ...>` code.
2. In the HTML, find the panel (search for `Location preview (sample)`) and replace that whole dashed box with the iframe code.

Demos that already show a Google map embed use the same `<iframe>`: swap its `src` URL for your own address the same way.

### 7. Contact or booking form

The forms are demo-only: they never send anything, and the page says so ("Demo only. Your request was not sent anywhere."). To make a form live you need a form service (for example Formspree) or your own back end. Point the form at the service and adjust the script that shows the demo message, or ask whoever maintains your site to wire it up. Until then, leave the demo behaviour and wording in place so visitors are never misled.

### 8. Removing the sample labelling

Once every name, price, hour, quote and contact detail is real, remove:

- the dark "SAMPLE DEMO" bars (search for `SAMPLE DEMO`),
- the sample-wall headings and "Sample quote" tags (replace with real testimonials only if you have those customers' permission),
- any remaining "(sample ...)" markers.

Never leave fictional quotes, prices or addresses looking real on a live business site.

## Licences and credits

The exact terms live at these links; check them yourself before relying on them, especially for commercial use. Summaries below are as of November 2026 and may change.

- **Template code: MIT licence.** Full text in `THIRD_PARTY_NOTICES.md` in the repository and at https://opensource.org/license/mit . In short: you may adapt and reuse the code, including commercially, as long as you keep the licence and copyright notice with it.
- **Photos and video: Pexels licence**, https://www.pexels.com/license/ . Per that page: the media is free to use, attribution is not required, and modification is allowed. The same page lists restrictions, including: identifiable people may not be shown in a bad light or offensively; unaltered copies may not be sold as products (for example prints or posters); people or brands in the imagery may not be presented as endorsing your product; the media may not be redistributed on other stock platforms; and it may not be used as part of a trade-mark, design-mark, trade-name, business name or service mark. If any of those touch your plans, read the licence page in full or choose your own media instead.
- **Fonts: SIL Open Font License**, https://openfontlicense.org/ (free to use and embed, with conditions on reselling the fonts themselves). Fonts are served by Google Fonts under its own terms.

Every photo and clip used in the demos is listed with its source page in `THIRD_PARTY_NOTICES.md`. If you swap in your own media, the credits for removed files no longer apply.

## Hosting and post-upload checks

Each single file can be hosted almost anywhere: GitHub Pages (as this library does), Netlify Drop, or any web host. Uploading is not the last step. After uploading:

1. Open the live URL in a fresh browser window and confirm the page loads, not just that the upload reported success.
2. Scroll the whole page: check that photos and the video appear and your edits show up.
3. Open it on a phone (or your browser's mobile view) and scroll again.
4. Submit the form once to confirm it behaves the way you expect.
5. Click every link: phone, email, socials, map.
6. Search the page for "SAMPLE" one last time to catch any leftover sample wording.

Only share the link once all six checks pass.
