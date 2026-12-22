# yt-transcript

Gives Claude Code the transcript of any YouTube video with English captions. It can also search YouTube. No API key.

You need Claude Code on a computer. Run these two commands in Claude Code, one at a time:

```
/plugin marketplace add dylancaponi/claude-skills
```
```
/plugin install yt-transcript@dylancaponi
```

Then paste a link and ask, for example:

> Summarize this video: https://www.youtube.com/watch?v=jNQXAC9IVRw

It uses the free tool [yt-dlp](https://github.com/yt-dlp/yt-dlp). If you do not have it, Claude offers to install it.
