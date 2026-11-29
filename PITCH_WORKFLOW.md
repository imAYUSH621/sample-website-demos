# Pitch workflow: personalizing a demo for a prospect

This is the end-to-end flow for turning one of the 19 hosted demos into a
personalized preview for a specific prospect. The goal from the original
request: drop the client's video in, fix the contact details, and pitch.

Honest status: the tool automates the business name, phone, email, social
links, map, hero video and its caption, individual photos (by number), and
exact-string text edits (menu items, prices, review text, address lines).
What still needs hand-editing in the HTML: anything split across elements
(logo letters), multi-element layout changes, and text you cannot match
exactly from the source. Every automated edit still needs a human look at
the rendered page before it goes to a prospect. See the per-template matrix
in CUSTOMIZE_GUIDE.md before promising a turnaround time.

## Steps

1. Pick the demo. Open the library index and choose the closest niche:
   https://imayush621.github.io/sample-website-demos/
2. Download the pack. Open the demo and save the page (Ctrl+S, "Web page,
   HTML only"), or download the file from the repo:
   https://github.com/imAYUSH621/sample-website-demos
3. Collect from the client: business name, phone, email, address, one or two
   social links, and a short video clip of their business (about 10 seconds).
   Compress the clip first:
   `ffmpeg -i client-clip.mp4 -vf scale=1280:-2 -t 10 -c:v libx264 -crf 27 -pix_fmt yuv420p -an client-clip-small.mp4`
4. Copy `example.customize.json`, fill in the client's values:
   - `current_name`: the demo's fictional business name (see the matrix in
     CUSTOMIZE_GUIDE.md).
   - `business_name`, `phone_display` + `phone_href`, `email`, `address`,
     `social`, `map_query` (the address as it should appear on Google Maps),
     `hero_video` (the compressed clip) + `video_caption` (one line
     truthfully describing the clip). `video_caption` is required with
     `hero_video`: the tool will not leave the sample video's caption or
     Pexels credit next to a client's footage.
   - `photos`: run `python3 customize_demo.py --list-photos DEMO.html`, pick
     the numbered images to replace with the client's photos.
   - `replace_text`: exact-string edits for menu items, prices, review text
     and (on the 14 templates marked "not present" for Address) the address
     line. Copy the strings exactly from the HTML source.
5. Run:
   `python3 customize_demo.py DEMO.html client.json -o client-demo.html`
   Read every line it prints. PASS lines must all pass; warnings tell you
   exactly which fields this template does not support automatically.
6. Hand-edit what remains (open client-demo.html in any text editor and
   search for "(sample"):
   - anything the tool warned about (unmatched text keys, cleared alt text,
     positional photo checks, fragments like the Veterinary template's
     leftover "video/..." instruction line),
   - text split across elements (logo lockups) and any layout changes,
   - staff names/story text you did not cover with replace_text,
   - nearby captions the tool printed as "nearby text to review".
7. Check the result: open client-demo.html in a browser. Confirm the video
   plays, the caption matches the client's clip, the phone/mail/social links
   are the client's, the map shows the client's area, and the SAMPLE DEMO
   bar is still at the bottom (remove it only for a real client delivery,
   never for a pitch of a fictionalized template).
8. Pitch: send the file or host it. Each demo is one self-contained HTML
   file, so it can go over WhatsApp/email or any static host.

## What the tool guarantees

- It never silently leaves a placeholder: unsupported fields produce explicit
  warnings, and safety checks (SAMPLE DEMO bar, demo-only form, sample
  markers, complete name replacement) print PASS/FAIL on every run.
- It refuses to swap the video without a replacement caption, and refuses to
  write output if a recognized caption survives replacement.

## What it does not do

- Anything not expressible as an exact source string: split-element text
  (logo letters), layout/structure changes, new sections. Those are manual
  HTML edits.
- Note on maps: `map_query` puts a live Google Maps embed/link for an address
  on the page. It does NOT connect or manage the client's Google Business
  Profile; that is a separate manual step outside this tool.
- Turning the demo into a real business site: booking/contact forms stay
  demo-only by design.
