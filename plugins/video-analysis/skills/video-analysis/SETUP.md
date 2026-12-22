# Setup guide (for Claude)

The user may have never used an API key or Google Cloud. Do the work for them, one step at a time, in plain words.
Skip any step that is already done.

`VA` below means `uv run --script "<this folder>/scripts/va.py"`. Always write out the real full path in commands
you give the user.

**Key rule: the API key must never appear in this chat.** Never ask for it, never read it from a web page,
screenshot or clipboard, and never print the key file. If the user pastes it anyway, tell them to delete that key in AI Studio
and make a new one.

Tell the user up front: this needs a Google account and is free to start. It needs no credit card, no billing account
and no visit to the Google Cloud console. Google requires users to be 18 or older.

Also tell them these two things before they make a key:

- **Limits:** the free tier has request limits for each model, which Google changes. Theirs are at
  https://aistudio.google.com/rate-limit and daily limits reset at midnight Pacific.
- **Privacy:** on the free tier, Google uses videos and answers to improve its products, and human reviewers may see
  them. Google says not to send sensitive or personal information. On the paid tier it does not use them that way.
  In the EEA, UK and Switzerland the paid-tier data terms apply to the free tier too.

## 1. Install the tools

Check with `command -v uv yt-dlp ffmpeg` (Windows: `where.exe uv yt-dlp ffmpeg`). Say what is missing, ask once, then
install it.

| | uv (required) | yt-dlp (for links) | ffmpeg (needed for YouTube) |
|---|---|---|---|
| Mac with Homebrew | `brew install uv` | `brew install yt-dlp` | `brew install ffmpeg` |
| Mac without it, Linux | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `uv tool install "yt-dlp[default]"` | Linux: the system package manager. Mac: install Homebrew from https://brew.sh first |
| Windows | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` | `winget install --source winget --id yt-dlp.yt-dlp` | installed with yt-dlp |

Local video files need only uv. If a tool is still not found after install, open a new terminal. YouTube
downloads also need the Deno runtime. Homebrew and winget install it with yt-dlp; otherwise see https://docs.deno.com/runtime/getting_started/installation/

## 2. Get a free Gemini API key

The page is https://aistudio.google.com/apikey

**If you have Claude in Chrome tools**, offer to open the page and guide them there:
1. Open the page. The user signs in to Google and accepts any terms personally. Wait for them.
2. Once the API keys page is open, stop: take no screenshots and read nothing on it, because a key can be visible.
   Tell the user what to do. New users usually already have a key in the list, and they open it and copy it. If there is
   none, they click **Create API key** and copy the new one.
3. Continue in the browser only after they say the key is saved (step 3) and that page is closed.

**If you do not have those tools**, offer both choices and let the user pick:
- Do it by hand: open the page, sign in, accept the terms, and click **Create API key** if no key is listed. Copy the
  key when step 3 says to.
- Install the extension first. It needs Chrome, Edge or another Chromium browser and a paid Claude plan. Add it from
  https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn and sign in with the same Claude
  account. Then restart with `claude --chrome`. `/chrome` shows the status.

If they already use Google Cloud, no project is made for them. They can choose **Import projects** under Projects.
If Google shows **Verification needed**, they scan a QR code with their phone. It is a one-time check.

## 3. Save the key

The user runs this command, not you. It reads the clipboard, shows nothing, and writes
`~/.config/video-analysis/.env`, readable only by them:

    ! VA save-key --clipboard

Order matters, because copying the command replaces a copied key. Tell the user to:
1. Copy the command (you give it with the full path), paste it into the Claude Code prompt, and not press Enter yet.
2. Go back to the browser and copy the key.
3. Return to Claude Code and press Enter.

If that fails, they run `VA save-key` in a normal terminal window and paste the key at the hidden prompt.
Afterwards, suggest they copy something else, to clear the key from the clipboard.

## 4. Test it

Run this on a 19-second public video:

    VA analyze "https://www.youtube.com/watch?v=jNQXAC9IVRw"

It should describe a man in front of elephants at a zoo. If it says the key was rejected, wait a minute and retry,
because new keys take a moment to start working. Then tell the user setup is done and to just paste a video link.

## 5. Optional billing

Suggest billing only if they hit limits often or want the paid privacy terms.

- **Cost:** an estimate of about $0.05 per minute of video from January 1, 2027, and about half that before then. A minute
  is roughly 19,000 input tokens plus a few thousand output tokens. Each run prints its own cost. Current prices:
  https://aistudio.google.com/docs/pricing
- **Turn it on:** on https://aistudio.google.com/api-keys click **Set up billing** next to the project. Google usually asks
  for a prepayment of at least $5. The user enters all payment details personally. Never fill these in.
- **Set a cap:** on https://aistudio.google.com/spend use **Monthly spend cap**, then **Edit spend cap**. Suggest $5 or $10.
  The cap can lag by about 10 minutes. Leave auto-reload off, so the prepaid balance is a second limit.
