# thumbnail-gpt

Created by Sunny Shekhar ([@sunnyshekhar9266](https://github.com/sunnyshekhar9266))

A Claude skill that makes YouTube thumbnails by driving ChatGPT image generation with your own reference images (face photo, game frame, logos).

- Browser route: uses a normal ChatGPT subscription.
- Optional API route: scripts/make_thumbnail.py (needs OpenAI API credit; key via OPENAI_API_KEY env var only).

- `docs/layouts.md`: which layout fits which kind of video.
- `scripts/add_text.py`: adds lettering, stickers, arrows and logos afterwards, free and offline.

See SKILL.md. No keys or private data are stored in this repo. The only pictures are the example thumbnails in `docs/examples`. Your own photos stay in your own folder.

## Requirements

- Claude (Claude Code) with this skill installed.
- **Browser route:** a browser tool Claude can drive, and a ChatGPT subscription already signed in at chatgpt.com. You sign in yourself; Claude never asks for your password.
- **Inputs for each video:**
  - One strong frame from the footage (if you only have the video, ffmpeg can pull a frame).
  - 1-3 real photos of your face.
  - The game logo and channel logo as PNG files.
  - The mood or title (decides lighting, colour and expression).
- **API route (optional):** Python, `pip install -r requirements.txt`, an OpenAI API key with credit (set in the `OPENAI_API_KEY` environment variable only), and `THUMB_REFS_DIR` pointing to a folder with `face\` and `logos\` subfolders.

## Install

### Easy way: let Claude do it

Paste this into Claude Code:

> Install this skill for me: https://github.com/sunnyshekhar9266/thumbnail-gpt-skill
> Put it in my Claude skills folder as `thumbnail-gpt` and install Pillow.

Then restart Claude Code (or start a new session).

Using the Claude app instead? Download this repo as a ZIP (**Code > Download ZIP**) and upload it as a skill, if your account allows custom skills.

**Three things only you can do:**

1. Install the Claude extension in Chrome from https://claude.ai/chrome and sign in with your Claude account.
2. Sign in to chatgpt.com in the same Chrome, and keep Chrome open. Never give Claude your password.
3. Have your pictures ready: a photo of your face, a frame from your video and the logos.

**Check that it works.** Ask Claude:

> Use the thumbnail-gpt skill. What do you need from me to make a thumbnail?

### Manual way

1. Download the skill into your Claude skills folder:
   - Windows (Command Prompt): `git clone https://github.com/sunnyshekhar9266/thumbnail-gpt-skill "%USERPROFILE%\.claude\skills\thumbnail-gpt"`
   - macOS / Linux: `git clone https://github.com/sunnyshekhar9266/thumbnail-gpt-skill ~/.claude/skills/thumbnail-gpt`
   - No Git? Use **Code > Download ZIP**, unzip it, rename the folder to `thumbnail-gpt` and move it into `.claude/skills` in your home folder.
2. Install Pillow, used for adding text: `pip install pillow`
3. Restart Claude Code, then do the three things above.

## Demo: your first thumbnail (browser route)

**What you need**
- A browser tool Claude can drive, with chatgpt.com already signed in (you sign in yourself; Claude never asks for your password).
- A scene frame (or the video, and Claude pulls a frame with ffmpeg).
- 1-3 photos of your face, and your game and channel logos as PNG files.

**Step 1. Put your references in one folder**

```
my-refs/
  scene.png          # a strong frame from the video
  face/happy.jpg     # your face, different expressions are better
  face/shocked.jpg
  logos/game.png
  logos/channel.png
```

**Step 2. Ask Claude**

> Use the thumbnail-gpt skill. Make a thumbnail for my video "I survived 6 stars for 5 minutes".
> Mood: shocked and intense. Scene: `my-refs/scene.png`, face: `my-refs/face/shocked.jpg`,
> logos: `my-refs/logos/game.png` and `my-refs/logos/channel.png`.

**Step 3. What happens**

1. Claude opens a new chat on chatgpt.com and uploads your images in order.
2. It sends a prompt that names each image, for example: "Image 1 is the game scene: keep as background. Image 2 is the real person: keep face and features exactly. Image 3 is the logo: place unchanged in the top right."
3. It waits about a minute, then checks the result: face still looks like you, logo is correct, no stray text, 16:9.
4. It shows you the thumbnail and asks before downloading or saving anything.

**Step 4. Tweak it by talking**

> Make the expression more shocked, and shrink the logo.

Claude replies in the same ChatGPT chat, so the references stay in context. Ask for 2-3 variants and pick one. Claude can then add the lettering with `scripts/add_text.py`, or you can add it in your own editor.

## You don't write the prompt, Claude does

If you already have a video (or a frame) and your pictures, you only tell Claude what the video is about. Claude writes the ChatGPT prompt for you, uploads your pictures, sends it and checks the result.

Just say, for example:

> Use thumbnail-gpt. My video is "I survived 6 stars for 5 minutes". Here is the video, my face photo and my game logo.

Claude then:

1. Pulls the best frame from your video with ffmpeg (or uses the picture you give it).
2. Looks at your pictures and numbers them (Image 1 = scene, Image 2 = your face, Image 3 = logo).
3. Picks a mood from your title (shocked, serious, calm) and decides lighting, colour and expression.
4. Writes the full prompt, like this:

```
Make a 16:9 YouTube thumbnail.
Image 1 is the game scene: keep it as the background.
Image 2 is the real person: keep the face and features exactly, expression: shocked, looking at the camera.
Image 3 is the game logo: place it unchanged in the top right.
Mood: intense, red and orange lighting, high contrast.
Do not add any text.
```

5. Uploads the pictures, sends the prompt, waits for the image and checks that the face and logo are correct.
6. Shows you the result and asks what to change. You only say things like "make it more shocked", Claude edits the prompt and tries again.

You never have to write or paste a prompt yourself. If you want to see or edit the prompt before it is sent, ask Claude to show it first.

## Example

A thumbnail made with the ChatGPT workflow for the video "What if you kill Mendez". The inputs were two game frames (one per character) and the game logo.

![Example thumbnail: KILL MENDEZ?](docs/examples/kill-mendez.jpg)

| | |
|---|---|
| **Mood** | Tense, red lighting, serious expressions |
| **Image 1** | Game frame of the main character, kept as the left half |
| **Image 2** | Game frame of Mendez, kept as the right half |
| **Image 3** | Game logo, placed unchanged in the top-left corner |
| **Prompt idea** | "Image 1 is the left character: keep face and features exactly. Image 2 is the right character: keep as is. Image 3 is the logo: place unchanged top left. Red split-screen, bold white and red lettering." |

### More examples with a real face

One face photo went in, and ChatGPT changed only the expression, light and scene. The lettering, arrows and tags were added afterwards. The person shown is the creator of this skill.

| Split face | Me against many | Arrow |
|---|---|---|
| ![Broke / Rich](docs/examples/broke-rich-face.jpg) | ![CS2 1v5](docs/examples/cs2-1v5-face.jpg) | ![Bigfoot?](docs/examples/bigfoot-face.jpg) |

Characters, game images and logos belong to their respective owners and are shown only as examples of the output.

## Demo: API route (optional)

For people with OpenAI API credit. The key is read only from the environment, never from a file.

```
pip install -r requirements.txt
set OPENAI_API_KEY=your-key-here
set THUMB_REFS_DIR=C:\path\to\my-refs
python scripts/make_thumbnail.py --out out --scene scene.png --prompt-file prompt.txt --dry-run
```

`--dry-run` shows what would be sent without spending credit. Remove it to generate 16:9 variants into `out/`.

## Add the lettering

```
python scripts/add_text.py --image raw.png --spec spec.json --font Bold.ttf --out thumbnail.jpg
```

Example `spec.json`:

```json
{
  "darken_bottom": true,
  "text": [{"t": "4-2", "x": 440, "y": 1030, "size": 300, "color": "#ff1c20", "anchor": "ms"},
           {"t": "4-5", "x": 1480, "y": 1030, "size": 300, "color": "#28ff6e", "anchor": "ms"}],
  "stickers": [{"t": "EP 9", "x": 50, "y": 45, "size": 62}],
  "arrows": [{"from": [1240, 215], "bend": [1120, 160], "to": [1000, 290]}],
  "logos": [{"file": "logos/game.png", "x": 40, "y": 40, "width": 230}]
}
```

Positions are pixels on a 1920x1080 picture. Use any bold font you have the right to use.

## Tips

- Use real logo files. If a generated logo looks wrong, paste the real one over it afterwards.
- Keep text off the generated image.
- One thumbnail idea per prompt.
