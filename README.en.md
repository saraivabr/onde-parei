<p align="center">
  <img src="docs/assets/abertura.gif" width="100%" alt="In Portuguese: someone types 'Where did I leave off?'. A red bookmark ribbon slides down the afternoon, past a recipe, email and cat videos, and stops at the kitchen budget. The answer: you stopped at the flooring, halfway through the math.">
</p>

<p align="center"><a href="README.md">Português</a> · English</p>

# You left off somewhere. Your Mac knows where.

**Onde parei ("where I left off") is a bookmark for your Mac, inside Claude.**

You were pricing the kitchen floor. You needed the square footage, so you texted the contractor. While you waited, you checked the bank. Then a cat video. Then another one. An hour later the spreadsheet is still open and you have no idea what you were about to type.

Books have bookmarks. Work on a computer doesn't. Now you can just ask Claude *"where did I leave off?"* and get the app, the time and the half-finished line.

## Where the memory comes from

ChatGPT for Mac has a feature called [Computer History](https://learn.chatgpt.com/docs/customization/computer-history). When it's on, it logs clicks, typing, windows and websites to files on your computer, with no screenshots or audio. This plugin teaches Claude to read those files. It never writes, deletes or turns on capture.

Details last up to 48 hours, a limit set by OpenAI. Summaries stay until you delete them.

## See it work

No ChatGPT or Claude needed, only Python 3.9+. It runs on a made-up afternoon:

```bash
git clone https://github.com/saraivabr/onde-parei.git
cd onde-parei
python3 exemplos/demo.py --lang en
```

## Install

1. In ChatGPT for Mac, go to **Settings > Integrations > Computer history > Turn on**. It is off by default. OpenAI lists it for Pro, Business and Enterprise plans in supported regions.
2. In Claude Code:

```
/plugin marketplace add saraivabr/onde-parei
/plugin install onde-parei@onde-parei
```

3. Ask *"where did I leave off?"*

## What about my passwords?

Run `python3 testes/sigilo.py`. It plants fake secrets in a log and shows what gets through.

- ✅ **Hidden:** password fields, fields labeled CVV or token, API keys in known formats, "password: ..." in text, and credentials or codes inside links.
- ❌ **Still visible:** a password typed in Terminal, or one dropped unlabeled into a chat.

The plugin makes no network requests. Whatever Claude looks up does become part of your conversation and is sent to Anthropic, including messages from other people that were on your screen. Pause capture from the ChatGPT menu bar icon before anything sensitive, and read [SECURITY.md](SECURITY.md) (in Portuguese) first.

## When not to use it

- You don't use ChatGPT on a Mac. It does the logging.
- You want to monitor someone else. This is for looking at your own day.
- You need proof of hours worked. It counts clicks and keystrokes, not minutes.
- Your work is confidential. What's on your screen includes other people's lives.

## Status

Version 0.2. The timeline, search, secret filter and English output all work. Every change is tested on macOS and Linux with made-up data. Real use so far is on a single Mac, so [reports from other Macs](https://github.com/saraivabr/onde-parei/issues) help a lot. Please don't paste your own log.

The log format belongs to OpenAI, and a ChatGPT update can change it. If that happens, the plugin tells you the answer may be incomplete. Pausing and choosing what gets recorded happens in ChatGPT; this plugin only reads.

---

<p align="center">By <a href="https://saraiva.ai">Fellipe Saraiva</a> · <a href="LICENSE">MIT License</a> · Made in Brazil 🇧🇷</p>

<p align="center"><sub>Independent project, not affiliated with OpenAI or Anthropic. ChatGPT, Codex and Claude are trademarks of their respective owners.</sub></p>
