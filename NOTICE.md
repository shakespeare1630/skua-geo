# Third-party notices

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

The parts of bujhmml/forge3d-r14a-1 (https://github.com/bujhmml/forge3d-r14a-1, commit e347cc28) named above were
published there as an open-source submission of round 14 without a licence line of its own for these parts; the MIT
License below doesn't cover them. Its notice on the weights: they were trained from DINOv2
(https://github.com/facebookresearch/dinov2), Copyright (c) Meta Platforms, Inc. and affiliates, licensed under the
Apache License, Version 2.0, and changed by that training; a copy of the license is in `miner404/weights/LICENSE`. In
a part of the training they learned to predict the outputs of the vision part of GLM-4.6V-Flash
(https://huggingface.co/zai-org/GLM-4.6V-Flash, MIT License); no weights or code of that model are included. We use
the weights unchanged.

`miner404/patch.py` and the SEARCH/REPLACE edit request text in `miner404/prompts.py` come from a
project released under the MIT License below.

MIT License

Copyright (c) 2026 The authors

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
