# GitHub profile README template

A clean, minimal GitHub profile README that you fill in with one settings file.
It builds a header card, link buttons, project cards, an experience card, highlight cards and a stack
panel as SVG images that switch between light and dark themes automatically.

Everything lives in `profile.json`. The script `build.py` turns it into `README.md` and an `assets/` folder.
No packages to install; you only need Python 3.

---

## Quick start

1. **Create your profile repo.** On GitHub, create a **public** repo named exactly like your username
   (for `octocat` that is `octocat/octocat`). Leave "Add a README" unticked.
2. **Copy this `template/` folder** into it, or into a folder on your computer.
3. **Edit `template/profile.json`** with your own details (see the reference below).
4. **Build it:**
   ```powershell
   python template/build.py
   ```
   This writes `README.md` and `assets/` into the folder above `template/`, so they land at the top of your repo.
5. **Commit and push** the new `README.md` and `assets/` folder.
6. **Show it on your profile.** Open your repo page on GitHub. If you see the banner saying the repo is a
   special repository, click **Share to Profile**. Then refresh `github.com/<your-username>`.

To preview without touching your repo, build somewhere else and open the result in a browser:

```powershell
python template/build.py --out preview
```

---

## What each part of `profile.json` does

| Key | What it controls |
| :-- | :-- |
| `name` | Your name, shown large in the header card |
| `alt_text` | Text read by screen readers for the header image |
| `greeting` | Small line above your name, e.g. `hello there, i'm` |
| `tagline` | The line under your name. `bold1` and `bold2` are shown in bold |
| `subline` | Small monospace line under the tagline |
| `about` | Up to **5** `[label, value]` rows in the "about me" panel |
| `links` | Buttons under the header. `type` is `linkedin`, `email`, `github` or `website` |
| `projects` | Project cards. Set `url` to the repo link, or `null` for a private repo (shows a lock) |
| `experience` | One experience card with a title, organisation, period and 1 to 5 bullets. Remove the key to hide it |
| `highlights` | Smaller cards for hackathons, awards, volunteering. Remove the key to hide them |
| `stack` | Rows of `[category, [items...]]` shown as chips |

Any section you remove from the file is left out of the README.

### Fitting your text

Cards are fixed-size images, so keep text short:

- **Project and highlight descriptions:** about 170 characters at most (three short lines).
- **Tags:** two to four short tags per card.
- **Experience bullets:** about 95 characters each, so they stay on one line.
- **Stack rows:** a row holds roughly 55 characters of item names before it runs past the edge.
  If a row is too long, split it into two categories.
- **Card ids:** each project and highlight needs a unique `id` (letters and numbers). It is used for the file name.

---

## Customising the look

- **Colours:** edit the `THEMES` block near the top of `build.py`. `acc` is the accent colour used for
  tags, the underline and icons. Change it in both `light` and `dark`.
- **Section names:** the headings (`projects`, `experience`, `highlights`, `stack`) are written in the
  `readme()` function in `build.py`.
- **More link icons:** add a new entry to `ICONS` in `build.py`, then use its name as a link `type`.
- **Animation:** the cards fade in and the header underline draws once. Visitors who prefer reduced motion
  see no animation.

---

## Good to know

- **Re-run `build.py` after every change** to `profile.json`, then commit the updated `README.md` and `assets/`.
- **Rebuilding rewrites `README.md` and every file in `assets/` that it generates.** Don't hand-edit those;
  edit `profile.json` or `build.py` instead.
- **Delete files you no longer need.** If you rename or remove a project, delete its old
  `assets/proj-<id>-*.svg` files.
- **Private repos** can't be linked, so give them `"url": null`. The card then shows a lock and "private repo".
- **Only claim what is true.** Profile pages get read by recruiters; keep metrics, dates and results accurate.

---

## Troubleshooting

| Problem | Fix |
| :-- | :-- |
| README doesn't appear on my profile | The repo must be public, named exactly like your username, with `README.md` at the top level. Click **Share to Profile** on the repo page if you see it |
| Images look broken | Make sure `README.md` and the `assets/` folder sit side by side at the top of the repo |
| Text is cut off on a card | Shorten the description, tags or bullet; see "Fitting your text" |
| Changes don't show | Re-run `python template/build.py`, commit, push, then hard-refresh the profile (Ctrl+Shift+R) |
