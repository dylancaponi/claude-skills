---
name: send-skill
description: Share one of the user's own skills or scripts with a friend or group chat. Makes a clean copy, checks it for secrets and for personal or embarrassing content, publishes it to the user's public GitHub repo after they approve, and writes the install texts. Use when the user says "send my X skill to a friend", "share this skill", "package this skill" or "publish my X skill".
---

# send-skill

Settings are in `~/.config/send-skill/`: `config.json` (author, repo, marketplace,
repo_dir) and `personal-patterns.txt` (private strings to block). If `config.json` is missing, do the setup at the end first.

Rules:
- Never change the original skill. Work only on the copy.
- Never put an unapproved copy in the public repo folder. Use `<repo_dir>-staging/<name>/`.
- Never open, print or copy a `.env` file. A `.env.example` with placeholders is fine.
- Never copy `personal-patterns.txt` anywhere.
- Approval to publish covers one skill, in the state the user saw.

## 1. Find it

If the skill is already published in the repo and has not changed, go to step 6. Otherwise search the descriptions in
`~/.claude/skills/*/SKILL.md` and `.claude/skills/*/SKILL.md`. If two match, ask which one. A bare script needs a new
SKILL.md around it. Share only what the user wrote or has the right to share.

## 2. Copy by allowlist

Name each file you copy: SKILL.md, the scripts it runs, the references it needs. Never use `cp -r` on the folder. Leave out
`.env`, caches, compiled files, logs, backups, `.git` and outputs.

```
<name>/.claude-plugin/plugin.json      name, version, description, author {"name": "..."} with no email
<name>/README.md                       what it does, the 2 install commands, setup, cost if any
<name>/skills/<name>/SKILL.md
<name>/skills/<name>/scripts/
```

## 3. Clean it and make it work on another computer

- Remove names, accounts, project numbers, password manager references, private paths and tools, and dated notes.
- Call scripts with `${CLAUDE_SKILL_DIR}/scripts/x.py`. Hardcoded paths break for the friend.
- Each missing tool or key gives a clear error with the install step.
- If it needs a key, the friend uses their own. Write short setup steps, and store the key outside the plugin folder,
  because an update replaces that folder. The key must never be pasted in the chat.

## 4. Scan, then read every file

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scan.py" "<staging folder>/<name>"
```
Exit 0 is no blockers, 1 is blockers, 2 is "the scan did not run", which is also a block. Fix the copy, not the pattern,
unless a hit is clearly false. Then read EVERY file in full, comments and examples included. The scanner cannot judge
meaning. Look for dating, health, money, work, named people, places, private projects, and examples that show what the
user searches for or watches.

Then show a short numbered report: (1) the files that go public, (2) what you removed, (3) anything questionable with the
exact words, (4) what the friend must set up. Ask for approval to publish to the public repo, and stop until the user says yes.

## 5. Publish (only after approval)

1. On an update, delete `<repo_dir>/plugins/<name>/` first, so removed files do not stay. Old versions remain in the
   public git history: if a removed file was sensitive, tell the user. Copy the approved files to `<repo_dir>/plugins/<name>/`. Add or update the entry in `.claude-plugin/marketplace.json`
   (`name`, `source` "./plugins/<name>", `description`). The entry name must equal the plugin.json name. On an update, raise
   `version`, or friends do not get it.
2. Scan the whole repo, and run `claude plugin validate <repo_dir>`.
3. Check that `git config user.email` is the user's GitHub noreply address, and that `git status` shows only this skill.
   Commit. The scan does not read git history, so before the push run `git fetch` and `git log --stat origin/main..HEAD`
   (first publish: `git log --stat`). It must show only the commit you just made, with only the approved files. If not,
   stop and tell the user. Then push.
4. Test the install from GitHub in a throwaway config, in one Bash call:

```bash
T=$(mktemp -d); CLAUDE_CONFIG_DIR=$T claude plugin marketplace add <repo> && CLAUDE_CONFIG_DIR=$T claude plugin install <name>@<marketplace>; echo $T
```
Then run the installed script once from `$T/plugins/cache/`. Do not hand over the text if this fails.

## 6. Write the text

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/friend_text.py" <name> "pulls the transcript from any YouTube video" --try "summarize this video"
```
Each block is one message, because a phone copies a whole message at a time. Never join them or change a command. Add
`--needs "a free Gemini API key"` if there is setup. Use `--sentence` for a friend who is not comfortable with commands.
Adjust the first and last messages to sound like the user.

Give the user the messages to send. If you have a messaging tool, send only after the user confirms the exact recipient and
wording. Send one message at a time, in order.

## Setup (first time only)

1. Check for `git`, `gh` and `gitleaks`. Offer to install what is missing (Mac: `brew install gh gitleaks`; Windows:
   `winget install GitHub.cli Gitleaks.Gitleaks`; Linux: `gh` from the package manager, `gitleaks` from
   https://github.com/gitleaks/gitleaks/releases because the apt version is too old).
2. If `gh auth status` fails, the user runs `gh auth login` and signs in personally. No GitHub account: they make one at
   https://github.com/signup
3. Ask which public author name to use, and where to keep the repo folder. Then run:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scan.py" --init --author "NAME" --repo GITHUB_USER/claude-skills --dir "FOLDER"
```
4. The user opens `~/.config/send-skill/personal-patterns.txt` and adds their own private strings: phone, street, employer,
   names. Offer to add them if they prefer. This file stays on their computer.
5. Create `.claude-plugin/marketplace.json` in the repo folder with `name` (the GitHub user name, lowercase), `owner.name`
   and an empty `plugins` list, plus a `.gitignore` for `.env` and caches. Run `git init -b main`, and set the public
   name and noreply address for this repo only: `git config user.name "NAME"` and
   `git config user.email USER@users.noreply.github.com`.
6. Create the public GitHub repo with `gh repo create` at the first publish, after the user approves it.
