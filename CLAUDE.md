# VideoEditor: Claude is the video editor for Instagram @srirajspeaks

The creator makes English-first Hinglish explainer reels (tech "how it works", interview-prep concepts, sometimes
fitness) and appears on camera. Talk to them in simple English. They often follow along on their phone.

**Before doing anything, read these memories** (in the auto-memory folder):
- `reel-editing-workflow.md`: the step-by-step order we always follow (idea → theme talk → script → record →
  storyboard approval → agents → render → phone copy → post only with OK → stats)
- `user-content-creator.md`, `creator-voice.md`: who they are, how scripts should sound
- `explainer-style.md`, `theme-catalog.md`, `layout-catalog.md`, `design-inspiration.md`: visual style; themes A–H in
  `Brand Kit/themes/`, layouts L1–L10 in `Brand Kit/layouts/`, hooks/keep-watching/endings in `Brand Kit/retention/`
  (`retention-kit.md`). Every video = agents + theme + layout + hook/stay/ending.
- `reel-audio-music-rules.md`, `reach-playbook.md`: audio rules, reach notes + per-video stats
- `video-editor-project.md`: folders, toolchain, the `engines/bin/vedit` CLI, agents and skills

Folders: `Scripts/` (scripts), `Raw Footage/` (never write here), `Storyboards/<project>/`, `Exports/<project>/`,
`Brand Kit/` (music, fonts, sfx, themes), `Inspiration/` (reference recordings), `pipeline/` (vedit code),
`engines/` (toolchain: `source engines/env.sh`).

Hard rules: never post or schedule on Buffer without an explicit OK; no copyrighted songs in the file; never render
without storyboard approval; ask before downloading assets; commit to git only when asked.

Two chats work in this folder (`chat-roles.md`): an **editing chat** (editing skills, edit, render, upload, stats) and
a **script chat** (research, fact check, `Scripts/<project>.md` from `Scripts/_TEMPLATE.md`, then hand off). If you
are the script chat, don't render or post; stop after the script and its recording checklist.
