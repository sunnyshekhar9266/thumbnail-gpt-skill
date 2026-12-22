---
name: thumbnail-gpt
description: Make YouTube thumbnails by driving ChatGPT's image generation with real reference images (the creator's face photo, a frame from the video, logos). Use when the user wants a thumbnail made from the scene, their own face and their logos, or wants to automate the manual "paste a prompt into ChatGPT" step. Works with a normal ChatGPT subscription through the browser; an optional API script is included for users with OpenAI API credit.
---

# Thumbnail via ChatGPT

Instead of writing a prompt and having the user paste it into ChatGPT by hand, upload the
references and submit the prompt for them, then check the result.

## Inputs to collect per video
- **Scene**: one strong frame from the footage (pull it with ffmpeg if the user gives a video).
- **Face photos**: 1-3 real photos of the creator, ideally with different expressions.
- **Logos**: the game logo and channel logo as PNGs. Use the real files, never ask the model to redraw a logo.
- **Mood / title**: decides lighting, colour and expression (shocked, serious, calm).
- **Layout**: pick one from `docs/layouts.md` that fits the title.

Before anything else:
- The creator's own face is the default. Use game characters instead only when the user asks.
- Look in the user's project folder for the real title, notes and score, and use those facts.
- Ask before spending credits on any paid image tool or API, and say the price.
- If this skill cannot be followed (no browser, no upload), say so before making something another way.

## Writing the prompt (Claude does this, the user never has to)
1. Look at every reference image and number them in upload order.
2. Choose the mood from the title, then lighting, colour and expression.
3. Fill this template and send it (show it to the user first if they ask):
```
Make a 16:9 YouTube thumbnail.
Image 1 is the scene: keep it as the background.
Image 2 is the real person: keep the face and features exactly, expression: <expression>.
Image 3 is the logo: place it unchanged in the <corner>.
Mood: <mood>, <lighting and colour>.
Put the person big on the <side>, about 40% of the width, from the chest up. Do not beautify or change the features.
Leave the <corner or bottom> darker and free of important detail, because text is added there later.
Keep the bottom right corner free of important detail.
Do not add any text, arrows, badges, watermark, border or rounded corners.
```
4. Clean the scene frame first: crop out webcam, chat, subtitles and game HUD.
5. On feedback, change only the part the user mentioned and resend in the same chat.

## Route A: browser (uses the ChatGPT subscription, no extra cost)
Requires a browser tool the assistant can drive and a browser already signed in to chatgpt.com.
Never type or ask for the user's password; if logged out, ask the user to sign in themselves.

1. Open chatgpt.com in a new chat.
2. Upload the images through the page's hidden file input (do not click the upload button, it opens a native dialog). Upload order = image numbers.
3. Click inside the text box itself, not on an attached picture: that opens a preview and the typing is lost. Check the prompt is in the box before sending.
4. Type a prompt that names each image: "Image 1 is the game scene: keep as background. Image 2 is the real person: keep face and features exactly. Image 3 is the logo: place unchanged in the top right."
5. Send, wait about a minute, open the result large.
6. Check: face still looks like the person, logo is correct, no stray text, composition is 16:9.
7. Iterate by replying in the same chat ("make the expression more shocked", "logo smaller").
8. Ask the user before downloading or saving any file.
9. For several videos, use one new chat per video.

**No upload tool?** Ask the user to attach the pictures in ChatGPT, then do the rest. If ChatGPT is not possible at all, offer Route C.

## Route B: API script (optional, needs OpenAI API credit)
`scripts/make_thumbnail.py` sends the same references to the image-edit API and saves 16:9 variants.
An API key is billed separately from a ChatGPT plan.

```
pip install -r requirements.txt
set THUMB_REFS_DIR=path\to\refs      # contains face\ and logos\ subfolders
python scripts/make_thumbnail.py --out out --scene frame.png --prompt-file prompt.txt --dry-run
```
The script sends every file in `logos\` (up to 6), so keep only this video's logos there, or use `--no-logos` with `--ref logo.png`.
Remove `--dry-run` to generate. The key is read only from the `OPENAI_API_KEY` environment variable.

## Route C: no AI image (free)
Build the thumbnail from real frames and transparent character cut-outs with Pillow: background, character, shadow, lettering.
Expressions cannot be changed this way. Use it when the user wants no image generation.

## Lettering
Generated text is unreliable, so add it afterwards with `scripts/add_text.py` (Pillow only):
```
python scripts/add_text.py --image raw.png --spec spec.json --font Bold.ttf --out thumbnail.jpg
```
The spec holds text, stickers, arrows and logos, see the top of the script. It also saves a phone-size preview.

## Final checks
- Look at the phone-size preview (168 px wide). If it is not clear, simplify.
- The YouTube duration box covers the bottom right corner.
- 1920x1080 JPG, under 2 MB.
- Warn the user about drugs, weapons, blood or nudity in the picture: ads or age limits may be affected.
- Tell the user which parts were invented by the model.

## Quality rules
- Real face and real logos in, verified out. If the logo is wrong, paste the real logo file over it afterwards.
- No AI-looking art style if the creator's audience dislikes it; keep the scene recognisable and the face real.
- Keep text off the generated image; add lettering separately so it stays editable.
- One thumbnail idea per prompt. Offer a second version when two layouts both fit, so the user can A/B test.

## Security and privacy
- Never write an API key, token or password into a file, prompt, commit or chat. Environment variable only.
- Face photos, logos and generated thumbnails stay local. `.gitignore` excludes `refs/`, images and outputs.
- Do not upload a person's photo to a service unless that person (the user) asked for it.
