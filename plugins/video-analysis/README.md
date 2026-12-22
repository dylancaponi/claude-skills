# video-analysis

A Claude Code plugin that lets Claude use a whole video: what is said and what is on screen, including text, charts,
slides and demos. It sends the video to Google Gemini and reads back the result.

You need Claude Code on a computer. Run these two commands in Claude Code, one at a time:

```
/plugin marketplace add dylancaponi/claude-skills
```
```
/plugin install video-analysis@dylancaponi
```

Then start a new chat and tell Claude: **"set up video analysis"**. Claude installs what is missing and helps you get a free
Gemini API key. No credit card is needed.

Then paste a video link (YouTube, Instagram, TikTok) or a file path and ask about it:

> What does the chart at 4:10 in this video show? https://www.youtube.com/watch?v=...

Your videos go to Google. On the free tier, Google can use them to improve its products, so do not send private ones.
Your API key stays on your computer, in `~/.config/video-analysis/.env`.
