# send-skill

Share your own Claude Code skills with friends, without sharing your API keys or anything embarrassing.

You need Claude Code on a computer and a free GitHub account. Run these two commands in Claude Code, one at a time:

```
/plugin marketplace add dylancaponi/claude-skills
```
```
/plugin install send-skill@dylancaponi
```

Then start a new chat and say, for example:

> Send my recipe skill to a friend

Claude makes a clean copy, checks it, and shows you what it removed. After you approve, it publishes the copy to a public
repo on your GitHub and gives you a short text with the install commands. Your original skill is never changed.

The scan catches many secrets, but not all of them. Read the copy yourself before you approve it.
