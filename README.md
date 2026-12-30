# Three.js from prompt photos

The first draft and every edit of the rounds are written by gpt-6.3-astra and checked by gpt-6.2-sol, through the competition witness; photos taken at a slant
get extra guidance on pose, renders are compared with the photo each round, and the result follows the photo's camera height.
The first draft is written at high effort (`DRAFT_EFFORT` in `miner404/versions.py`).
No round rewrites the whole module: from round 1 on, short edits fix the most visible differences for as long as the credits allow
(`fit_late` in `miner404/pipeline.py`). These edits name the lines they change by number and a short check code instead of
quoting them; the finished blocks of a reply that stops at its output limit are used (`miner404/lineedit.py`).
When the first draft gives no usable module, gpt-6.2-sol writes the draft and rounds 1-5, and the edits start at round 6.
Then come the last steps of bujhmml/forge3d-r14a-1 (round 14), each with a switch in `miner404/versions.py`:
- On a photo of 1328 x 1328 pixels one call reads the height of the camera off the photo before the second edit, for a tall object
  two more compare the photo with renders of the module from around and from above; the module gets the lean that goes with it, and the
  following edits see it leaned (`miner404/camera.py`, `Pipeline.as_shipped`). The networks of `miner404/picker.py` also judge the second
  and the third edit there. On other photos the last edit also sees the photo in four enlarged quarters.
- On other photos, and where that gives no answer, one call picks the lean from renders at a few angles (`miner404/lean.py`); for a tall
  object a sum of plain measures picks among 0, 4, 8 and 12 degrees (`miner404/likeness.py`).
- gpt-6-luna makes up to eight short passes over the finished module, gpt-6.1-terra up to six or eight more that also see the photo in four
  enlarged quarters. Their edits are placed leniently (`miner404/lenient.py`). Three networks (`miner404/weights`, NumPy only) compare the
  photo with every version; the best one is taken when it is clearly ahead, and then 4, 8 or 12 degrees more lean when that is clearly
  nearer (`miner404/chooser.py`). How many are looked at is counted in work, never by the clock.

Last, the finished object may be turned by 6 or 12 degrees about its own upright axis, inside its lean, when the same networks put that
clearly nearer to the photo (`chooser.turned`, our own step; the switch is `TURN` in `miner404/versions.py`). Where 12 degrees were taken,
18 and 24 are looked at as well (`FURTHER`). The networks' lean steps also reach modules that set their lean while they run (`REACH`), and
beside more lean they are offered 4, 8 or 12 degrees less (`LESS`); both are our own additions to `miner404/chooser.py`.

Entry point: `main.py` -> `async generate(image, seed, witness) -> str | None`. The plan is in `miner404/versions.py`.

## Live run

```sh
uv venv --python 3.13 .venv-live
uv pip install --python .venv-live/bin/python -r requirements.txt
git clone --branch miner-runtime-v0.1.5 --depth 1 https://github.com/404-Repo/404-gen-subnet.git ../404-sdk
```

Create `witness.json` next to `main.py`, with `witness_url` set to `https://witness.subnet404.xyz` and
`proof_parameters` set to the absolute path of `404-sdk/witness-server/verifier/params`. Then:

```sh
.venv-live/bin/python main.py --prompts prompts.txt --seed PUBLISHED_SEED --wallet-name NAME --wallet-hotkey HOTKEY
```

## Credits

This miner builds on Olauge-Secret/gadwall-tarn-wick @ 88d49dd (round 12). Changes from it: gpt-6.3 short edits from
round 1 on that name the lines they change by number, planned round by round from the credits left; planner costs
measured from recorded rounds on large photos; slow renders that succeed no longer count as failures. The late edit
phase and its edits by line number follow ideas published in Olauge-Secret/knot-gill-scar (round 13). The code is our
own; parts of the request text for edits by line number are adapted from there. The settings of the late edits (one
request for all of them, the room a high edit needs, no closing edit) follow bottleneck-earbud/sanderling-tarn-wick
(round 13). The request text of the late edits is adapted from Olauge-Secret/knot-gill-scar (round 13); the code of
these settings is our own. Everything after the edits is taken from bujhmml/forge3d-r14a-1 @ e347cc28 (round 14), in
its code and with its numbers: the camera questions and the lean that follows from them, the short passes over the
finished module by gpt-6-luna and gpt-6.1-terra, the lenient placing of their edits, the networks that pick among
them, and the last lean the networks choose. So is the rule by which the networks judge the second and the third edit
on photos of 1328 x 1328 pixels, and the lean before these edits. `miner404/lenient.py`, `chooser.py`, `camera.py`,
`likeness.py`, `lean.py`, `compare.py`, `tiltpick.py`, `viewlock.py`, `picker.py` and `miner404/weights` are its
files; the functions of the last steps in `miner404/pipeline.py`, `object_quarters` in `miner404/images.py` and the
request form and texts of the short passes in `miner404/prompts.py` and `miner404/versions.py` are its text. Our own
are the first draft by the model of the edits, with edits from round 1 on, and the places where the two are joined.
So is one condition added to the short passes: an edit that writes a scale with different values along the axes isn't kept.
So are three things at the very end: the networks' lean steps for a module that sets its lean while it runs, less lean among these steps,
and the last step, which may turn the finished object by 6, 12, 18 or 24 degrees about its own upright axis when the networks put that
clearly nearer to the photo.
Its `lean.py` says it comes from taohunter251/nightingale-ness-scar @ acc53e6 (round 12).

## Third-party code

`miner404/patch.py` and the SEARCH/REPLACE edit format are MIT-licensed third-party code; the parts of bujhmml/forge3d-r14a-1 named above are not
our own work (see `NOTICE.md`).
