# brick-icons

Renders LDraw parts as line-drawing icons. Three engines behind `--engine`:
`naive` (z-buffer, the reference), `occt` (OpenCASCADE hidden-line removal),
and `cadquery` (cadquery's stock SVG exporter, for comparison only).

## LDraw parts are defective, and the engine must not care

Library geometry is cracked, unwelded and inconsistently wound as a matter of
course — that is what `repair.py` exists for. **A rule that assumes a sound
shape is wrong by construction**, and will pass on the parts you tested and
fail on the next defect you have not met. Tried and failed: G1 continuity
tagging (needs two faces per edge), treating a curved free boundary as a rim
(reads a crack as a feature), "both adjacent faces are curved" (assumes a wall
is one surface).

What works asks only whether something was **declared** — type-2 lines, `edge`
primitives, type-5 conditional lines, junctions between exact surfaces. A crack
declares nothing, so it contributes nothing. Hence: don't invest in closing
cracks, invest in rules that survive them. Parts render correctly today with
more than half their edges unpaired.

Never infer geometry from a dihedral angle across *tessellation* — that draws
every facet boundary, the failure the OCCT engine exists to avoid. Between two
exact analytic surfaces it is measurable and safe; measure first
(`scripts/measure-crease-angles.py`).

## Part numbering, and what it does and does not tell you

Counts are from the vendored library, 24,591 part files.

| form | count | meaning |
|---|---|---|
| `3001` | 7541 | base part |
| `3068b` | 3268 | mould variant — **or** a sticker-sheet item (2379 of these) |
| `3068bp00`, `14769p0a` | 8639 | printed (8176 described `Pattern`) |
| `3069bpr0001` | 20 | printed, newer convention |
| `...c01` | 2033 | composite/assembly |
| `...d01` | 899 | sticker (863 of them) |
| `u…` (878 of them `u9`) | 1164 | LDraw-assigned id, for a part with no known LEGO design number |

A `u` id does not mean unofficial: every file in the vendored tree is
`!LDRAW_ORG Part` or `Shortcut`. They are mostly Fabuland (296), electric and
Power Functions (284), 12V train and track (67), sails and sheets (64) and
Modulex (39) — families LEGO never published design numbers for.

**Identify printed parts by the description line** (`Pattern`/`Sticker` in line
1 of the `.dat`), not the id: `^\d{3,}p\d+$` catches 3254 of 13081, a plain
letter suffix is ambiguous, and 132 bare-numeric ids are patterned. The id is
fine as a fast path, never as the authority.

**Strip a printed part's decoration and you should be left with its base part** —
`4740p03` → `4740`, and the base exists for 8615 of 8639. That is a free oracle
for the decal-stripping stage over thousands of parts with nothing to label.

## Printed parts and stickers are in scope

Both were excluded once and are not any more — the decal work landed, and
`scripts/census-scope.py` takes every non-obsolete part. occt errors on 397 of
12,429 printed parts and 6 of 2,701 stickers; naive still errors on 117
stickers. **So a decorated part that fails under naive is the known fault**;
reproduce it under occt before treating it as a finding.

`db.OUT_OF_SCOPE_CATEGORIES` is down to `|`, LDraw's mark for a part nobody at
LEGO made — third-party electronics and wheels that fit LEGO.

## Look at renders; never describe them from memory

- **A small pixel diff is not agreement.** Antialias fringe scatters into
  hundreds of tiny components; a real defect is a handful of chunky ones.
  Component-count the diff instead of eyeballing a thumbnail.
- **A silent `[]` is not "unrepresentable".** `occt_faces` returns `[]` both for
  "no exact surface exists" and "my tolerance was too tight", and two tolerance
  constants once deleted whole walls with no error anywhere. Remove the
  `except` and look before believing it.
- **A defect is not resolved until a labeled before/after is on the wall.** The
  render is the evidence, and a fix reported only as prose asks the reader to
  take the claim on trust -- so post the pair in the same turn that closes the
  entry, not when asked. Both panels come from the SAME tree: render `after` at
  HEAD and `before` by disarming the new code in-process, never by stashing or
  checking out (this checkout is shared). **Every before/after carries a third
  panel showing the diff** -- the changed pixels painted over a faded `after`,
  with the component count -- because two panels that look alike hide a
  one-stroke change and two that differ leave the reader hunting for where.
  `scripts/_sheet.py` draws it.
- **An image on the wall labels what VARIES between its panels.** Several
  sessions post to one zone, so a sheet arrives with no conversation around it
  and has to answer "what am I looking at" by itself. Give it a title line, and
  label each panel with the thing that changed -- `before` / `after`, `step 15`
  / `step 25`, `naive` / `occt`. Repeating the part id and config under both
  halves of a pair, which is what `fixB-inkab` did, names everything except the
  one difference the pair exists to show: the reader is left guessing which
  side is the new one, and a guess about panel order turns a regression report
  into a maybe.

## A fix reaches main through three gates

The defect's own part first (stop if nothing moves), then 5–10 parts likely to
share it (stop if any gets worse), then the goldens (anything that moved and
was not predicted goes to a person). Fixes may be batched until one fails. The
`vet-fix` skill is the procedure.

## Special handling for one part is a CLI flag, never engine code

A part that needs treating differently gets it through arguments on its
render command -- a stroke weight, a pose, a switch -- and the engine stays
free of part ids. A rule the engine applies has to be one it can state about
geometry it was given, not about which file it came from; a part's exception
belongs where the next person can see and change it without reading engine
code. `brick_icons/` holds no part ids today, so the first case to need one is
the case for a new flag.

## The lab must not fork the CLI

`brick_icons/lab/` derives its config schema from `cli.build_parser()` and runs
renders through `_config_from_args` + `process_one`. Never add a lab-side
parameter table, and never re-implement a render path there: a parameter the
lab knows and the CLI does not is a bug by construction, and
`tests/test_lab_schema.py` fails on it.

## Long jobs go through `onto`, and they go to another machine

Anything running longer than a few minutes is launched with `onto run`, never as
a backgrounded shell command. **Send it to a remote node.** This Mac runs the
editor, the browsers, the lab servers and several Claude sessions at once, and
it is the only machine whose slowness anyone feels; the fleet exists so it does
not also grind through renders. `onto status` names a node with free cores, or
`--any` picks one. A render slot's round is `scripts/refill-slot.sh <slot> any
<task>`, which readies every node but this one and lets onto spread the list.

    onto run --detach --timeout 4h --task thumb-bake --kind render \
      --icon photo.on.rectangle.angled \
      --in brick-icons --env PATH=/opt/homebrew/bin:/usr/bin:/bin \
      --out out/thumbs --to out/thumbs \
      msb-uai -- .venv/bin/python scripts/bake-thumbs.py

This machine is an onto node too (`onto id` names it), so `--dir "$PWD"` can
run a job in place with no sync and no fetch. **That is the exception and it needs a reason** —
the job needs this checkout's uncommitted state, or it is minutes rather than
tens of them. "Shipping the inputs would take a while" is not one: the sync is
paid once and the node keeps what it got, while every local run is paid again
out of the machine you are working on. Ship it first and let it copy in the
background — deciding is what costs the hour, not the transfer.

`--task` is the identity and it is the point. Several Claude sessions share this
working directory and cannot see each other's background processes; two once ran
`bake-thumbs.py` at the same time, writing the same thumbnails and racing on the
same `sheet-*.png`. Relaunching under a task name continues that task instead of
forking a rival, and `onto jobs` answers "is this already running?" for everyone.

**Every launch names a `--kind`** (render, score, ingest, bake) and an `--icon`
(an SF Symbols name): they are what onto's listings and app show beside it, and
a job without them is a bare command line in a list of twenty. Use the same
icon for every job of one kind:

| kind | icon |
|---|---|
| `render` | `photo.on.rectangle.angled` (`scripts/run-slot.sh` fills it in for a slot) |
| `score` | `chart.line.text.clipboard` |

**Run every `onto` command with the Bash sandbox disabled.** Sandboxed, its
connections to the other nodes fail and it reports every one of them `offline`
with `no route to host` — while `ping`, `nc -z <host> 7423` and `curl` all
succeed from the same shell, because they are not what is being blocked. So the
fleet reads as down and each thing you reach for to check that says the network
is fine. Run `onto status` once outside the sandbox before believing any of it.

**The APPS column lists what is installed, not what is running.** Photoshop and
Blender appear against a node that has never launched them. It says nothing
about load; `ssh <node> uptime` does.

**A census holds the node's `brick-icons` tree**, and `onto test` answers `409 working
tree is busy`. `-in <other>` gets a fresh tree with no `vendor/ldraw`, and its sync reset
deletes one placed there beforehand: every part-loading test then fails `FileNotFoundError`.
Link `vendor/ldraw` to the node's main copy *after* setup, run pytest there, delete the tree.

Two more traps. The agent's PATH is not your shell's, so pass `--env PATH=...`
covering everything the job shells out to — a missing `resvg` fails every part
in about a second, silently. And check the deadline `onto run` prints: the agent
clamps to 30 minutes unless it was installed with `-max-job-time`, and a
reinstall reverts that.

## A slot round ends with `scripts/prune-superseded.py --apply`

A re-render repoints `corpus.db` at the new file and leaves the old one in `out/`; nothing
else deletes it, and by 2026-11-20 that was 11 GB of dead drawings on a full disk.

## A redraw that displaced a render is judged on `/review`, not by hand

`record_render` logs every displacement to `store-queue/review.jsonl` and keeps
the displaced file under `store-queue/before/` -- except in a reference slot
(`db.is_reference_slot`), which is replaced in place unreviewed; the lab's Review page shows
before, after and the diff and takes fixed / better / neutral / regression,
stamping the linked defect's `checked` and closing it on fixed. Editing
`checked` in `defects.toml` by hand does the same job without the record.
Spec: `docs/superpowers/specs/2026-09-17-review-queue-design.md`.
