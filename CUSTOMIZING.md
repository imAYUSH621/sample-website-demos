# Customizing your website demos

Every demo in this library is a **single HTML file**. Everything it needs (styles, fonts, scripts, photos, video) is embedded inside that one file, so each demo is easy to copy, host and adapt. No build step, no server-side code, no database.

The demos live at https://imayush621.github.io/sample-website-demos/ and the source files are in https://github.com/imAYUSH621/sample-website-demos (click any file, then use the download button).

## What a demo is made of

- One `.html` file per business type (for example `12-pizzeria.html`).
- A dark "SAMPLE DEMO" bar on each section, and "(sample)" markers beside every price, hour, address, phone number and quote. These mark fictional content so a visitor never mistakes the demo for a real business.
- Photos and a short video clip, all from Pexels (free for commercial use). Credits for every file are in `THIRD_PARTY_NOTICES.md` in the same repository.

## How to make one your own

Open the HTML file in any text editor (Notepad, TextEdit, VS Code). Everything below is a search-and-replace or a small edit.

### 1. Business name and wording

Search for the fictional business name (for example "Monella") and replace it with the real one. Headings, paragraphs and button labels are plain text inside the file; edit them like a document. Keep the tone consistent: short sentences, concrete details.

### 2. Prices, hours, address, phone, email

Every concrete detail carries a marker: `(SAMPLE)`, `(sample address)`, `(Sample hours.)`, `(Sample schedule.)`. Search for these markers to find each spot quickly, replace the detail with the real one, and delete the marker.

Phone numbers are placeholders: `+00 000 000 0000` in the text and `tel:+000000000000` in the link. Replace both with the real number (the `tel:` version has no spaces, for example `tel:+919876543210`).

Email placeholders use `hello@example.invalid`. Replace with the real address. Social links labelled "sample link" can be pointed at real profiles or deleted.

### 3. Photos

Photos are embedded as base64 text inside `src="data:image/jpeg;base64,..."`. To swap one:

1. Pick a replacement photo. Make sure you have the right to use it (your own photos, or free-licence ones such as Pexels).
2. Resize it to roughly the same shape as the original and keep it under ~1 MB so the page stays fast.
3. Convert it to base64. Any "image to base64" tool works; on a computer with Python installed, this one line does it:
   `python3 -c "import base64;print(base64.b64encode(open('photo.jpg','rb').read()).decode())" > photo.txt`
4. In the HTML, find the `data:image/jpeg;base64,` string for the photo you are replacing (each one has an `alt="..."` text nearby describing it) and replace everything after `base64,` up to the closing quote with your new string.
5. Update the `alt="..."` text so it describes your new photo, and update any "(sample ...)" caption.

### 4. Video clip

Each demo has one short looping clip. In the HTML it looks like:

`<video ... poster="data:image/jpeg;base64,..."> <source src="data:video/mp4;base64,..." type="video/mp4"></video>`

To replace it, either embed a new mp4 the same base64 way as photos (keep clips under ~15 MB), or host the mp4 anywhere and point `src` at its URL instead, for example `src="https://yoursite.com/clip.mp4"`. Replace the poster image the same way as a photo; the poster is what shows while the clip loads. Update the caption that names the clip.

### 5. Map

Demos about fictional places show a dashed "Location preview (sample)" panel instead of a real map. To put a real map in its place:

1. In Google Maps, search the address, click Share, then "Embed a map", and copy the `<iframe ...>` code.
2. In the HTML, find the panel (search for `Location preview (sample)`) and replace that whole dashed box with the iframe code.

Demos set in real cities already use a Google embed; swap its `src` URL for your own address the same way.

### 6. Contact or booking form

The forms are demo-only: they never send anything, and the page says so ("Demo only. Your request was not sent anywhere."). To make a form live you need a form service (for example Formspree or your own back end). Point the form's `action` at the service and adjust the script that shows the demo message, or ask whoever maintains your site to wire it up. Until then, leave the demo behaviour and wording in place so visitors are never misled.

### 7. Removing the sample labelling

Once every price, hour, quote, name and contact detail is real, remove:

- the dark "SAMPLE DEMO" bars (search for `SAMPLE DEMO`),
- the sample-wall headings and "Sample quote" tags (replace with real testimonials only if you have permission from those customers),
- any remaining "(sample ...)" markers.

Never leave fictional quotes, prices or addresses looking real on a live business site.

## Licences and credits

- Template code: MIT licence (full text in `THIRD_PARTY_NOTICES.md`). You may adapt and reuse it, including commercially; keep the licence notice somewhere in your project.
- Photos and videos: Pexels licence, free for commercial use, no attribution required. Every photo and clip used is listed with its source page in `THIRD_PARTY_NOTICES.md`. If you swap in your own media, the credits for removed files no longer apply.
- Fonts: open-licence (OFL or similar); see the same notices file.

## Hosting

Each single file can be hosted almost anywhere: GitHub Pages (as this library does), Netlify Drop, or any web host. Upload the file, open the URL, done.
