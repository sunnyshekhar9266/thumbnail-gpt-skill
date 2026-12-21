# thumbnail-gpt

A Claude skill that makes YouTube thumbnails by driving ChatGPT image generation with your own reference images (face photo, game frame, logos).

- Browser route: uses a normal ChatGPT subscription.
- Optional API route: scripts/make_thumbnail.py (needs OpenAI API credit; key via OPENAI_API_KEY env var only).

See SKILL.md. No keys, photos or personal data are stored in this repo.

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

1. Copy this folder into your Claude skills folder, named `thumbnail-gpt`:
   - Windows: `%USERPROFILE%\.claude\skills\thumbnail-gpt`
   - macOS / Linux: `~/.claude/skills/thumbnail-gpt`
2. Restart Claude Code (or start a new session). The skill is picked up from `SKILL.md`.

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

Claude replies in the same ChatGPT chat, so the references stay in context. Ask for 2-3 variants and pick one. Add the title text yourself in your editor so it stays editable.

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

Characters and logo belong to their respective owners and are shown only as an example of the output.

## Demo: API route (optional)

For people with OpenAI API credit. The key is read only from the environment, never from a file.

```
pip install -r requirements.txt
set OPENAI_API_KEY=your-key-here
set THUMB_REFS_DIR=C:\path\to\my-refs
python scripts/make_thumbnail.py --out out --scene scene.png --prompt-file prompt.txt --dry-run
```

`--dry-run` shows what would be sent without spending credit. Remove it to generate 16:9 variants into `out/`.

## Tips

- Use real logo files. If a generated logo looks wrong, paste the real one over it afterwards.
- Keep text off the generated image.
- One thumbnail idea per prompt.
