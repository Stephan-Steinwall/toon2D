# Toon Logic: production pipeline

A Facebook page (plus YouTube Shorts, TikTok and Instagram) posting one 60–80 s vertical cartoon a day for US, UK and
Canadian viewers. Videos are made with the toon2d engine in this repo. Voices come from ElevenLabs.

## The brand
* **Name:** Toon Logic. **Intro (bio):** "Weird true stories and twisted fables, told as 60-second cartoons. New video every day! 🎬"
* **Logo:** the two O's of "TOON" drawn as cartoon eyes with one raised eyebrow, on a golden yellow circle.
  **Cover:** one street morphing through our worlds (prehistoric, castle, town, Paris, supermarket) with the cast walking along it.
* **Voice:** always "Mike - 2D & 3D POV/Storytime" (ElevenLabs `zfc8CJQpe8Kqyl0vvCzo`, model `eleven_v4`, one take).

## Weekly content mix
| Day | Type | Example |
|---|---|---|
| Mon | True story | The Man Who Sold the Eiffel Tower |
| Tue | Loophole | The Pudding Guy |
| Wed | Alien Shop (series) | The Free Moon |
| Thu | Why does this exist? | Why Brits and Americans drive on different sides |
| Fri | True story | The Great Emu War |
| Sat | Fable remix | The Emperor's New Clothes, Remixed |
| Sun | Original fable + "what next?" question | The First Excuse |

## The pipeline, step by step
1. **Pick 7 stories** for the week (research trends and odd true stories; mix the types above).
2. **Write the scripts** (190–230 words, about 65–75 s with Mike). Every script has the same shape:
   hook (a strange claim stated as fact, first 2 s) → escalation in short beats ("But", "So", "Then") →
   "You see," explanation, ideally an everyday analogy → a short twist last line that pays off the hook.
3. **Fact-check the true stories** against several sources. Leave out disputed details, say "the story goes" for
   folklore, and mark invented dialogue as "dramatised".
4. **Write the posting copy** in `projects/weekNN/POSTING.md`: title (under 60 characters), description (hook line,
   context line, follow call, 3–5 hashtags), tags.
5. **Owner approves** the scripts and copy.
6. **Voice:** one ElevenLabs take per script (about 1,100–1,300 credits, about $0.40–0.46 each). Download and
   convert to `voice.wav` (48 kHz).
7. **Word timings:** `python t2d.py words PROJECT` (Whisper small.en; `HF_HUB_DISABLE_XET=1` in the cloud container).
8. **New art, if a story needs it:** build sets, characters, creatures or props in `toon2d/`, render preview sheets
   with `python tools/preview_sheets.py OUT --cast --sets name:mood,...` and get them approved first.
9. **Storyboard** (`storyboard.json`): scenes change only when the set or the light changes. Light follows the acts:
   day/interior setup → night tension → golden explanation → sunset/dawn ending (dream for flashbacks).
   One framing per sentence, characters placed where they start (no off-screen entrances the camera aims at).
10. **Plan and review stills:** `python t2d.py plan PROJECT` and `python t2d.py stills PROJECT`. Look at every still
    and fix before rendering:
    * broken or flat backgrounds, set edges, foreground planes covering faces
    * empty frames, floating characters (no "sit" without a seat), characters hidden behind props
    * mirrored or covered text, unreadable signs (use `bigsign:` for payoff signs)
    * faces cut by the frame edge (run the face check on the plan; in crowds use group framings)
    * rails, roads or props that make no sense for the story (e.g. a 1700s wagon on train tracks: use
      `desert_rails` with `{"rails": false}`), and text that runs off a sign or newspaper
11. **Render, join, check:** `render PROJECT --workers 4` until DONE, then `join` and `check` (must say CHECK PASSED;
    the only accepted warning is a length over 70 s). Pull frames from `final.mp4` for a last look.
12. **Save:** commit the project (script, storyboard, voice, timings, copy) and any engine changes, then push to
    GitHub. Rendered videos, caches and models are git-ignored and can be rebuilt.
13. **Publish:** schedule in Meta Business Suite at **11:30 PM Sri Lanka time** (1 PM US East / 6 PM UK) until mid-March;
    **10:30 PM** after the clocks change. Optional second test slot: 6:30 AM (5:30 AM in summer). Upload the same
    file natively to YouTube Shorts, TikTok and Instagram (never with another app's watermark).
14. **Learn:** reply to comments in the first hour. After 2–3 weeks, use Insights (when followers are online, which
    countries, which types get watched to the end) to adjust posting time and the content mix.

## Where things live
| Path | What |
|---|---|
| `t2d.py`, `toon2d/` | the engine (`creatures.py` animals and vehicles, `newsets.py` Paris, supermarket and flood) |
| `docs/STYLE.md`, `docs/LIBRARY.md` | style rules and every set, character, creature, prop and option |
| `docs/library_*.jpg` | preview sheets |
| `tools/preview_sheets.py` | renders preview sheets without captions |
| `projects/weekNN/` | one folder per video plus `README.md` (scripts) and `POSTING.md` (titles, descriptions, tags) |
| `projects/99-cent-planet`, `projects/moon-coins` | the first two test Shorts |

## Costs and time per video
* ElevenLabs: about $0.40–0.46 (about $3 a week).
* Rendering: about 1–2 minutes on 4 CPU cores after the set bake. The full loop with review is mostly storyboard
  and still checking.
* Facebook pays little per Reel view (roughly $0.02–0.20 per 1,000 views, more for US-heavy audiences), and its
  monetization programme is invite-only. Growth comes first.

## Cloud session setup (for a fresh session)
* Python venv, then `pip install -r requirements.txt`. On Linux, skia needs `apt-get install -y libegl1 libgl1 libfontconfig1`.
* Allowed network hosts on the Default environment: `elevenlabsusercontent.com` (voice downloads),
  `huggingface.co` and `us.aws.cdn.hf.co` (Whisper model).

## Status (Nov 30, 2026)
* Posting started Sat Nov 28 (Emperor's New Clothes) and Sun Nov 29 (The First Excuse). The calendar runs daily from
  Nov 28 to Jan 5; Christmas and New Year episodes keep their dates.
* Rendered and checked: Eiffel Tower (Nov 30), Pudding Guy (Dec 1), 99-Cent Planet (Dec 2), Driving Sides (Dec 3),
  Emu War (Dec 4). Scripted: The Free Moon (Dec 9).
* Next: scripts for Dec 5 onward (nine new episodes were added for Dec 5–16 when the calendar moved), logo and cover.
