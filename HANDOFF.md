## 2026-12-23: LDraw parts as CAD solids; the verdict is ldraw2solid

Branch `worktree-buildable-parts`, in `.claude/worktrees/buildable-parts`; not merged or pushed.
The brief is finished. Results, reasons, and caveats are in `docs/cad-solids/README.md`, and the
code is in `scripts/cad/`. Nothing in `brick_icons/` or the goldens changed.

The request, 2026-12-24T00:13:23.159Z:

> here's an updated brief from the agent i've been planning with
>
>
> Goal: find out whether brick-icons turns LDraw parts into better CAD solids
> than the existing tool, ldraw2solid (github.com/Qbort/ldraw2solid). The end
> use is designing custom parts that mate with real LEGO parts.
>
> Work in a new worktree. Don't change engine behavior or goldens. Clone
> ldraw2solid outside this repo, and read its README and code before running it.
>
> 1. Parts. Pick about 12, in two groups, and confirm each id's description
>    in its .dat file:
>    - Mating: Technic beams, a friction pin, an axle, a bush, a gear, and a
>      2x4 brick and plate.
>    - Curved: parts with cones, spheres, tori or bent tubes. Choose them with
>      part_features in corpus.db (open it read-only) and sweep.py.
>
> 2. Solids. Convert each part both ways: ldraw2solid as shipped, and
>    occt.build_shape plus whatever closing step it needs. Export STEP in mm
>    (1 LDU = 0.4 mm). Re-import every file and report, per part and tool:
>    - closed solid or not, BRepCheck validity, free edge count
>    - volume and bounding box, with any disagreement between the tools
>    - faces by surface type (plane, cylinder, cone, sphere, torus, other)
>    - run time, and the reason for any failure
>    Don't loosen tolerances to get a pass. Render the disagreements and look
>    at them before explaining them.
>
> 3. Connectors. For the mating parts only, write connectors.json: kind,
>    position and outward axis in mm, in the same frame as the STEP file. Use
>    the LDCad shadow library if you can get it. Otherwise use the positions
>    facts.py computes before it reduces them to counts. Check each pin and
>    axle hole against the cylinder or cross-shaped faces in the solid.
>
> Stop there. Don't design the bracket or scale up to the whole library.
>
> Finish with the results table and one verdict: use ldraw2solid, use ours, or
> contribute our curved-surface handling to it. "ldraw2solid is good enough"
> is a perfectly good result.
>
> Deliver: the STEP files, connectors.json and the table, in one folder.

Decided along the way, and not in the code:

- An earlier brief also asked for an LDraw model checker (floating and colliding bricks). The one
  above replaced it, so that was dropped.
- `hlr.default_roots` finds `p/48` primitives before `p`, which swaps 16-sided walls for 48-sided
  ones. Drawings are fine with it, but it opens solids. `ours.py` works around it for its own process,
  and the engine was left alone as asked.
- Nothing was sent to ldraw2solid. The `IndexError` in `_cancel_self_contact` and the manifold3d 4
  break are both worth reporting, if Mike wants that.

Next, only if Mike asks: the bracket. Its hole and axle sizes can come from `connectors.json`,
which covers the pin, bush, and gear even though neither tool makes a solid of them.

## 2026-11-22: the lab is on weasel 2.0.0; `onto test` needs `--in brick-icons`

The lab runs on @weasel-js 2.0.0 (`30dace8`, `e9b3102`), with vite 8 and vitest 4, and on
pezlie 0.5.0, the first pezlie built on weasel 2.0.

A plain `onto test` picks a pooled `brick-icons-wt*` tree, and none of those hold
`vendor/ldraw`. `scripts/provision-node.sh` fills only the `brick-icons` tree, so the setup
job fails on every node. `onto test --node studio --in brick-icons` works (msb-uai and keiei
hold that tree too). The fix is for provisioning to fill the pooled trees, or for `.onto/tests`
to pin the tree.

The 2026-10-12 uncommitted defects-panel edits are on `wip/defects-2026-10-12` (`ea1526e`).
They touch `projection.ts`, which the port changed, so applying them will conflict.

## 2026-10-07: a part's cap no longer counts time onto had it stopped

`batch.Runner` reads `$ONTO_PAUSED` (`brick_icons/pause.py`): the in-process
alarm, the parent's kill deadline, and a row's `secs` all leave out stopped
time, so census and store pools can be launched `onto run --pausable`.
An isolated render runs in a process group of its own, so the pause reaches
it only on an onto build from 2026-10-07 or later, which stops a job's whole
process tree (`onto push` puts it on the fleet). An older agent stops the
batch and leaves the render running.

## 2026-10-07: overnight defect round; four fixes wait on a verdict

Merged to main: the 32062 quad-diagonal shading fix (f46d721, all three gates
passed, fleet suite green), plus notes for 19121 (draws right at HEAD since
d211c4d) and 3024. Every sheet named below is on the wall, zone brick-icons.
Each waiting branch is a worktree under `.claude/worktrees/agent-*`:

- `worktree-agent-a43f4a832169a9913`: the 4589 residue-trim fix (xfail removed).
  It moved two goldens nobody predicted, 4019 and 4740p03, by a few pixels each
  (zoomed sheet "4589 fix: ... movers"); they need Mike's verdict. 51542,
  3404ec01 and 52639 draw right at HEAD; close them on /review.
- `worktree-agent-a90b89e76e36eb397`: the bore-seam fix for 3649 and 4070
  (`shade._axis_binned_stops`). It moved one golden nobody predicted, a
  25 px change on 32062 (crop on the wall), which needs Mike's verdict. If
  merged: re-vet it on top of f46d721, then re-freeze the naive `hashes.txt`
  on ONE node. Hashes differ between nodes (3942c measured on teitou vs
  msb-uai).
- `worktree-agent-a4068207890902e88`: 3811, `occt.TANGENT_PLANE_TONE`, off.
  Decision: shade flat walls from the curve ramp everywhere, or 5849 and 6091
  get their dark strip back.
- `worktree-agent-acdf0e7ce4124624b`: the naive 4524 ring fix fails gate 2
  (44137 loses window lines to the stray-stub cull). Do not merge. 27448 is
  correct at HEAD; 30152a is a different defect (lens arc broken by dome tris).
- 3024: Mike rejected both end caps. Open: make the stud hide mask accurate
  (moves every stud junction), or close the defect.
- `worktree-agent-aff7f75ff0805990d`: occt 24434 slot-edge fix (the orphan
  cull keeps a declared partial arc's end). Unpredicted goldens: 3673 (slot
  lines run full length, all slots) and 4019 (arc stubs return in the hub,
  naive). Needs Mike's verdict. The naive 24434 row is gone at HEAD.

Second round, also merged: 20401's limb barbs (fitted limb tested without its
own facets; gates passed, 0 goldens moved) and 4079's chair-back triangle
(`occt.TANGENT_PLANE_GROUPS`; gates passed, 3941/3649 moved as predicted;
32828's hard tone step moves to the other half of its face, noted on the row).
6107, 3941, 19121, 51542, 3404ec01 and 52639 draw right at HEAD: close them on
/review. New row: 1974-naive-swept-cone-occludes-uncut.

`tests/test_pause.py::test_an_onto_pause_spends_none_of_an_isolated_parts_cap`
failed twice on teitou after ef10537 (`TimeoutError`, not `ok`), and passed at
e498e15. It renders nothing, only times a 2 s sleep against a 3.5 s cap across a
2.5 s SIGSTOP, so the occt merge between them cannot reach it: the timing
margin is thin under fleet load. It came in with f9c3a04 (stopped time handed
to onto). Not touched here.

vet-goldens' default `--base origin/main` is many commits behind the unpushed
main, so gate 3 has had to be run with a hand-built `before`.

## 2026-10-03: r1729 ingested; the nodes hold no render trees

Both r1729 trees are indexed and baked. Regressions (a part that drew before
and fails now; it keeps its older drawing) are listed in
`out/regressions-slot-{silhouette,white}-occt-r1729.tsv`: 225 and 171, nearly
all `TimeoutError` at the 150s cap. The white watcher's misfile was a tree
with no `SOURCE` yet; the watcher now skips such a tree (1cdc926).

Every `slot-*`, `census*`, `store*`, `untried*` tree was deleted from studio,
msb-uai and keiei. Their drawings were all older than what each slot holds,
except 175 that filled empty cells (172 silhouette-naive, 3 silhouette-occt)
and are now indexed from `out/census/renders/`. Logs that never came home
(old census measurements, store attempts) are in
`out/node-leftovers/*-logs-2026-10-02.tgz`, deliberately not imported: an old
run imported now could outrank a newer one. **silhouette-occt 105162 has no
drawing**: its only copy was node-side and is gone; it times out at 150s.

## 2026-09-29: the nine waiting branches merged to main (f24c1fe)

readme-cli, part-years, render-caption, review-orphans, line-weight-1.2,
edge-stud-band, thin-wall-shade, deco-shading and sphere-shading, merged in
that order via branch `merge-0929` (deleted, as are the nine branches and
their worktrees). Post-merge fleet suite: 1831 passed, 2 failed (4070 and the
known sticker-on-slope test, both below).

Conflicts, resolved: HANDOFF and defects.toml kept both sides. db.record_render
keeps review-orphans' same-file early return, and its test no longer checks a
render request (spot rendering removed `pending`). shade.fill_ops takes both
`sil_walls` and `deco_shade`; a thin wall is painted before the decoration
branch, and the sphere flag moved into `_gradient`. `Flat3Style.top` is kept
beside the tone factors, since the thin-wall rule reads it. `_sheet.sheet`
takes caption Shots and the extra reference panel.

Golden gate for the shade group, against the line-weight merge 9775e67
(predicted 3649, 6589, 3941p01, 3942bp01, 3673, 3040bp08, 4740p03, 3960):
naive passes, all 7 movers predicted. occt verdict `review`: 7 predicted
movers plus **32062, unpredicted** (1 region, 17 px), sheet on the wall. The
goldens are NOT re-frozen yet; that waits on a verdict for 32062 and on the
edge-stud-band verdicts below.

Still open:
- `test_a_fill_boundary_carries_no_sampled_boundary[4070]` fails at 1.4 px.
  `scripts/probe-sampled-runs.py` measured it on studio: widths 2.0 and 1.0 are clean, 1.4 has four runs of
  22 segments of 0.03-0.04 px, 0.78 px long in all -- about 64 deg of a circle
  of radius 0.7 px, half the stroke, so a buffered round join reaching the
  fill. Raising the threshold would pass exactly what the test is for; the
  call is Mike's.
- edge-stud-band's unpredicted goldens still want a verdict (3649 better,
  3941p01 slightly worse, 6589 unclear, 3942bp01 neutral; naive 3942bp01,
  3941p01, 3673).
- part-years: whether `BORROWED_YEAR_ROUTES` should hide design-route years
  only for printed parts (137 of 728 design matches are printed). After the
  merge, `.venv/bin/python scripts/fetch-part-years.py`.
- render-caption: about 14 one-off A/B scripts still post bare panels.
- Known failure: `test_a_sticker_is_not_clipped_by_the_slope_it_is_stuck_to`.
- Once the verdicts are in: re-freeze the goldens, then ONE combined redraw
  of the occt slots, re-priced from post-merge timings.

**Parked: freeform tone bands** (branch `sphere-tone-bands`, 7f73eae, off by
default via `shade.FREEFORM_BANDS`). Smooth-region facets that no quadric
fits are shaded from averaged vertex normals cut into 8 bands. Mike judged the
trial sheet an improvement but too hacky to merge; do not merge it as is.

Decisions made in conversation, not recorded in code:
- The per-part render cap is 150s. Printed or large baseplates time out at it
  in every occt slot (2359p03, 2552p01–p06, 309p02, 3811p02, 3811p05,
  4186p01, 51542dq0, 6024p02, 6136p01); four of them drew under the old 300s
  in 121–231s. Undecided: raise the cap for these slots, or profile why
  instancing doesn't speed printed baseplates.
- /corpus is retired; /wall is the wall.
- The reference slots are orthographic (-FOV=0.1) and stay out of the review
  queue.
- Pezlie is taken from npm (^0.4.1); weasel is pinned exactly at 1.7.0.
- Any repeated, loaded or long run goes to the fleet, never this Mac: that
  includes subagents' verification (briefs must name the node).

Also open: `3811p04-print-boundary-off-by-seam`,
`3811-front-wall-takes-corner-gradient`,
`20401-limb-barbs-at-region-join`, `10p01-dot-stud-black-ring-instancing-off`.

## 2026-09-29: spot rendering done end to end

The lab's **Redraw** draws on a warm worker on the fleet
(`brick_icons.spot_worker`, onto service `brick-spot-render`, on studio).
Design: `docs/superpowers/specs/2026-09-29-spot-render-design.md`; launch
recipe: DEVELOPING.md, "Spot rendering". Every slot has its sheet masters.
Checked 2026-09-29 headless on `/wall`: redrawing 3001 occt (drawn 09-26)
swapped the lightbox image 4 s after the click and fetched the new 8 and
32 px tiles, with no reload, and patched `sheet-32` and its master; the
labeled sheet is on the wall. 612p01 came back `unchanged`, already current.

## 2026-09-28: `/corpus` retired; `/wall` is the wall now

`76efbc6` deleted the lab's `/corpus` page (`CorpusWall`) and its
exclusive modules -- `/wall` (pezlie's `WallView`) replaced it, and commit
`897e91b` had already taken `/corpus` off the lab menu. Everything else in
`lab/src/corpus/` (paint, types, criteria, facts, tint, wallHash, draw2d,
the Lightbox, PartCard, FilterBar, and the rest) is shared code `/wall`
still uses and stays. The spot-render plan's Task 23, which would have
made `/corpus` refetch its sheets after a redraw, is dropped for the same
reason.

## 2026-09-28: review renders carry a caption; a dozen one-off scripts do not yet

`brick_icons/caption.py` stamps `part · size · seconds` in a strip below a
review render. `--part-label` (implied by `--review`), `scripts/_sheet.py` and
its callers, `defect-sheet.py`, `render-tree-diff.py` and `compare-engines.py`
use it; production output never does. **Owed:** the one-off A/B and probe
scripts that compose sheets with their own drawing code still post bare
panels -- `engine-overlay`, `overlay-reference`, `dome-projection-options`,
`proof-decals`, `head-ab`, `snap-render-ab`, `refit-ink-ab`,
`thin-contour-pair`, `thin-contour-drift`, `show-decal-shards`,
`demo-sphere-unwrap`, `unwrap-decal-mesh`, `probe-drawn-classes`,
`probe-position-sensitivity`. Each needs its renders timed and its panels
passed through `caption.pad` (or moved onto `_sheet.sheet` with
`caption.Shot`s); none could be run to check the change under the session's
CPU limit.

## 2026-09-28: default stroke 1.4 px, occt-svelte 1.0 px (branch `line-weight-1.2`)

Decided 2026-09-28: `--line-width` and `--silhouette-width` default to 1.4
(was 2), and `occt-svelte` draws at 1.0 (was 1.5). Every drawing slot now
states its widths in `db._CANONICAL`, because the config key and the lab
cache key are the argv: `occt`, `translucent-occt` and `white-occt` at 1.4;
the retired `naive`, `translucent-naive` and `white-naive` pinned at 2;
silhouette slots stay at 0. `record_render` now replaces a part's row in a
slot whatever key it was filed under, so a redraw after a key change
displaces the old row and lands on `/review` instead of sitting beside it.

Goldens re-frozen: all 52 moved under both naive and occt, as predicted
(every golden part draws above 1.4 px per LDU, so none sat on the 0.75 floor).

**Owed, not launched:** redraws of `occt` and `white-occt`.
`slot-coverage.py` lists only a slot's gap, so the list for those two drawn
slots has to come from their drawn parts, launched with `--overwrite`.

**Landed (2026-09-29):** the slot's first fill, tasks
`slot-occt-svelte-{studio,uai,keiei}`: 19,810 of 20,597 parts drawn. The slot
was then renamed **`svelte-occt`**, qualifier first like every other slot:
engine-first, both sides read its engine as `svelte`, so the topbar filed it
under Reference and every engine-keyed lookup missed it. Its trees keep their
`out/slot-occt-svelte-*` directory names; their SOURCE markers say
`svelte-occt`, and a marker naming an unknown slot now raises.

## 2026-09-28: lightbox render stats

`measurements` now carries `bytes`, `objects` and `drawn_at` per drawing,
filled at ingest; the lightbox shows them and charts the shown slot's history.
`scripts/backfill-render-stats.py` has been run against corpus.db: 356,467 of
426,418 clean rows filled. The rest had their drawing redrawn by a later run
into the same tree, and stay null by design.

## 2026-09-28: stud instancing is the default (`--stud-instancing all`)

Decided 2026-09-28: every render places studs unless it passes
`--stud-instancing off`. The default lives only in `config.DEFAULTS`; the CLI,
the lab schema and `compare-silhouette-truth.py` inherit it, and the census
script stamps `stud_instancing` on each row from the resolved value, so a row
with no such field was drawn with it off. `render_tag` now stamps `studs=off`
instead of `studs=all`. `--debug-colors` also colors a placed stud's strokes.
`hlr.visible_segments` keeps its own `stud_instancing="off"`: at that layer
`all` only withholds studs, and nothing draws them without the CLI's
`Instancer`.

**Goldens re-frozen.** Predicted before rendering: every `outline-flat3` and
`outline` case of a part that declares a stud moves, nothing else. Exactly
those 30 of 52 naive hashes moved; the 8 wireframe cases and the 14 studless
cases are byte-identical. `6143`'s flat3 case also changes a band of wall
shading away from its studs (8,841 px, the largest diff); reviewed and
accepted.

**One occt test regressed and is xfail:**
`test_a_fill_boundary_carries_no_sampled_boundary[4589]`, filed as defect
`4589-sampled-fill-boundary-at-placed-stud`. The fill around the placed stud's
base keeps a polyline where it had an arc; nothing visible changes.

**Consequences:** every render slot now predates the default, so each redraw
lands on `/review`. `occt-svelte`'s first fill, held for instancing, is
unblocked.

## 2026-09-27: stud instancing built behind `--stud-instancing`; vetted under occt, on main

**Where:** on `main`, merged from branch `stud-instancing`. Spec:
`docs/superpowers/specs/2026-09-27-stud-instancing-design.md`. The plan it was
built from is deleted; everything in it is in the code or here.

`--stud-instancing all` classifies every declared stud before the engine runs
(clear / cut / hidden / fallback, counted as `studs_*`), keeps each placed stud
as an occluder, draws one definition per (file, basis, color, body, winding)
through the part's own engine and places it: `<use>` in the SVG, translated
strokes in the PNGs. Translucent and wireframe renders are always off. The
part contour is hidden behind placed studs, so a stud on the outline draws its
own outline at the stud weight.

**Vetted under occt on the 197-part batch** (`out/stroke-batch.txt`), `off`
against `all` from one tree, sheets in `out/vet/stud-inst-occt/`:

| | parts |
|---|---:|
| moved | 104 |
| pixel-identical | 92 |
| errored alike on both sides (`30361dps6`, a GEOS TopologyException) | 1 |

Of the batch's 5,757 studs, 5,392 are clear, 208 hidden, 91 cut and 66
(1.1%) fall back. `89519` has 24 of 48 fall back and `47846` 10 of 32.

What moved, from reading every page:

- Studs on the outline draw at the stud weight: the fix for
  `3001-contour-studs-at-line-weight`.
- Three drawings that are wrong on main come out right with `all`, each filed
  open: `51542-wall-edges-dropped-beside-studs`,
  `3404ec01-ring-around-center-stud`, `52639-petal-top-shaded-dark`. The last
  two were checked against the LDView reference.
- One regression, fixed in 08af415: a stud hit only by triangles was cut by
  their outline even when those triangles were the facets of a curved surface
  (3741ac03's pin, standing inside a hollow stud). A triangle with a type-5
  line on an edge now sends the stud back to the engine. Seven batch parts
  change verdict; all seven were redrawn and none got worse.
- Tonal, for Mike to judge: a placed stud's wall gradient differs from the
  in-part one by up to about 20 gray levels on some studs (3001, 819, 3460),
  and 4746's cone highlight moves.

Seconds per part in that run, one draw each way on keiei with 4 workers, so
read the ratios and not the digits:

| part | off (s) | all (s) |
|---|---:|---:|
| 51542 | 208.8 | 8.9 |
| 35011 | 286.0 | 8.8 |
| 3811 | 238.7 | 5.6 |
| 76543b | 111.0 | 180.8 |

The 108 studded parts took 1.21 h off and 0.81 h all; 13 at least halved and
two got slower by more than 10% (76543b, 1749).

**A second draw of `all`, against the census, does not repeat that slowdown.**
24 stud-heavy parts drawn once on keiei with 4 workers at 608df6f, compared
with the `render` phase of each part's newest `occt` row in `corpus.db`
(builds 1494-1520, other nodes). `scripts/census-timing-diff.py <rows dir>`
prints the table. Seconds; `>300` is a part that hit the cap:

| part | | studs | before | after | of which fill |
|---|---|---:|---:|---:|---:|
| 3857 | baseplate 16 x 32 | 512 | 144.3 | 2.5 | 0.2 |
| 3811 | baseplate 32 x 32 | 1024 | >300 | 5.9 | 0.3 |
| 3867 | baseplate 16 x 16 | 256 | 77.1 | 1.6 | 0.1 |
| 4186 | baseplate 48 x 48 | 2304 | >300 | 9.6 | 0.1 |
| 51542 | raised baseplate | 820 | 182.6 | 6.4 | 0.6 |
| 35011 | box lid 44 x 32 | 1408 | 205.2 | 8.0 | 0.2 |
| 3703 | technic brick 1 x 16 | 16 | >300 | 24.5 | 20.3 |
| 30072 | brick 12 x 24 | 288 | 233.7 | 49.1 | 31.2 |
| 91405 | plate 16 x 16, ribbed | 256 | 288.2 | 127.8 | 116.1 |
| 89519 | grille, 24 studs fall back | 48 | 77.0 | 37.0 | 18.6 |
| 76543b | air pump | 8 | 146.1 | 124.0 | 99.4 |
| 1749 | support | 2 | 6.5 | 7.4 | 5.2 |

The other 12 drew 1.8 to 8.4 times faster and none was slower. The two sides
differ in build, node and load as well as in the flag, so a ratio under about
5 is not evidence of instancing; the baseplates and the three capped parts
are. What is left on the slow parts is `shade.fill_ops`, not studs: 91405 has
the same 256 clear studs as 3867 and takes 80 times as long.

**With instancing off the branch still moves 44 of the 52 goldens under occt**
(`out/vet/stud-off-goldens-occt/`): the contour sits 0.07-0.26 px further out,
from aligning it by its inner edge. 4070 and `outline-flat3__3649` also change
a few pixels away from the outline. Mike read both sheets and approved them,
and the goldens are re-frozen at the new contour (all 52 naive hashes).

**Rules Mike set while this ran:**
- Never draw with instancing off to have a baseline. "The baseline is
  infinity." A vet of `all` compares against renders that exist or the LDView
  reference. `scripts/stud-ab-timing.py` was removed for this reason.
- naive is retired: nothing is rendered under it. The naive vet was killed at
  1 of 197 and naive is unvetted with `all`.
- Estimate a render job's cost before scheduling it, and send a part list as
  one item per part, not one call.

**Decided in conversation, not in code:**
- Every stud is placed and clipped; only studs whose occlusion can't be
  decided cleanly fall back to the engine.
- Stroke alignment rule: where strokes of different widths share an edge,
  align them by the side facing the surface they bound; extra width goes
  outward. Today only the contour is affected.
- A stud definition is two `<defs>` groups, fills and strokes, so a stud's
  shading can someday differ without redrawing its lines.
- `occt-svelte` (occt at 1.5 px, registered on main, empty) is filled only
  after instancing lands, with instancing on.
- Not started, each its own design: one engine result per part shared by all
  the occt slots; printed parts reusing their base part's drawing; the lab
  page for composing render commands.

**Traps:**
- `vet-goldens.py --after-args=...` with no `--base` draws both sides from
  this tree, so it runs on the fleet from an unpushed branch. It draws BOTH
  sides: do not use it where one side is the slow path.
- keiei holds a `brick-icons-studs` tree with `.venv` and `vendor/ldraw`;
  `onto do --node keiei --in brick-icons-studs --ref origin/main ...`.
- In a worktree, `python scripts/x.py` imports the MAIN checkout; use
  `.venv/bin/python -m ...` from the worktree root.
- Failing on main already, and the only two failures in the full suite at
  24d95cd (1612 passed):
  `test_occt::test_a_sticker_is_not_clipped_by_the_slope_it_is_stuck_to`
  (5.12% painted over against a 5% limit), and
  `test_lab_review::...redraw_that_changed_nothing`.
- The second is a bug in the review queue, not a stale test. Since 802f54f a
  redraw that changes no pixels is not logged as a displacement, but it still
  moves the slot's sha. The part's unjudged entry then no longer matches the
  slot, so `/api/review` counts it as superseded and drops it from the queue,
  with `superseded_by` naming an entry that does not exist. Re-rendering a
  slot removes its pending reviews. Unfixed.
- The wedge on 3001's back stud with instancing on is real geometry: the
  brick's back corner shows 1.5 px above the stud top.
- PNG outputs keep small cap nubs at stud edges in both modes: PIL cannot
  clip part of a stroke's width. Unfiled.

Explainer page with diagrams: https://claude.ai/artifact/9UU5vt9kg3cigqyJjqqNM1

## 2026-09-27: stroke tiers landed; occt-svelte rendering; command-builder page unbuilt

Strokes now draw at one weight per icon, capped at `--stroke-ldu` (1 LDU of
the part as drawn) and floored at `--stroke-floor` (0.75 px); declared studs
draw at `--stud-stroke` (0.5) of it, floored at `--stud-floor` (0.5 px). The
old half-radius arc cap is gone. Baseplates (51542, 35011, 3811) lost their
heavy frames. Every knob is a CLI flag on purpose: which values are best is
not settled.

The `occt-svelte` slot is `occt` at a 1.5 px line weight. It holds nothing
yet: its first fill was canceled on purpose to wait for stud instancing
(`docs/superpowers/specs/2026-09-27-stud-instancing-design.md`), which changes
how every studded part draws. Fill it after that lands. Every other slot now
predates the stroke change and draws stale.

**Not built: a lab page for designing and running render commands.** Asked
for 2026-09-27, because the flag set has grown past what anyone types from
memory. The lab already derives its schema from `cli.build_parser()`, so the
page composes flags from that schema and launches through the existing
render path -- never a second parameter table.

## 2026-09-26: big parts timed out on quadratic loops, not geometry

Baseplates, big plates and 644 died on the census as timeouts and
`ProcessDied`, never as errors, under both engines. The cause was Python
loops that test every drawn thing against every other: in a baseplate's
profile, 146 of 150 s went to testing each stroke against every stud wall.
OCCT's own HLR takes 0.2 s on these parts; occt's 196 s went to our fill.

Fixed (not yet on the fleet):

| where | was | now |
|---|---|---|
| `primitives.visible_subops`, `shade.cull_occluded_faces` | every occluder per ray | `OccluderIndex`: screen-box prefilter, shared with `TriangleOccluder` via `screen_boxes` |
| `shade.absorb_wall_facets` | every wall per facet group | `wall_box` 3-D prefilter |
| `shade.fill_ops` clip | subtract a growing union of every nearer face | subtract the nearer faces the STRtree says overlap |
| `hlr._fold_arc_loops`, `arcfit._sil_chains` | pure-Python pair scans | vectorized, first-match order kept |
| `hlr._snap_rim_crossings` | every arc against every arc and line | vectorized pretests implied by the loop's own tests |

Every prefilter is exact (a ray, facet or face outside the box cannot
qualify). Checked with `scripts/head-ab.py` against f5b21ec's own functions on
the filled SVG, 20 parts across both engines: 15 are identical and 4 differ by
antialias noise only (1-32 px, nothing above the lab's diff threshold). 3649
under naive loses a 7 px gray fleck in a dark recess, which the old clip drew
and the new one does not. (The first check read the PNG outputs, which carry no
fills, so it could not see the fill change at all.) Timed on this Mac:

| part | naive | occt | census before |
|---|---:|---:|---|
| 15623 | 21 s | 28 s | timed out, every slot |
| 644 | 16 s | -- | naive died; white-naive 580 s |
| 10a | 80 s | -- | timed out / died, every slot |
| 2552 | 12 s | 11 s | occt 134 s |
| 3811 | 131 s | -- | -- |

The pre-existing red `test_a_sticker_is_not_clipped_by_the_slope_it_is_stuck_to`
reads 5.12% both ways; it is not this.

**3811's PNG was solid black because the PNG path had no arc cap** -- fixed in
7bc3fa2. 9885879 capped an arc's stroke at half its radius only in the SVG
writer; the gray and mono PNGs (the label) drew studs at full width.
The radius cap is gone since: studs draw at their own tier
(`process.StudTier`) and every other stroke at one per-icon weight.

`shade._seam_edge_mask` and `attach_group_gradients` were the next quadratic
pair (e05c278): 0 px on 9 parts, 60474 288 s -> 135 s and 3960 44 s -> 20 s
with refinement on, where they dominated.

**Next:** a census round over the parts that time out, to measure
what moved. 10a and 3811 are still slow; their profiles point at
`hlr.cull_orphan_runs` (`nearest` is linear per call, 4,800 calls),
`geom2d.arc_regions`/`_chord_on` (a buffer per arc) and `shade.order_faces`.

**Other slow classes Mike named, not started:** ribbed hoses and tire treads
(one segment repeated -- draw it once and stamp it?); 4510086c, a sticker on a
large tile, whose cost is probably the decal; 11091, 80503, 92738 and 3847
are not regressions -- they timed out only in run 126, the SIGSEGV-handler
hang, and drew again in run 127.

## 2026-09-25 (night): occt retries, a decal fill, and a full occt redraw in flight

Pushed through 330fd4a. Launched 23:33 from this checkout; do not relaunch any
of these -- `onto jobs` names them.

| task | node | parts | what |
|---|---|---:|---|
| `slot-white-occt-0925` | studio | 884 | errored-part retry -- done, 324 recovered |
| `slot-silhouette-occt-0925` | keiei | 633 | errored-part retry -- done, 76 recovered |
| `slot-translucent-occt-0925` | msb-uai | 122 | errored-part retry -- done, 30 recovered |
| `slot-decal-0925` | msb-uai | 636 | never-tried decal fill -- done, filed |
| `slot-occt-0925` | msb-uai a9e8e321 + studio 0834b78e, keiei 3d8cf41f | 20,597 | whole occt slot redrawn at 3c9e936 (`--overwrite`) -- killed 09:30 at 20,534 rows |
| `slot-occt-0926` | msb-uai 1ca52cad + studio, keiei | 392 | the redraw's failures at 71388a2 -- killed 10:05, ingested |

The last two are launched by a local chain script (log `out/chain-0925.log`)
that waits for the earlier tasks to leave `onto jobs`. If this Mac restarts
before the chain logs "chain done", launch whatever it had not reached by hand
with the commands in that log's script (session scratchpad; the flags match
the render-corpus-batch skill, plus `--overwrite` on the redraw).

**The decal fill is done and filed** (00:40): 7 drawn, 622 `none`, 7
timeouts. Its attempts are in corpus.db via `db.ingest_store`, the 7 drawings
under `renders/decal/`. 235695b makes `slot-coverage.py` read store attempts,
so those 629 now count as tried rather than never.

**Running: `slot-occt-0926c`, the slow-or-failing occt round** (1,094 parts,
92 batches), launched 16:45 at e05c278 from a clean worktree (`--sync-from`;
this checkout carries a peer's uncommitted `process.py`/`trace.py`). onto
6d6908c made `--workers` one ceiling across every node, each sized to what it
has free, so the keiei oversubscription that killed `slot-occt-0926b` is gone:
`--workers 24` came up as msb-uai 11, studio 3, keiei 5. Jobs 62e631cc
(msb-uai), 870f9672 (studio), dddc7bc4 (keiei); deadline 00:39. Stream and
ingest-watch are running from this Mac (`out/fetch-slot-occt-0926c.log`,
`out/ingest-watch-slot-occt-0926c.log`). When it ends, compare the timeouts
against the list's 605 slow / 489 failing.

Still undone: `out/slot-occt-0926b` and its ten `died on signal 15`
ProcessDied rows in corpus.db (the killed round) -- delete both, asked.

Build the list at launch, not before (occt slot only):

    .venv/bin/python scripts/slow-or-failing.py --out out/slot-occt-<date>
    # 10:10 today: 635 drew in >= 120 s, 459 failing, 1094 parts
    d=out/slot-occt-<date>; P=/Users/mike/.local/bin:/opt/homebrew/bin:/usr/bin:/bin
    scripts/run-slot.sh --overwrite --detach --timeout 8h --in brick-icons \
      --task slot-occt-<date> --each $d/batches.txt --workers 32 --retries 1 \
      --env PATH=$P --env SOURCE=occt --env KEEP=$d/renders \
      --env EXTRA='--shade-style flat3 --line-width 1.4 --silhouette-width 1.4' \
      --out $d --to $d --any -- scripts/census-batch.sh occt 150 $d {}

Push first, or pass `--sync-from` a clean worktree -- a node draws only a
pushed HEAD. run-slot.sh copies the list to every node it readies.

The occt redraw will queue a large batch on /review: every drawing it
displaces by 12 px or more.

## 2026-09-25 (later): reference slots on the fleet, the shading cluster built

On `main`, this shared checkout. Nothing is pushed; ask before pushing. A peer
session holds uncommitted edits in `brick_icons/db.py`, `tests/test_review.py`
and `tests/goldens/defects.toml`; stage explicit paths only. The lab server on
port 8792 is another session's and predates every route and module below.

**Landed, ee9a49c: `reference-gray` and `reference-lines` LDView slots.**
`--ldview-look color|gray|lines` (`render.LOOKS`); gray is flat3's gray under
flat3's light with no edge lines, lines is `-EdgesOnly=1` with hidden lines
removed. The `-EdgeLines=1` the argv carried was never a key LDView reads;
`-ShowHighlightLines` is the switch. `scripts/ldview-batch.py --look --source
--dir` fills a slot's tree in the census layout (SOURCE marker, one JSONL per
batch with a measurement row per part, `renders/ldview/<part>.webp`), and
`ingest-watch.py` / `db.rebuild` now index WebP under a census tree.
`cells.engine_for` files every `reference-*` slot under `ldview`.
`refill-slot.sh` branches to it when the slot's engine is `ldview`.

**Running: `slot-reference-gray` on studio (87f1edb4) and `slot-reference-lines`
on keiei (4c9fab48)**, 20,597 parts each, launched 14:47 with `onto sync` +
`onto run` directly (run-slot.sh refuses a checkout ahead of its upstream).
Fetch streams and `ingest-watch.py --until <task>` are running from the
session that launched them; when both tasks leave `onto jobs`, confirm
`renders`/`measurements` rows for both slots match the file counts, and run
`scripts/index-slot-renders.py --source reference-gray` (and `-lines`) if the
watcher died first. Zero errors through 20,000 parts.

**Landed, 48b2e00: chord facets.** `occt._chord_facet` identifies a facet by
its PLANE (perpendicular to the axis, at cos(pi/N) of the radius, vertices on
or inside the circle); `_absorb_dome_walls` accepts it (3626cpnf's front band
takes the head's ramp) and `_pool_chord_facets` joins a chord-facet group to
the exact span's ring (14769's octants and its 28 facets, one ramp).
`occt.CHORD_FACETS` disarms both. 3626cp7d, 4595, 3001 byte-identical.

**Landed, fe906c3 + 48a9fcc: tone bands for the bent tubes.** Two things
tried and failed before it, both inferring rings from the tessellation:
region-growing facets under a planar-normals tolerance (greedy growth walks
along the spine as readily as around it; a shallow dish passes any tolerance
because its normals are all near one direction, so 3960 shattered) and
cutting adjacency at the small mode of the dihedral (the tubes are
triangulated, so quad diagonals share that mode). What landed measures the
FIT: `shade.radial_misfit` (domes 0.18-0.21, tubes 0.31-0.35) and
`shade.gauss_spread` (does one normal direction recur far apart on screen:
tubes 0.79-0.91, 3262's dome 0.30, 32062's fillet 0.28-0.43). Past both
gates a radial group's members take their own Lambert brightness posterized
to 8 levels, one flat element per level. Moves 3127a, 3127b, 15439 and
53119's swirl; every dome, dish, head and fillet on the sheet is
byte-identical. `shade.TONE_BANDS` disarms it. 28925c01's hull (174 groups,
152 singletons) is untouched: a third mode, not started.

**Landed, 2b15c3c: the sweep.** Mike's call after seeing the bands: the tubes
want analytic "tentacles". `brick_icons/sweep.py` reads rings back off the
AUTHORED quads (the flattener tags each quad's two triangles with `quad`),
fits a circle per ring, and replaces each station pair with a cone frustum,
built long and cut to the two ring planes (`occt._cut_to`, a plane Splitter;
Common against a half-space returns nothing) so neighbors sew and no joint
draws. Gates, all declared or measured: every spine edge carries a type-5
line (a hex nut is rings of quads too), the radius never collapses faster
than the spine advances (`MAX_TAPER`; 3960's dish is rings too), rings fit a
circle. `sweep.SUBSTITUTE` disarms it. Sheets on the wall: `sweep, frustums
cut to the ring planes` (3127a, 3127b) and `sweep on scan hits (small)`
(2583's rail corners go smooth). A scan of 4,000 random parts fired on 169
before the condline gate. 3127a, 3127b and 2583 are redrawn into the occt
slot (run 120ish, `by: lab`).

**The sweep is exact per piece, not an exact tube -- checked 2026-09-25.**
Each frustum is an exact cone, but the chain is a secant approximation of the
authored tube: the authored ring vertices sit up to 2-3.3% of r inside it,
because a frustum around the chord cut by a ring plane tilted 11.25 deg has an
elliptical section wider than the ring. On a tapered chain (3127a/b) adjacent
cones cut by one plane give different ellipses, 2.9% of r apart, and OCCT
sews none of those joints at `TOL` (they sew at 0.2); on constant-radius
chains the gap is under 0.6%. No ink is drawn at 3127a's unsewn joints.
Renders at 1600px (wall: `sweep, full parts at 520px`, `sweep, close crops`)
show what that means on the page: every outline still kinks at every joint
(each frustum's limb is straight), 3127a's inner limb went from a smooth arc
to a polyline ending in a barb, and 87748 -- 9 short tubes of 1-4 frustums,
not one 21-segment ring -- keeps flat facet patches mid-segment, gains a thin
gray stroke at one joint, and one segment that had a smooth radial highlight
is now banded. 519o and 75652 barely move. Filed through the lab:
`3127a-` and `3127b-sweep-inner-limb-barb`, `3127a-` and
`2583-sweep-joint-kinks-and-steps`, `87748-sweep-joint-stroke-and-bands`, and
`87748-rim-partly-unswept` (not a regression: rings of 13 and 15 vertices fail
`_fit_ring`, so part of each band stays facets). The numbers come from
`scripts/measure-sweep-fit.py`.

**Unmeasured: the sweep may double 519o's render.** One run, not interleaved,
on a loaded box: about 3 min with `sweep.SUBSTITUTE` off, 6 with it on. Its 64
frustums each run two plane Splitters in `occt._cut_to`. Measure it
interleaved before a census redraw takes the spring family.

**Landed, 185b376: circular bends are exact torus sections.** Where a run
of a swept tube's station pairs lies on one circular bend at one radius,
`sweep._bend` / `_merge_bends` hand OCCT one torus face (`occt.torus_face`)
instead of frustums. That covers every bend of 2583, 75652, 87748, the
Fabuland handlebars u9203/u9207 and the minifig 98397 -- the last three are
LDraw's own `t??q` torus primitives, which reach the detector as ring quads.
The fill slices each torus along the bend (`_torus_faces`, `_torus_cuts`),
and `fill_ops` judges a slice by its whole `surface` in the residue and
crumb passes, or thin slices vanish as white stripes. Sheets on the wall:
`swept bends rebuilt as exact torus sections` and its close crops. Redrawn
into the occt slot (run 121) for /review. `sweep.BENDS` disarms it.
**Next:** the tapered hooks (3127a/b) need a canal surface -- a circle swept
along the spine with a radius law (`BRepOffsetAPI_MakePipeShell`) -- and
the minifig handlebars 30031/51723 are built from `1-8cyli` pieces, not ring
quads, so neither sweep path reaches them yet.

**Still banded, not swept:** 15439 (540 triangles, 49 quads: a triangulated
tube; pairing triangles back into quads is the next step for the detector)
and 53119 (rings are not circles). 28925c01 untouched.

**Flaky, not red:** `test_the_seam_veto_keeps_an_arc_the_part_declares`
failed once in a batch run and passes alone and in the next full run.

**Redrawn into the occt slot for /review** (run 119): 3626cpnf, 14769, 3127a,
3127b, 15439, 53119. Defects `15439-enormous-shading-problems` and
`3127b-tapered-hook-has-shading-problems` carry today's note.

**Landed, 9d789a2: the wall offers no Legacy family** (naive slots stay in
the lightbox only, per Mike). `lab/src/shared/materials.ts` knows the two new
slots.

**Pre-existing red at HEAD:** `tests/test_occt.py::
test_a_sticker_is_not_clipped_by_the_slope_it_is_stuck_to` fails with every
constant above disarmed, so it predates this work (likely 375f8cd's trimmed
walls or the peer's uncommitted edits); not chased.

**Next:** verdicts on /review for the six redraws plus the six from the
morning; then a census round under occt, since chord facets and tone bands
move shading across the library. Sheets on the wall (zone brick-icons) are
the evidence: `chord facets`, `tone bands, gated on misfit >= 0.3 AND gauss
spread >= 0.6`, and `pairs of after | reference-gray`.

## 2026-09-25: the wall's color picker, and decoration masks for it

The wall's header takes a LEGO color (the `--part-color` field) and redraws every
part as if it were molded in that color, keeping outlines and printing. Printing is
known exactly where a render marks it: fills that are not the part's own color
carry `class="deco"` (root `data-marks="deco"`), bake-thumbs writes a mask beside
each thumbnail under `out/thumbs/<slot>/mask/`, and the routes serve it with
`?mask=1`. Where a part has no mask the wall falls back to guessing printing from
color, which gets gray and white printing wrong. Code: `lab/src/wall/ink.tsx`,
pezlie's `imageFilter` / `maskUrls`, `trace.deco_mask_svg`, `thumbs.MASK_DIR`.

**In flight: `slot-occt-deco`, job a226a42b on msb-uai,** redrawing the 12,276
decorated parts of `occt` so they carry marks (~4h from 15:05). It closes itself:
`out/ingest-watch-slot-occt-deco.log` ingests and bakes each pass and stops after
the job ends. Check with `onto logs a226a42b | grep progress | tail -1`.

**After it lands:** onto delivers to `.claude/worktrees/clean-launch/out/slot-occt-deco`,
which is a symlink to `out/slot-occt-deco` -- the job was launched from that
worktree by mistake. Only once `onto jobs` stops listing the task, run
`git worktree remove --force .claude/worktrees/clean-launch && git branch -D clean-launch`.

- Only `occt` has masks. Every other slot falls back to the color guess until it is
  next redrawn, which now marks decoration by itself.
- About 1 in 10 redraws lands on `/review` as a real change: the engine has moved
  since those parts were drawn. A redraw that changes fewer than 12 pixels no longer
  queues (0e5319f). About 15 one- and two-pixel entries went in before that fix and
  can be judged neutral.
- The lab API on :8792 was restarted to pick up the mask routes. An API older than
  802f54f answers `?mask=1` with the drawing, and a colored wall misshades.
- `out/node-rescue/msb-uai/corpus.db.stale-schema-20260925` (18 MB) is a node-only
  file copied off before a forced sync. Delete it once nobody wants it.

## 2026-09-25: invalid merged faces, sliver loops, and the shading cluster

On `main`, this shared checkout. Today's commits, `git log --oneline @{u}..HEAD` for
what is still unpushed: e7e621c (unmerge
invalid merged faces), c4d4631 (72632 test), 20bfbcb (catalog links use the design
number), 3b1e825 (lightbox "Mark fixed" button, `POST /api/corpus/part/{id}/fixed`),
86d0e6f (`scripts/decal-projection-oracle.py`), 62158e6
(`scripts/ldview-decal-reference.py`), 5f289c9 (history read through the healer),
5538d77 (`trace._drop_sliver_loops`), f5b6da9 and fdb30f4 (defect notes). The review
queue lists only the newest unjudged entry per part since d3579aa.

**Landed, judged on the wall (zone brick-icons), awaiting /review verdicts:** 39789,
3245cpz5, 38583, 72632, 4151b, 64179.

**Landed, 375f8cd: curved walls honor their trim.** 3039's tube is cut by the slope
and `occt._faces_for` / the occluders built the wall's polygon and depth probe from
the UV rectangle, so the removed part of the tube claimed pixels in front of the
slope (a gray crescent on plain 3039, blobs inside 3039pc1/pca's prints). The wall
now stops at the face's outer wire (`_face_uv_outline`, `primitives._in_outline`);
`occt.TRIM_WALLS` disarms it. Untrimmed walls are byte-identical. Any slope brick
with a tube or stud cut by the slope (3037, 3038, 3040, 3665) moves; the plain-3039
crescent is the cheapest regression check.

**Diagnosed, unbuilt: the shading cluster** (15439, 28925c01, 14769, 3626cpn*, 3262,
3127). One mechanism: a curved surface reaches the fill as exact spans AND as
authored facets on the same surface, and the two are shaded by different models. On
3626cpnf the front quadrant's middle band is an exact 90-degree span with a linear
binned ramp, while 767 facets at 12.75 from the axis (16-gon chords of the r=13 head)
take the dome-style radial ramp; `occt._absorb_dome_walls` should hand the span the
facets' ramp but passes 3 of 419 candidates, because `shade.facet_on_wall` tests
vertices at 0.002 of the radius and print tessellation on a chord plane sits up to
0.25 LDU inside the surface. On 14769 the outer wall is exact octants for half the
turn and 28 chord facets at 19.62 for the rest, ramped separately, and the surviving
exact tiles are non-adjacent so `_merge_wall_gradients` pools a ramp with a cliff in
the gap. Proposed: accept a facet whose plane is a chord plane of the wall's cylinder
(normal ⟂ axis, offset ≈ R cos(π/N)), not only one whose vertices touch it, and pool
its samples into the wall's ring. Probe scripts were in the session scratchpad and
are gone; `scripts/_sheet.py` and in-process monkeypatching rebuild them in minutes.

A second, bigger fault in the same cluster: a hand-faceted BENT TUBE (3127a's hook,
768 facets in one group; 15439's moustache, 506 in one group) is one plane group
whose normals wrap the whole sphere, and `attach_group_gradients` gives it one 2-D
radial ramp, whose binned stops average every azimuth to nearly one tone (3127a: #9a
to #8a). An exact cylinder span gets a ramp ACROSS the tube; the facet tube needs the
same, which means splitting the group along its spine into nearly-straight runs and
ramping each across, the way `_relax_facet_cylinders` already does for a closed
facet cylinder. That is a design step. 28925c01's hull is a third mode: 396 planes
in 174 groups, 152 of them singletons, so the hull's condlines are not grouping it.

**Rules from Mike today:** never use naive as an oracle (memory `naive-is-not-an-oracle`);
`edge_truth.py` still takes visibility from naive's z-buffer. He asked whether to
redo the reference set in a neutral gray / lines-only mode; recommended two new
slots (`reference-gray`, `reference-lines`), undecided.

**Not defects:** 004462c's decal sloppiness is mostly authored polygons; smoothing
adds mild wobble governed by `unwrap.CORNER_TURN`, and the ROBO oracle
(`scripts/decal-projection-oracle.py`) measures it. 3813 and 10830's edge gaps are
HLR visibility and a missing rim span respectively, noted on their records.

Demo artifact of the three fixes: https://claude.ai/artifact/MSSdkNqYPfnbtUuFLDNou3

**Next action, and two decisions that are Mike's.** Nothing is pushed; ask before
pushing. The shading cluster is diagnosed and unbuilt, and both fixes move shading
across the census, so Mike said he wants a read before they are built: (1) the
chord-plane test in `occt._absorb_dome_walls` (heads' median band, 14769's octants),
contained; (2) splitting a hand-faceted bent tube's plane group along its spine and
ramping each run across (3127, 15439), a design step. Put the two to him as one
question -- now, ahead of a census round, or after the current queue is judged --
and build whichever he greenlights, with a before/after/diff sheet per part on the
wall. The second open question is whether to add `reference-gray` and
`reference-lines` LDView slots (neutral gray, no edge lines, flat3's light vector;
and lines only) so shading and linework each have a real oracle; naive is retired as
one. `tests/goldens/defects.toml` and files under `lab/` carry other sessions'
uncommitted work: stage explicit paths only, never `git add -A`. The lab server on
port 8792 predates today's routes; do not restart it, it is another session's.

## occt refresh at the tail-parity engine, landed -- 2026-09-17

Two fleet jobs redrew every `occt`-slot part at `143ed40`, the first build
after `490c87d` ran occt through the naive stylization tail. Launched 00:29,
both home and indexed by 09:05; `stale-renders.py` shows `occt` 19,962 fresh
and 89 still stale -- the parts that did not come back (71 timeouts at the
300s cap, all but 3 on msb-uai, 8 GEOSException, 5 ProcessDied; list in
`out/slot-occt-tail-missing.txt`). The other occt slots (white, silhouette,
translucent) were not refreshed and are all stale.

| task | node | parts | workers | dir |
|---|---|---|---|---|
| `slot-occt-tail-studio` (`149dd1f5`) | studio | 8,912 | 8 | `out/slot-occt-tail-studio` |
| `slot-occt-tail-uai` (`a682e001`) | msb-uai | 11,139 | 10 | `out/slot-occt-tail-uai` |

Each has its own `onto fetch --stream` and `ingest-watch.py --overwrite --until`
(pids in `out/fetch-<task>.log`, `out/ingest-watch-<task>.log`). The lists are
`stale-renders.py --slot occt`, shuffled and split 8:10; the slot's 658 errored
parts are not in them. When both land: `scripts/stale-renders.py` should show
`occt` fresh, and `slot-coverage.py` still 658 missing.

Done to launch it: `main` pushed to `origin` (52 commits, the nodes take their
base from the remote); both nodes force-synced, the 21 files studio held being
committed sources, not job output; `scripts/run-slot.sh` grew `--overwrite`,
which reaches the watcher -- a refresh without it fetches everything and
indexes nothing (see the skill).

**Open, and not begun -- Mike's words, 2026-09-17: "we also need to figure
this out at some point":**

- **Extent-keyed tail tolerances.** His phrase. `490c87d` scales the shared
  tail's pixel-sized tolerances by `px`, one render pixel in engine op units;
  the likely reading is whether they should key on the part's drawn extent
  instead. Not confirmed with him, and nothing measured.
- **Whether 6589's axle dashes stay.** His phrase. The sheet
  `out/sheets/6589-tail-guard.png` (on the wall, zone brick-icons) shows the
  occt drawing before and after the tail change: the pinch guard removed a
  K-shaped mark beside the axle hole and left short dashes on it. Undecided.
  The two naive halo rows for 6589 in `defects.toml` are closed by the same
  commit; that is a separate matter from the dashes.

## Slot materials, lightbox viewing, cell corners — 2026-09-15

**A merge someone else started is open in this checkout.** At handoff, `main`
was mid-merge of `replaces-both-ways` (built in the agent worktree
`.claude/worktrees/agent-ad4ead163d4041051`, on top of the `replaces` work
below), with one unresolved conflict in `lab/src/corpus/Lightbox.tsx` and a
large index of that session's staged changes. It is not ours: do not resolve,
abort or continue it, do not stage anything while it is open, and do not run a
bare `git commit`, which would take the whole merge under your message. A
path-scoped commit simply refuses during a merge, which is how it was found.
**This section of HANDOFF.md is therefore uncommitted** — commit it once the
merge is finished by whoever owns it, naming the path.

On `main`, in this shared checkout. Nothing is pushed: run
`git log --oneline @{u}..HEAD` for what is ahead, and `git status --short` for
what other sessions have left uncommitted. **Leave those alone** — at handoff
they were `tests/goldens/defects.toml`, `pyproject.toml`, `uv.lock`,
`tests/test_cqsvg.py` and `tests/test_occt.py`, none of them mine. A worktree
sibling session (`tn-backfill-0f`, in `.claude/worktrees/tn-backfill`) shares
the repository.

**Commit by naming paths on the commit itself** — `git commit <paths> -m …` —
never a bare `git commit`, which takes the whole shared index. A pathspec only
matches files git already tracks, so `git add` a new file first, then still
name it on the commit.

### What landed

Two specs, both marked built: `docs/superpowers/specs/2026-09-15-slot-materials-design.md`
and `…-lightbox-viewing-design.md`. The implementation plan beside them is the
pre-review draft, not what shipped; read the code.

- **Slot materials** (`fa32e98`…`56bdbf9`): `lab/src/shared/materials.ts` gives
  each render slot a color, finish, opacity and optional stroke;
  `MaterialBar.tsx` draws one at any size and exports `CHIP` (34×14) plus the
  shared `.material-chip-label` layout. The lightbox's Measurements section
  (`lab/src/corpus/Measurements.tsx`) is now chart-ordered rows with chips,
  p90/p99 shaded cells and secs as material bars.
- **Stats dashboard** (`de4a42e`): cost bars filled with materials, chips on
  coverage and cost rows, render-seconds recolored to the engines' material
  colors.
- **Lightbox header** (`b9e76ea`): id white/bold in `--wzl-font-ui`, a category
  that has a badge drawn as that badge inline and filtered out of the tag row,
  year range on the title line.
- **Outline toggle** (`ae4bf34`): `?outline=1` on the render route rewrites
  zero stroke widths as it serves the SVG; the lightbox checkbox adds it for
  translucent slots only.
- **Zoom viewer** (`ebc6055`): double-click a tile for a 1×–8× pan/zoom modal.
- **Cell corners** (`bc592f0`): badge radius factor 0.63 → 0.78, `cornerPad`
  halved, and a `replaced by <id>` / `replaces <id>` line above the part number.

### Decisions made in conversation, not recoverable from the code

- **The two stats line charts keep their own `--slot-*` palette.** Three occt
  slots share one material color, and a line chart needs a hue apiece. Their
  legends get no chips either — a chip beside a differently-colored line swatch
  gives one slot two colors. This was asked and answered explicitly; do not
  "finish the job" by materializing them.
- **A timed-out bar is a dashed outline, not a faded bar.** Fading was tried
  and rejected: a faded solid bar reads as a translucent material.
- **A low `extra_d99` is not shaded.** Every silhouette slot sits near 0.45, so
  shading low values would mark them all.
- **`replaces` is a client-side reverse index** over the loaded cells, not a
  server field. A part that is both shows `replaced by`.
- **The translucent-naive renders already draw their strokes**, so the outline
  toggle is a deliberate no-op there; only translucent-occt ships zero widths.
- **The Measurements table's corner `<th />` is deliberately empty.** Putting
  text back means borrowing or duplicating `corpus-visually-hidden`, which an
  earlier review rejected.
- **Escape ordering in the lightbox** is one handler checking `zoomedSlot`, not
  a second listener — two listeners on `window` cannot be ordered reliably when
  `window` is also the event target.

### Traps worth knowing before touching cell painting

- **The goldens do not cover the corner geometry.** `paintCommands` stores
  caption and badge objects; the radius/pad maths runs in `draw2d.ts` at draw
  time. Goldens stay green while the geometry moves, so a visual check is the
  only gate.
- **The wall cannot show you this.** Its camera keeps on-screen cells around
  44px, under `BADGE_MIN_PX` 56 and `LABEL_MIN_PX` 88, so badges and captions
  never draw in a plain screenshot however you set the cell-size slider. The
  way that works is a temporary preview page calling the real
  `drawOverlays`/`captionsFor`/`badgesFor` at fixed sizes, captured headless,
  then deleted.
- **Headless captures of the lab need CDP, not `--screenshot`.** Chrome's
  `--virtual-time-budget` fast-forwards timers while real fetches are still in
  flight, so the lab's 5s "page did not start" trap fires and that is all you
  photograph. `debug/shots/shoot3.mjs` (gitignored) waits on a selector and
  clips to an element; `shoot5.mjs` captures the viewport instead, which is
  what a `position: fixed` overlay needs. Both take a URL, an out path, a wait
  selector, a clip selector, a port, optional click text and an optional JS
  prep snippet.
- **Do not leave headless Chrome running.** 21 leaked instances each loading
  the full 24k-part wall wedged the lab server for about a minute.

### In flight and next

1. **A subagent was mid-task at handoff**: moving the `family`/theme caption to
   the bottom-right corner (`CellCaption.corner` has no `'br'` yet — it has to
   be added and handled in `draw2d.ts`), and easing `cornerPad` at small sizes
   where the top text now crowds the edge. Large cells should stay as tight as
   they are. Check `git log --oneline -5` for whether it committed; if it did
   not, the work is unstarted.
2. **Queued, not begun: `minifig` joins `printed` and `sticker`.** Move it from
   `STRIP_BADGES` to `CORNER_BADGES` at `'tl'`. Corner badges draw as a row
   inward from the corner.

   Only two discs fit that row across the usable range, and one below 88px —
   measured off the real `badgeGeometry`, not derived. With minifig added, four
   tags compete for those slots, and exactly one three-disc combination is
   reachable: minifig + printed + popular, on six printed minifig heads.
   **Mike's ruling, 2026-09-15: fit three at larger cells** and drop to two only
   at small sizes, so raise the clamp rather than write a precedence rule for
   the common case. **When the row must trim, favorite (`popular`) is the most
   important of the three and survives** — his words. He did not rule between
   `minifig` and `printed`; ask rather than invent it.

   Related and pre-existing, found in review, deliberately NOT folded into the
   in-flight change: `Math.min(index, last)` stacks discs on one center past the
   clamp instead of dropping them, and the hit test disagrees with the paint —
   `Wall.tsx`'s `worn.find(...)` takes the first match in array order while
   `drawOverlays` paints in that order, so the last one lands on top and a click
   follows the badge you cannot see. 24 parts tagged both `replaced` and
   `replaces` below 88px navigate to the wrong one. `findLast`, or matching on
   disc index, keeps them in agreement. This belongs on GitHub, not in
   `tests/goldens/defects.toml` — that file is a render tracker keyed to part,
   engine, mark and judged sha, with a closed symptom vocabulary, and a slotless
   row in it either never asks for review or asks forever.
3. **Owed: one consolidated review** across the second batch (dashboard, header,
   outline toggle, zoom viewer, cell corners). The first batch's reviews caught
   a reachable duplicate React key, an unbounded loop and a test that passed
   with its subject reversed, so this is worth running rather than skipping.
4. **Offered and not taken up**: the zoom viewer is a full-viewport white sheet
   because that is the render's own ground; the user may want the drawing on a
   panel sized to it instead.

## Decal sheet defects: six fixes, committed, 2026-09-13

On `main`, committed with the re-frozen `tests/goldens/decal-hashes.txt`;
nothing is pushed and nothing is redrawn. The A/B scripts and labeled sheets
are in `debug/decal-causes/`, which is gitignored, and every A/B disarms the
change in-process.

**Next is the render pass.** `renders/decal` was drawn 2026-09-08, and every
sheet in it differs from the tree.

1. **`bind` checks tangency, not just distance.** A wall refuses a triangle
   leaning more than 60 deg off its surface normal (`WALL_TANGENT_MIN`). Over
   400 printed parts, flat ink captured by a wall measured under 0.1 and real
   wall ink 0.5 and up. Among planes, the most parallel wins, unless the print
   lies on a plane (`BIND_ON_TOL`, 0.01 LDU), where distance decides; that
   exception keeps 4740p03's crease clean. Fixes the rounded-corner ink
   (3070bd05, 6148328s, 35787d01), the true circle on round tiles (6057849d)
   and POLICE (4215ad0a/b).
2. **A curved carrier's canvas is the bounds of its ink**, not the full turn
   (15068dy6, 93606dym, the heads).
3. **A connected print cut across carriers is flattened whole**
   (`_pieces_across_carriers`). It qualifies when two or more carriers each
   hold 2% of it, at least half of it is bound, and parallel planes count as
   one carrier. The rest of the print on its main plane is carried into the
   flattening by a similarity fitted on that plane (rigid there to 0.026 LDU),
   so it stays beside the piece: u9102p04's dots, 194305fc01's "402". Only
   when that rest cannot come along, or the main surface is a sheet's front
   and back (u9533), does a piece over 80% on one carrier stay on it -- the
   flat 80% cap had dropped 2345p05's print on its corner returns. The flattening now reads LDraw up and
   keeps outward handedness. It is re-wound consistently first, because `lscm`
   folded pieces of mixed winding, and scaled to the print's own area, where
   before it had no size at all. Fixes 4616559cc01, 6155286wc01, 169665fc01,
   18973p02, 4174735bc01 and 6255869mc01.
4. **A region drawn with arcs also carries its polygon, under a nonzero
   fill**, so neighbors can no longer crack apart. Enclosed ground specks on
   the 59 went from 1,489 to 347, against 310 with fitting off entirely.
   Carrier faces use the same fill rule.
5. **`span_carrier` turns its axis for a cone family that widens.** The
   negative taper had put 43898p02's wall 24 LDU off, so nothing bound to it.
6. **A part with no color-16 geometry carries its print on its own facets**
   and drops the bare sheet side: 4297014e/f, 4613857e, 59718a, 168315d and
   4188571a now draw their fronts.

Verified: on the 393-part decal corpus, with every change on and off, 376
sheets change, 2 lose area (46413d02, 73200bpw4; both read better) and 13
change panel count, all reviewed on `sheets/ab-final-flag-*.png`. Under
`BRICK_GOLDENS=full` only outline-flat3__32062, outline__32062 and
outline-flat3__3941p01 drift, and all three drift at a clean HEAD too.

Still wrong:

- 49098py1's tire text sits on a torus sidewall, so each letter flattens alone
  and falls under the sliver rule. Fixing it needs a torus carrier, and
  `parse_primitive` has no torus case.
- A crossing piece still lands apart from the print beside it when it does
  not qualify: 49588p04 is under half bound (0.35), and 27062p01's pieces do
  not flatten.
- A cone print unwraps as a rectangle, so a flat dish's stripes come out as a
  thin band (43898p02). The fix is the cone's development, but Skirt carriers
  have no single apex.
- 85984d0d reads 180 deg off, but LDView draws the plate upside down on the
  part as well.
- In occt, not on the sheet: 4215ad0a draws undeclared letter edges on "ICE"
  only (the part declares no type-2 lines). 15068dy6 and 93606dym lose a wedge
  of print to a body facet judged nearer; their ink is inside the wall's
  sector and levels, so this is not the 3941p01 miss. 85984d0h and 3069bd0j
  lose glyph pieces under `MIN_FRAG_AREA`. The spiderwebs on formed stickers
  are gone at the tree (7311033).
- Tried and rejected: painting regions largest first and extending each under
  its later neighbors cleared the cracks, but lost 4620856dc01's dots and
  moved 6148328ac's stripes.

## occt draws a decal as a triangle spiderweb, and 780 render rows point at nothing, 2026-09-13

Four things came out of one night. Two are findings with the measurements
behind them, one is a fix waiting to be committed, and one is a small piece of
UI nobody has built. Read the first two before touching `_snap_rim_crossings`
or the coverage numbers -- both have dead ends already paid for.

### The lab index page crashed; the one-line fix is committed (9e51486)

`lab/src/config/nodes.ts` declared the `sources` control as `f.value`, which
labkit documents as "a leaf with no declared kind: the rule chain decides".
Nothing gives `sources` a kind, and `ControlPanel` sorts every node into a leaf
or a group with no third case -- so it reached `Object.keys(undefined)` and took
the whole index page down. `/corpus` was fine because it builds its panel from
`PARAM_GROUPS` instead.

`.hidden()` is the fix: `isLeafVisible` runs BEFORE the leaf/group test, so a
hidden leaf is skipped entirely, and this one should never have been a control
-- no renderer is keyed for it and the pane toggles are what set it. It still
persists in the trial config. `lab/src/config/ControlPanelSchema.test.tsx` is
new and renders the panel over everything `buildSchema` produces, which is the
class of bug nothing was guarding.

**This was not caused by the backend restart.** The CLI flag set is
byte-identical between the pre-restart commit and HEAD.

### A decal becomes a spiderweb because composites never merge

`6155286wc01` is the clearest specimen: the flat `--decal` sheet is two clean
printed panels, and the projection is a web of triangle chords. **480 of its
489 drawn ops are lines tagged `sil`** -- silhouettes, not declared edges --
against `98138p83`'s 5.

The sewn shape is unmerged: **290 triangles to 265 faces**, where it should be
about 4. Those 261 planar faces collapse to **27 distinct planes** (biggest
coplanar groups 94 and 76; median angle to the nearest other normal 0.00 deg),
so they are flat and coplanar and simply did not merge. Every leftover face
boundary then reads as a silhouette.

Eliminated, with the measurement: `timing.counts()` is EMPTY, so
`_unify_survives` did not trip the segfault guard -- `UnifySameDomain` ran.
`_pierce_seams` pins 0 edges, so nothing was held back by `KeepShape`.

The split is by part form, tris-to-faces:

    printed p       20.9x  34.0x  40.5x  11.9x
    composite c01    1.1x   1.6x   1.6x   1.1x   1.2x
    sticker d        1.4x   2.3x   4.2x  13.0x

**Every composite fails.** That is the thread to pull.

**Unmerged is necessary and not sufficient**, so do not stop at it: `93606dym`
is equally unmerged (586 to 427) and draws 0 sil ops -- its defect is "missing
polys", the opposite failure. Something else decides whether an unmerged shape
produces a web or nothing.

### 780 render rows point at deleted files, and they inflate occt's coverage

    out/slot-occt-fill/renders/occt              712 rows  occt
    out/slot-silhouette-occt-fill3/renders/occt   68 rows  silhouette-occt

All 780 are in scope. The row says the slot HAS a drawing, so `slot-coverage.py`
counts them as drawn while the wall has nothing to show -- which is why
`u66p03`'s thumbnail is blank. occt reads 19,827 drawn against 770 missing; 712
of that 19,827 are dead, so its real gap is close to double the table. The files
are gone, so this is a re-render and not a re-point. The in-scope occt list is
`out/dead-occt-parts.txt`.

### "Unofficial" is the `t` parts, and only the badge is missing

The `t`-prefixed parts are third-party -- BuWizz hubs and cases, not LEGO. Their
marker is `|` in the description, already the sole entry in
`db.OUT_OF_SCOPE_CATEGORIES`. 162 of them, 93 live, all rendered.

`u9` is NOT this set: those carry `0 !LDRAW_ORG Part` and are official LDraw
parts that merely lack a LEGO element number. The real `Unofficial_*` header is
on 3 subparts under `vendor/ldraw/unofficial/`.

The flag already exists end to end -- computed at `lab/app.py:479`, in the cell
payload as `out_of_scope`, with a `shown.outOfScope` filter on the wall. You can
filter by it and cannot see it. The work is a badge beside the others in
`BadgeSwatch.tsx` / `Legend.tsx`.

### Dead ends already paid for -- both are written into the defect entries

**6589's separator refit: three guards measured over 1,500 parts, all dead.**
Radius ratio cannot separate it (sound refits shrink 0.830-0.856x against
6589's 0.800x). `dev`, the curve's displacement, looked decisive on 138 parts
and the gap filled in completely at 1,500 -- 0.242, 0.254, 0.274, 0.286, 0.318
straight through 6589's 0.271 and 0.290. Resulting sweep is worse: parts whose
refits are CORRECT sit at 271-273 deg where 6589 refits to 344.7. The evidence
says candidate selection, not a fourth scalar guard: `emms` and `bores` both
infer a counterbore from measured geometry, which CLAUDE.md calls wrong by
construction here. Rows in `out/refit-radius/rows.jsonl` (2h27m of keiei).

**The split-arc ring class is not what its entries said.** The circles are never
split -- each tests visible at EVERY sample (4524 314/314, 27448 216/216,
30152a 335/335), and it is the NEAR rim that draws whole while the far rim at
the same radius is cut correctly. What the LDView overlay shows instead is
arcs sitting on flat shading, offset inward from the reference's shading
boundary, with the nearest occluder's depth equal to the arc's own to within
0.005 against an eps of 0.039.

### Committed

The crash fix and its test (9e51486), the defect filings and notes (4ba1dc5),
and `scripts/refit-ink-ab.py` with the two 6589 tests (9d21eb2). The RED one is
`xfail(strict=True)`, so it goes red again the day the guard lands -- remove the
mark then.

`renders/**/*.svg` is gitignored, so the 11,691 decal drawings are local
artifacts -- they are not at risk from a sync and they exist nowhere else.

### Owed

`refit-ab-201` needs relaunching: it burned 1h08m of keiei writing nothing but
`FileNotFoundError` because the launch had no `--env PATH`, so `resvg` was
missing. Both nodes are free.

**Do not fill `translucent-naive`.** It heads `slot-coverage.py` at 20,597
missing and is the most expensive round available; Mike has said no to it.

## The bars asked for the fleet's time for work that did not exist, 2026-09-12

On `main`, committed. `untried` on the coverage chart was counting three
different things, and only one of them was work.

**Parts nothing will ever draw.** `not_applicable` already took `obsolete` for
this reason; the `|` categories -- LDraw's mark for a part nobody at LEGO made
-- and the degenerate list are the same class and now read the same way. That
was occt's ENTIRE untried count of 22. Each bar's denominator is now the
fleet's own scope, so naive reads `/ 20,597`, the number `slot-coverage.py`
prints.

**Drawings that were never indexed.** 31 silhouette-occt parts carried a
scored measurement, no `renders` row, and no file in any tree -- reported once
as "ran clean and drew nothing", which was wrong: re-rendered at the canonical
config, 29 of the 31 drew on the first attempt and 2 died `ProcessDied`. The
slot's untried count is 0.

**Why those 31 lost their drawings is NOT established.** Whether a pass ran
with `KEEP` pointing outside its own tree, or a tree was never indexed, nobody
knows, and nothing stops it happening again. The signature is the `answered`
column of `scripts/coverage-gap.py`: measured, not drawn, no error. Read it
before believing a slot's untried count, and re-render rather than reclassify
-- these parts are not faults.

**occt's gap is exhausted at this engine.** 773 errored parts, of which 187
had not met the current revision; a retry drew 3 and the other 184 died the
same way they had (182 `ProcessDied`, 2 `MemoryError`). Nothing in occt is
untried and nothing there is worth another round until the OCCT path changes.
`slot-coverage.py --only stale` names that class, and note it blooms to the
whole errored set the moment an engine bump moves the slot's newest revision:
it means "not asked at this revision", never "worth retrying".

**A watcher can file a tree's drawings under `silhouette-`.** Seen on three
launches: the first pass runs before the tree's `SOURCE` marker arrives from
the node, and the slot derives with an empty engine. Nothing has been ingested
in that window yet, because the drawings arrive after the marker -- a pass
that did land in it would file them under a slot no coverage number reads.

**`measurements` is keyed `(run_id, part_id, engine)` and not by `source`.** No
run writes two facets of one engine today, so nothing has been lost; one that
did would overwrite row for row in silence.

## The silhouette oracle read every translucent fill as a hole, 2026-09-12

On `main`, committed. `compare-silhouette-truth.py` masked the render as
`alpha > 128`; the `translucent-*` slots draw at `--opacity 0.5`, so a single
surface rasterizes to alpha **exactly 128** and fell outside the mask. Only
places where two surfaces overlap along the ray (0.5 over 0.5 -> 192) scored as
drawn, so a row measured the part's doubled-up interior and called the rest
omitted geometry. `ink_mask` now scales the midpoint by the opacity the render
was drawn at; `None` keeps `> 128` exactly, so no solid slot's row moves.

3005 goes from 551,225 missing px over 2 components to 0, 3001 from 460,911
over 6 to 0. Round parts were already near zero -- every ray through them
crosses two surfaces -- which is why looking at one never showed it.

**Every `translucent-occt` row in `corpus.db` is stale**: 15,864 measurements,
4,509 of them carrying missing components against `occt`'s 2.6% rate on the
same parts. They were not deleted, because another session is writing to the
database. The slot wants a re-measure before anyone reads its numbers or
ranks findings by them.

## Curved-top and carrier-face defects: 13 closed, 2026-09-12

On `main`, committed, unpushed (`ed133b0`, `460ddfb`). Another session shares
this working directory -- stage explicit paths, never `git add -A`.

Most of the two clusters were already fixed and nobody had looked. Eleven
curved-top parts and five printed round tiles were drawn at HEAD and laid over
the LDView reference (`scripts/overlay-reference.py`, new); eleven of the
sixteen defects were gone and are marked `fixed` with the sha of the drawing
that was judged. **The stored corpus renders are older than HEAD for 8 of the
11 curved parts**, so the wall still shows the old drawings -- the slot wants a
re-bake before the wall agrees with the defect list.

The one real bug found: a stroked contour ring narrower than its own stroke
draws as a tick mark, because the gate was area (0.5 px^2) and 5651's flank
slivers are 7 x 0.2 px. `geom2d.drop_thin` erodes by half the stroke width,
which `cli` now passes down for both the SVG and PNG contours. That cleared
5651's flank dashes, two ticks floating on 3626's blank face, and 3626cp7d's
floating black diamond.

### Still open in these clusters

`24434-extra-diagonal-under-closer-arch` (naive) carries the full measurement
in its own note: the extra curves are declared type-2 edges, no suppression of
condlines / rim arcs / silhouette generators / fitted arcs moves them, and at
their drawn samples they are genuinely frontmost -- the wall planes are FARTHER
along the ray, not nearer. What is wrong is which surface the edge is taken to
bound, and the next step is to identify the primitive behind each arc rather
than its depth. The probes that establish this are
`scripts/probe-drawn-classes.py`, `probe-segs-in-box.py` (its `--mark` writes an
SVG with one op in red) and `probe-occluder-field.py`.

Four shading defects stay open with their outline halves noted as fixed: 5846,
5847, 5849 and 79756.

### What the contour change was measured against

`scripts/thin-contour-drift.py` draws each part twice in one process, with
`drop_thin` disarmed for the `before` pass. Over an 18-part spread picked for
what could be lost whole -- a sticker, a bar, a 1x1 tile, thin plates -- 15 came
back pixel for pixel and 3 lost only ticks. **A wider random sample has not
run**: every fleet node already holds a running brick-icons job, and an hour of
it locally got nowhere. Worth a `--n 300` on the fleet when one frees up.

## Minifig head decals: the jaw skirt landed, 2026-09-11

On `main`, committed, unpushed. **Another session shares this working
directory and commits to `brick_icons/unwrap.py` too**, so unpushed commits
are not necessarily yours. Stage explicit paths, never `git add -A`.

A head's print does not stop where its r=13 wall does -- it runs onto the jaw
at one end and over the crown at the other, and `bind` had nothing to bind that
ink to, so `bind_groups` dropped it. `unwrap.Skirt` continues the wall carrier
over whatever it runs into at BOTH ends, and `unwrap.skirt` builds one by
reading the profile off the part's own latitude rings. Over the four drawn
heads, decoration triangles binding to nothing went from **359 to 0**.

**Read the part's orientation before naming an end.** 3626 is authored with +Y
as LDraw DOWN: the hollow stud is at y=-4..0 and the neck at y=21..24, so
`y > 17` is the jaw and `y < 4` is the crown. Calling the crown "below the
wall's bottom" is what hid `3626bp63`'s clipped forehead line for a round --
its ink was never on the jaw at all.

**Mike chose "extend the cylinder" over "recognize the dome", and the shipped
code is that**: `v` is the point's own height, exactly as before. The skirt
supplies only the RADIUS at a level, which both options needed -- see "what it
cost" below.

### Why it is a carrier and not a binding tweak

Everything the unwrap asks a carrier is `radius_at`: the bind test's target
radius, the arc-length scale `to_uv` gives u, and the radius `to_xyz` puts a
point back at. So continuing a surface is answering that one question past
level 1, and no other rule changes. `_radial_gap` now reads `level_top` off
the carrier instead of assuming 1.0, and `carrier_extent` sizes to it.

Three things were measured rather than assumed, each after the picture showed
them wrong:

**Read the latitude rings, not a fixed band grid.** Bands conflated
`3626bp39`'s last two rings -- 0.31 LDU apart, inside one 0.41-LDU band -- so
its profile stopped at r=9.91 instead of r=8 and the jaw's last course drew as
a separate slab under the beard. Clustering by level gap recovers r=8.0 at
y=21 exactly, which is what the declared torus says.

**Sample the profile from every triangle, not the color-16 ones.** A print
that COVERS the skirt leaves almost no body tessellation to read it from;
`3626bp39`'s beard wraps the whole jaw, and body-only sampling left 36 of its
58 dropped triangles still dropped.

**Build the skirts BEFORE anything binds.** Lazily, a skirt exists only once
its wall has been bound to, and by then a facet plane over the jaw's own
tessellation has claimed the ink sitting on it. That scattered 20 of
`3626bp39`'s beard triangles into shards. Fixing it also collapsed the whole
face onto ONE carrier -- `3626cp7e` went from 11 groups to 1, `3626bph6` from
5 to 1 -- so a head is one texture now rather than a mosaic.

### What it cost, and what is still owed

**The profile is sampled off tessellation, and that is the weak part.** The
jaw IS declared -- four `t04o6250` quarter-torus subfiles, ring radius 8 and a
5x4 elliptical tube, exact -- but `primitives.parse_primitive` matches only
`<num>-<den><family>` and has no torus case, so the declaration is gone before
geometry arrives. Teaching the loader that family is the durable fix and this
is not it. 622 part files reference a torus directly, so it would pay for
itself well beyond heads.

**The head family is measured; nothing has been redrawn.** `--survey '3626*'`
now runs against the shipped code, skirt disarmed in-process against HEAD. Over
401 head files carrying decoration: 385 get a skirt, the carrier count falls on
**278 and rises on none**, parts whose print lands on a single carrier go from
71 to 214, and parts drawing no decal at all go 20 to 18 -- two gained, **none
lost**. The collapse mostly turns several panels into one panel rather than
turning nothing into something. No decal store has been redrawn.

**Never assume a whole new batch is available for a narrow change.** Work out
which parts a fix actually moved and propose redrawing those. A blanket
`--force` rewrites every sha, churning every decal cell on the wall and staling
every `checked` stamp, including on parts the change could not have touched --
and reaching for it because identifying the set is more work is the thing to
avoid. `scripts/decal-axis-affected.py` is that predicate for the axis fix; the
canvas fix never got one, and **this change needs one too**.

This is not a ban on large batches, and this change is not narrow: 278 of 401
heads moved, and that is before anything outside the 3626 family has been
looked at. The size is a finding to state with its number, not a reason to skip
identifying the set.

`scripts/dome-projection-options.py` draws any head with the skirt off against
HEAD, disarming `unwrap.skirt` in-process rather than by stashing, since this
tree is shared. Two sheets are on the wall.

### Decisions made in conversation, not visible in the code

**`onto run --in <tree>` does NOT sync.** `--in` names a tree the node already
has. Without `onto sync <node>` first the job runs whatever the node last got,
and `onto warm` reports `fetched` while changing no working file -- it pulls
git objects only. This cost two fill jobs: they ran a day-stale engine and
were killed and relaunched. The node's `git log` lags independently, because
sync sends a base commit plus a patch and never moves `HEAD` -- compare file
hashes, not refs.

**The decal slot's "25s per part" was never real.** It is `FALLBACK_SECS`,
printed with a `~` because the slot writes no measurements and has no timing
of its own. Measured through the real store builder it is about 0.9s. Any cost
argument built on the 25s figure is wrong by a factor of thirty.

**`AXIS_UP_TOL = 0.05` is a threshold nobody measured.** It separates a
leaning carrier from one lying on its side. No part in the sample sat near the
margin, so nothing is known to depend on it.

**6 heads have no color-16 cylinder at all** -- `3626bp32` through `3626bp34`
and three more author every primitive in color 14, and `decal_groups` filters
body primitives to 16, so those have no curved carrier whatsoever. Separate
fault, not chased.

### In flight

`onto jobs` for the truth. Fills on studio and msb-uai, a `slot-naive` job on
keiei that belongs to the sibling session, and watchers under `pgrep -fl
ingest-watch`. Several `out/` trees are disposable: two `stale-0911-*` holding
renders drawn on the stale engine, `decal-superseded` holding the 499
upside-down originals, and `decal-redraw`. `out/decal-axis/` is worth keeping.

## Two silhouette-occt fills are running overnight, 2026-09-11 ~05:30

`80c86ab6` on studio (7,015 parts, 8 workers, deadline 11:24AM) and `a5ef3b55`
on keiei (1,700 parts, 4 workers, deadline 9:23AM). **Disjoint part lists** --
one slot, split, no part in both. An `ingest-watch.py` covers both trees every
300s, so the wall and the coverage numbers follow along without a fetch.

    out/slot-silhouette-occt-fill2    studio
    out/slot-silhouette-occt-keiei    keiei

Both draw at 1.4-2.5s a part. When they land silhouette-occt goes from 10,274
drawn to roughly 19,000 of 20,597.

**Neither job will empty its list, and they finish hours apart.** keiei runs
about 28 parts a minute and clears its 1,700 by ~06:40; studio runs about 11
and will reach roughly 4,000 of 7,015 by its 11:24 deadline. studio's share is
the low ids, which are slower per part (9-55s against keiei's 2-10s) -- the
split was by position in a sorted list, not by cost, and a cost-balanced split
would have been better. Whatever is left is simply still missing; re-cut from
the same query and run it again. **keiei sits idle from ~06:40**, so the
obvious next move is to hand it the far end of studio's remaining list -- the
two work from opposite ends and cannot collide.

**The batch was cut by hand, and that is the point.** `slot-coverage.py
--budget` sizes from the slot's mean seconds and orders never-tried first. Both
are wrong for a fill: the mean is over parts the slot has ALREADY drawn, and
the never-tried are overwhelmingly `c0X` composite assemblies. The first job
(`01f0b2f1`, killed) spent 19 minutes and 2h18m of CPU on 28 composites and
produced **2 drawings** -- roughly 15 core-minutes each to `ProcessDied`. The
list these two are running is instead every part whose latest silhouette-occt
measurement is clean, that has no render row, and whose id has no `c0` in it:
8,715 of them, and they draw ten times faster than the estimate rather than
forty times slower. The query is in this session's scrollback; it is four lines
against `measurements` and `renders`.

**`onto kill` leaves the workers running.** After killing `01f0b2f1` the tree
stayed locked and `onto run` returned 409 for four minutes; five orphaned
`compare-silhouette-truth.py` processes were still grinding composites,
reparented to init. `pkill -f "python.*census"` does NOT match them -- the
script is `compare-silhouette-truth.py`. Kill by that name.

**Neither job delivered until told to.** `--out` and `--to` are documented to
push as items finish and did not; `onto deliver --at items <id>` started it
both times, and keiei then pushed on its own while studio needed the nudge
again. Check `find out/<tree> -name '*.svg' | wc -l` against the job's own
progress line within the first minute, not at the end.

**A fresh tree is filed under the invalid source `silhouette-` until its
SOURCE marker arrives, and loses that pass silently.** `ingest-watch.py` calls
`db.census_source(tree, "")` before it knows the engine, and with no marker yet
the fallback yields `silhouette-`, which is not in `db.SOURCES` -- so
`record_render` raises on every file and `_take_renders` swallows it per part.
It self-healed for both of tonight's jobs (`census-batch.sh` writes the marker
on the node and it rides home with the first delivery; the 01:28 pass then took
+168 from keiei and +80 from fill2), so nothing was lost. A marker that arrives
late, or a job that never writes one, loses a whole pass with no error anywhere.
NOT FIXED -- deliberately left alone while two jobs were running against that
watcher unattended. Two candidate fixes: have the launcher write `SOURCE` at
tree creation rather than at first delivery, or make the watcher skip a pass
loudly when the resolved source is not in `db.SOURCES` instead of failing per
file.

**4,619 `translucent-occt` parts are drawn but unmeasured.** They came in
through `index-slot-renders.py`, which records drawings only, and no JSONL for
them exists in any `out/` tree. That is the cost of the slot route, not a gap
an ingest can close.

**Composites are owed a pass of their own.** 577 `c0X` parts are missing from
silhouette-occt and are not in either list. They need a longer cap, a different
approach, or a decision that occt will not draw them -- `ProcessDied` is the
OCCT segfault in `ShapeUpgrade_UnifySameDomain::IntUnifyFaces`, which a longer
cap never fixes.

## A batch map for the wall: designed, measured, not built

Mike's ask, 2026-09-10: "a really compact way of depicting which icons on a
stable map were rendered as part of a batch" -- so that a few batches can sit
side by side and you can see where they overlap. Nothing is implemented. What
follows is decided and measured; the mock-up scripts were in a session
scratchpad and are gone, but every number below is reproducible from
`corpus.db` in a few lines.

**The map is blocks pinned by id prefix, and that detail is the whole design.**
A part's cell must not move when LDraw grows, and plain id order fails hard:
of a 4,000-part sample still current in 2024+, every one sits before the last
2% of the order, so one new `3068bp42` shifts every cell after it.

The obvious repair does not work either. Blocks keyed by the thousand-block of
the id (`3xxx`, `76xxx`, `u9xxx`), laid out the natural way -- sorted inside
the block, capacity recomputed each time -- **moves 86.6% of cells when 250
parts arrive**. Two causes: a part inserted in sorted position shifts the rest
of its block (`3xxx` holds 3,897), and a block crossing a capacity boundary
shifts every later block.

Both are fixable, and then it is exact. **Freeze the block bases in a file and
append newcomers to the end of their own block** instead of sorting them in:
0 cells move at +250, +1,000 and +4,000 parts. At headroom 1.5 and grain 32
that is 45,600 cells for 24,591 parts, 54% of them a part, and a 403-line
file. Overflow is the one escape hatch -- 4 newcomers outgrow their block at
+250, 743 at +4,000 -- so there is a spill block at the end.

The alternative Mike weighed it against was a checked-in order of every part
id, position = line number, newcomers appended. Also 0 movement, and denser
(24,591 cells, all of them a part), but the file is 24,591 lines / 184 KB
against 403, and a newcomer lands at the far end of the map rather than among
its own id neighbours, so position stops meaning anything over time. **Blocks
won on both counts.** The empty cells cost nothing: on the wall's dark ground
an unused cell is just ground, and the gaps between sparse id ranges turn out
to be the map's only landmarks -- the checked-in-order map is a featureless
slab.

**One ink per panel, and nothing is mixed.** Overlaying slots as translucent
colour was tried at Mike's suggestion and abandoned at his word -- "this colour
scheme is too ugly". It was also measured, and the measurement is the reason
not to come back to it: stacking lights gives at most four distinguishable
sources, and only if the fourth sits away from the others' sums (RGB + violet
at 0.42 keeps a closest pair of dE 17; RGB + amber collapses to dE 6, because
amber IS red plus green). Worse, occt and white-occt between them cover most of
the corpus, so nearly every cell showed the same two-slot mixture and the map
came out a uniform khaki. Two polarities meant to fix that -- lighting only
what a slot drew that the others did not, and dimming by how much the slots
agree -- were both rendered at too high a gain, blew out to white and were
never actually judged.

What replaced it is small multiples: **one panel per run, one ink, the same map
every time**, plus a grey panel of how many runs reached each place. The eye
does the overlap by looking at the same spot in two panels, which is exactly
what a map that holds still is for. It reads immediately -- occt and white-occt
share a footprint, translucent-occt covers the top half and one band, and
silhouette-occt is thin and scattered.

**A cell is a bin of about 6 parts, lit by the fraction of them the run drew,
with a 0.4px blur.** One hard cell per part was, in Mike's words, "way too
harsh". Fraction-lighting is what makes it smooth and it carries more: a
half-covered stretch is a half-lit one.

`scripts/batch-map.py` is the prototype all of the above was measured on, and
it draws the real thing from `corpus.db`. **It recomputes the block bases on
every run**, which is right for one picture and wrong for comparing one drawn
today against one drawn next month -- the frozen-base file is the piece that is
designed and not built.

**Not decided: where it lives.** A panel on the stats dashboard, a mode on the
wall itself, or a script that writes a PNG for a report. Mike was asked and had
not answered.

## The ten dashboard and wall asks have all landed

Six from 2026-09-10 and four Mike added the evening of 09-11, all on `main`,
all unpushed. Nothing here is a to-do; the notes are the traps each one left.

The six: the horizontal bar (`aa61222`), posed/obsolete as membership
(`febdd5d`), the four Elsewhere legend rows (`5d54daf`), the runs list
(`1141a16`), the legend axes (`582d287`) and the "what will not draw"
backfill (`5b0b189`). The four: the failure-rate axis (`0fd76de`), the caret
(`e285e82`), the grouped headings (`7f6e2eb`) and coverage stability across
slots (`9f3511d`).

**The dashboard load is ~1,460 ms, from 1,597.** The runs list was 103 ms of
it and `measurements_latest_by_source` now covers the columns the latest-row
queries read back. `_phases` at 438 ms is the biggest section left, and
`_sum_paths` is 232 of it, over 19,980 split rows -- more than the JSON parse
at 96 and `_bands` and `normalize` together at 81. A ten-line
`time.perf_counter` profiler is the way to check it; it lives in a session
scratchpad and is worth rewriting rather than hunting.

**A run is not a revision, and this is the trap under anything time-shaped
here.** Run 1 landed rows from six builds at once, run 4 then landed two
older ones, and a rebuild restamps all 47 `runs.started` with the time it
read them back. So `tally.history` replays in run order and labels each step
with the revision it carried, while `tally.by_build` keeps the date axis and
is a rate, not a count. Do not merge them.

**The two tag vocabularies are parallel lists, pinned by a test each.**
`tags.TAG_AXES` and `paint.BADGE_AXES` carry the same four axes; the python
test checks them against `TAGS`, the TS one against `ALL_BADGES`. A tag added
to one and not the other passes both.

## Cones gp_Cone cannot hold are ruled now, and the corpus is stale for it

`5a2d856`, on `main` in the shared checkout, unpushed. **0 of 40,633 cones
drop, from 1,847 across 344 parts** — re-derive with
`scripts/measure-cone-drops.py` (108s) rather than trusting this line.

**Every occt slot is stale for the 344 parts.** A dropped cone was a hole in
the occluder, not a rough edge, so the parts that hold one drew wrong in every
facet. `scripts/cone-ruled-drift.py --affected` names them; `--control` is the
proof of blast radius, and over 40 cone-carrying parts this does not touch, 0
changed.

**Do not re-derive these four the hard way.** Each one costs a whole class and
each is a test in `tests/test_occt.py`:

- A sector is a TRIM of the full turn. ThruSections parameterizes a closed
  section by its own angle and renormalizes an arc to 0..1, and the angle is
  the parameter the normal is written in — build the arc directly and the limb
  cut lands in the wrong place. Every dropped cone in the library is partial.
- `con0` tapers to a point, and a zero-radius conic is not a wire: it fails the
  whole build with `BRep_API: command not done`. 693 cones.
- The ruled surface closes but is not FLAGGED periodic, so a sector straddling
  the seam dies in sewing as `Geom_BSplineCurve::Segment`. Two faces instead.
- `S_u x S_v` points out for one winding only, and a primitive's frame is
  left-handed as often as not. The sign comes from the normal leaning away
  from the ruling line, never from the face's orientation.

**What is not done.** `_axis_key` returns None for a BSpline, so a dome
authored as stacked oblique cones will not share one gradient the way a
stacked right-circular one does; no part is known to need it yet.
`tests/goldens/defects.toml` still has `35485` open — the ring draws clean now
and the row wants re-reading, but that file is Mike's and dirty, so it was left
alone.

## The dashboard says what a pass costs, slot by slot

`bc3b5fb`. Each slot's share of the seconds over the parts every slot drew, at
ONE build — at `1099.d500ca9+` over 1,587 parts: occt 1.000, white-occt 1.006,
silhouette-occt 0.854, translucent-occt 0.353, so four slots cost 3.2 times
one. **The revision is the load-bearing part**: silhouette-occt's
pre-instrumentation rows average 48.9s against 17.9s at the current build, and
taking a slot's whole history makes it the most expensive of the three rather
than the cheapest.

**`_latest_measurements` still groups by part and ENGINE**, and four occt
facets are all `occt` — so "Render seconds" and "Where the time goes" have been
reporting whichever facet ran last, per part. `measurements.source` is the
column they want. The new `cost` section reads it; those two do not.

## The white-occt refresh completed; its progress bar did not say so

`03bd6fb`. **The "stopped at 15,308 of 18,190" reading further down this file
was wrong, and that section is corrected.** All 18,190 parts were drawn.
onto's progress counter is fed by parsing each item's own stdout, so the lease
host counts only what it rendered itself while showing the job-wide
denominator: studio's 15,298 against 18,190 reads as 84% at completion, and
keiei's 7,720 never enter it. The union of both nodes' JSONLs is 18,190
exactly. The `exit 1` on both nodes is keiei's lease being refused mid-batch
once studio's queue drained, not a fault.

**keiei's half was never fetched, and would not have been for hours.**
`ingest-watch --until a,b` tests whether ANY named task is running, so the
closing `onto fetch --stream` for a finished task waits on the slowest task in
the list. white-occt ended 19:27; `store-restale-occt` is still going at 21:45.
Fetched by hand: 7,307 files, 173.6 MiB. All 18,182 drawn parts now carry a
white-occt score, and both bakes logged 0 UNREADABLE / 0 MISSING.

**4,828 parts (27%) were rendered twice.** studio's lease sweeper logged `took
back N items from a helper that stopped reporting` 80 times over 9.6h, roughly
half the job's 138h CPU. `leaseTTL` is 90s against a 30s heartbeat
(`~/src/onto/lease.go:27-33`). Why keiei's heartbeats missed that window is NOT
established — the heartbeat is its own goroutine, but `exchange` takes a mutex
shared with item requests, and keiei logged no failure at all. Worth settling
before the next two-node job.

**8 of the 134 stale parts were never attempted**: batches `12891p01` (stopped
5/12) and `32201` (11/12), cut off when keiei lost the lease and the job ended
before `census-batch.sh` could run a resume pass. All 8 already hold a
white-occt drawing and render fine under occt.

## The ldview slot is gone

`03bd6fb`. Wrong projection: LDView renders perspective and
`-AllowPrimitiveSubstitution` redraws a `4-4cyli` at whatever curve quality it
likes, so the slot never held what the corpus compares against. The
browser-rendered `reference` slot replaced it and covers all 20,597 parts.
Dropped from `SOURCES` and `_CANONICAL`, with 24,591 renders rows, 3,896
attempts rows and 1.1 GB under `renders/ldview`. Snapshot taken before the
delete: `out/snapshots/corpus-20260910-2127-fcf1e0b.db`.

**LDView the binary stays.** `brick_icons/lab/reference.py` shells out to it
per orbit frame for the lab's interactive reference pane, so `config.ldview`,
`vendor/LDView.app`, `scripts/setup-ldview.sh` and the `--ldview` CLI flag are
all still live. Only the stored slot went.

`engine_for` and `familyOf` needed no change — ldview matched the bare-name
rule rather than being special-cased. Comments and fixtures that used it as the
stand-in for "a raster slot" now name `reference`, which is also WebP.

**One golden defect went with it**, `4521703u-far-half-of-polys-are`, filed
`engines = ["ldview"]`. That deletion is uncommitted inside
`tests/goldens/defects.toml` — Mike's file, never to be staged — so it rides
along whenever he commits it.

## The translucent-occt gap is being filled — in flight

Two jobs with disjoint lists, both delivering: `slot-translucent-occt` (studio,
5,690 parts) and `slot-translucent-occt-r2` (keiei, 8,703). Together they are
all 14,393 the slot was missing. The split was made by subtracting studio's
`batches.txt` from a full `slot-coverage.py --budget 99` list — **the in-flight
parts are not in the database yet, so a second survey would have handed keiei
the same parts studio was already drawing.**

One watcher covers both trees, `ingest-watch.py out/slot-translucent-occt
out/slot-translucent-occt-r2 --every 300`, logging to
`out/ingest-watch-translucent.log`. **Both trees file under the same slot, so
two watchers would race two `bake-thumbs` runs onto the same sheets.**

Slot went 6,204 → 10,353 between 20:55 and 21:45.

**This is a gap fill, not the restale refresh.** The 4,649 stale
translucent-occt renders in the table below are a different job, still queued.

Trap: the watcher's first pass on the r2 tree ran before the job's `SOURCE`
marker had been delivered and derived the slot as `silhouette-`. It wrote 0
rows and read `translucent-occt` correctly on the next pass, but a watcher
started in the same breath as its job can win that race.

## Open, asked for and not started

**A drawn part that later failed is filed under the failure, not the drawing.**
`coverage_of` is documented "worst news first", so 1,053 silhouette-occt parts
and 128 white-occt ones have drawings on the wall while the bar says they do
not. Flipping the precedence would hide live regressions, so it is a decision
rather than a bug: does the bar answer "how far did this slot get" or "what is
the latest news"? Nobody has been asked.

**The cost panel compares slots over different part sets.** Each slot's ratio
is over the parts it shares with the base, and those sets differ by four times
between slots -- silhouette-naive over easy parts is not on equal footing with
occt over 19,940. The proof it matters is in the slot itself: silhouette-naive
read 0.98 or 0.66 purely on which parts a revision drew. Standardizing each
slot to the base's own weight distribution is the fix, and the binned
estimator in `scripts/cost-revision-drift.py` is NOT good enough to ship --
it reads occt at 0.68x where the paired test says 1.00x, because a fill
round's stragglers sit low inside every bin.

**`scripts/run-slot.sh` is untracked** while the `render-corpus-batch` skill
tells you to launch through it, and two commits describe its behavior as
though it were in. A fresh clone cannot run a fill round.

**The lightbox's interactive preview draws a different projection from the
thumbnails beside it.** Mike asked for it to render like any other thumbnail,
including starting pose and camera. It cannot while it is LDView-driven —
`lab/src/shot/shot.ts` says it outright: "LDView cannot render orthographic at
all." Matching means moving the pane onto the same three.js path
`scripts/shot-sink.py` uses for the `reference` slot. Not scoped, not started.

**Render cost wants reporting as a bucket distribution, not a median.**
Measured over 2,670 parts of the translucent fill: the fixed ~1-2s of setup
compresses everything, so nothing lands under 1s whole-part — but cut
`render/geometry/import` and 31.6% of parts fall under 0.5s. The tail barely
moves (27 parts over 64s whole-part, 22 engine-only), so the slow parts are
slow inside the engine, not in setup. `scripts/census-plot-duration-hist.py`
already exists and is where this belongs rather than a new file. The table
itself exists only in conversation.

## A gradient band now ends on its own sample, and the in-flight fill predates it

`069c08b`. **Read this before ingesting anything the three running jobs bring
home: they were launched at 09:50 against the engine as it was before this
commit, so every render they deliver is already a revision behind.** Whether to
stop and relaunch them or take a corpus one commit old is unresolved — 12.5
core-hours were already spent when the commit landed.

**A gradient's end stops were the outermost BAND's average**, which is the tone
an eighth of the way in. Where two spans of one surface abut, each side clamped
to a different value and the seam stepped: `5846` runs a corner into a barrel
and the step was five levels. `_band_edge` now reads that end's own sample,
except where the band turns back on itself — 44300's chamfer interleaves two
normal families along the axis, and its outermost sample is one of the two
tones the averaging exists to merge.

**A plane a curved wall runs tangentially into joins the wall's fill.**
`_absorb_tangent_planes` puts it in the wall's group, so fill_ops unions them
into one element under one gradient; the plane lies past the end of the wall's
axis, where SVG pads with the last stop. `5849`'s foot was a separate patch
along the bottom of the barrel.

**`5846`'s three curved faces cannot be made one element, and do not need to
be.** They are not sewn to each other at all — the part leaves 153 edges
unpaired and has no curved/curved junction — and merging them by geometric
tangency was built and thrown away: one element carries one gradient, and
barrel/corner/barrel is not one gradient. A pooled linear ramp banded the
barrel; a pooled radial one made the corner a blob, and is on the wall beside
what landed. The seam they were meant to close is closed by the end stop
instead.

**22 of the 23 shaded goldens moved on naive and are refrozen.** Measured with
the new end stop disarmed in the same tree: 3001 224 px of 325,500, 3005 204,
4740p03 1,340, 3960 1,665, 3673 5,162 — the largest 1.6%, all of it tone at the
ends of a ramp, no shape moved.

`5841`-`5854` are redrawn, measured, ingested and baked in `occt`,
`white-occt` and `silhouette-occt` at this commit.

## The four occt slots are being redrawn against the 2026-09-10 fixes — in flight

**occt is still drawing; white-occt COMPLETED; silhouette-occt is still never
started.** As of 21:45: `store-restale-occt` is running on msb-uai.
`store-restale-white-occt` drew all 18,190 parts — the "stopped at 15,308"
reading this section used to carry was the lease host's own counter, not the
job's, and is corrected in the top section of this file. The stale set is
every occt-family render drawn before `7307236` (2026-09-10 01:26), the last of
the four fixes that move a stroke — the two shading-sign fixes, the tangent-wall
ramp and the arc-chord rule. Lists are in `store-queue/stale-0910/`, one per slot
plus its `-batches.txt`, and the nodes hold a copy under
`out/store-restale-<slot>/batches.txt`.

| slot | stale | fresh | job |
|---|---|---|---|
| occt | 18,003 | 987 | `store-restale-occt`, msb-uai, running |
| white-occt | 18,190 | 1,563 | `store-restale-white-occt`, complete; 134 stale |
| silhouette-occt | 8,779 | 1,567 | queued |
| translucent-occt | 4,649 | 1,564 | queued |

Fresh means the crack refresh of 07:30 or the 11-part arch redraw; those 11 are
in the lists anyway, because a rebuild resolves a part drawn by two trees to
whichever tree sorts last and `restale-arch-occt` loses to `slot-occt`.

**The tree names start with `store-` for that reason.** `db.rebuild` indexes
`renders/` first, then every tree under `out/` in sorted order, and the last
writer wins — so a refresh named `restale-*` would be overwritten by the
pre-fix `slot-*` trees it exists to replace.

**Ingest is `ingest-watch.py --overwrite`, running as its own onto job.**

    onto run --detach --timeout 6h --dir "$PWD" --task ingest-restale \
      --env PATH=/Users/mike/.local/bin:/opt/homebrew/bin:/usr/bin:/bin \
      orochi -- .venv/bin/python scripts/ingest-watch.py \
        out/store-restale-occt out/store-restale-white-occt \
        --overwrite --every 1800 --until store-restale-occt,store-restale-white-occt

`--overwrite` is what makes an ingest of a REFRESH possible at all: every part
here already holds a row in its slot, and the default pass skips exactly those,
so it would index nothing and report success. `--until` names the tasks it is
ingesting — while onto lists any of them the watch stays up, and on the pass
after they stop it runs `onto fetch --stream` for each and closes. An
unreachable node reads as unknown, never as finished.

It runs on orochi because `corpus.db` and the wall are here, and an in-place
job takes no exclusive lock: a second `--dir "$PWD"` job runs beside it.
Orochi's agent caps a job at 6h, and `onto extend` is not re-checked against
that ceiling — extended to 6:48AM, past the render deadline.

First pass, for what it looks like when it is right: `+0 drawn, 3813 redrawn,
+3815 scored, 18979 in the slot`. The slot total does not move, because a
refresh replaces rows rather than adding them.

### Two fleet faults this launch hit

**msb-uai's agent was dead and needed `launchctl kickstart -k
gui/$(id -u)/dev.onto.agent` over ssh.** `onto status` said `offline
connection refused` while ssh worked.

**Nothing can use msb-uai as a job's queue host.** keiei and studio both answer
`no route to host` on its port, so `--with` silently skips them and the job runs
one node wide; onto's own message points at Local Network permission on that
node. Give a shared queue to studio and let msb-uai help, or run it a node at a
time.

**The library differed on all three nodes and now does not.** studio lacked
`Unofficial/parts/s/2374bs01.dat`, msb-uai that and both `5241s0*.dat`; the
files are untracked (vendor is gitignored), so no sync would have carried them.
Pushed by hand, hashes now match this checkout. `scripts/ldraw-hash.py` needs
more than 4 minutes on a node, and its answer is a resolve count, not a hash —
compare `find vendor/ldraw -name '*.dat' | LC_ALL=C sort` between nodes instead,
and use `LC_ALL=C comm`, or the collation mismatch reports the whole library as
different.

### Where to pick this up

On `main` in the shared checkout, seven commits unpushed (`1f654f2..6c28aff`).
`tests/goldens/defects.toml` is Mike's and stays dirty; never stage it.

1. **white-occt is done; 134 parts keep last round's drawing.** 126 failed
   (115 TimeoutError, 10 GEOSException, 1 ProcessDied) and 8 were never
   attempted. Fold them into the next round rather than relaunching the task.
2. **`silhouette-occt` (8,779) and `translucent-occt` (4,649) were never
   launched.** Their lists are already on all three nodes at
   `out/store-restale-<slot>/batches.txt`.
3. **146 parts entered scope with `78d6d27` and have no render in any slot** --
   the `_`-prefixed figures. Cheap to fold into whichever batch goes next.
4. **Everything in flight predates `069c08b`**, the gradient-band fix at the top
   of this file. Whether to accept a corpus one commit behind or redraw is
   still Mike's call and nobody has taken it.

**A named-color palette for `--debug-colors` was built and reverted, and the
reason is worth not rediscovering.** Anchors declared as (hue, lightness) with
the hex derived at maximum chroma, plus LDraw's own solids read from LDConfig,
picked under a hue floor normalized to a share of an even 360/n. It is a better
palette for a person choosing from it and a worse one for this: named pools cap
around 32 colors, and 2947bc01 draws 49 elements, so 17 of them wore a color
another element already had. Measured against the packed set on five parts --
the named set wins under ~32 elements and loses past it. The write-up, the
patch and the generator are deleted; this paragraph is the whole record.

## Two ways an exact surface got its shading wrong, and the slot that is still stale

Both landed: `_curved_frame`'s sign (inside `3714533`, see below) and `909140c`.
The occt store slot for `5841`-`5854` is still on the 2026-09-09 16:55 render
and now lags four fixes.

### An analytic wall's normal comes from how it was built

`occt_faces` builds every cylinder, cone and elliptic wall FORWARD, so its
normal points out of the part, and `BRepBuilderAPI_Sewing` reverses whatever it
needs to make a shell consistent. On a cracked LDraw part that is no statement
about which side the material is on: `5846` sews 12 analytic cylinders, all 12
FORWARD as built, and 7 come back REVERSED. `_curved_frame` read that flag,
pointed those normals into the brick, and every gradient sample fell below the
ramp -- `5846`'s curved corner drew as a near-black window with hard vertical
edges beside a lit sphere octant. `_plane_face` had already refused the same
statement, in its own words, for the same reason.

The occluders never read it (`_face_occluder` takes the surface, not the face),
so only the shading ramp and the near/far span labelling move. 44 of 117
sampled parts move; checked against LDView -- not against naive, which carries
its own version of several of these -- `5846`, `24607`, `26913` and `11377` all
move toward it.

**A `Primitive` still does not carry its own BFC inversion.** `hlr.flatten`
computes `base_invert ^ invert_next ^ m_reflect` and drops it on the
substitution branch, so an INVERTNEXT'd cylinder is drawn outward like any
other. Measured: 7.6% of substituted primitives sit under an odd INVERTNEXT
parity (20 of 263 over seven parts). Keying the sign on the declared inversion
was tried and abandoned -- `4740` has 3 of its 4 (axis, radius) keys carrying
BOTH senses, because LDraw draws a thin shell as the same primitive referenced
twice, once inverted. Any fix here has to key on something other than the
surface.

### A plane a curved wall runs tangentially into

`909140c`. A tangent junction is not a crease, `analytic_creases` correctly
draws no stroke across it, and then nothing hides a tone step: `Flat3Style`
hands a plane one of three palette constants, which has no relation to the
Lambert ramp beside it. `5841`'s `1-4cylo` is centred at y=20 r=20, stands
vertical exactly at y=20, and the flat wall carrying the last 4 LDU to the base
read 133 against the ramp's 149 -- a band along the foot of every curved top.
Such a plane now takes `style.ramp(nv)`.

`tangent_wall_planes` is the crease test read from the other side, on the same
ancestor map. The population separates the way that docstring promises:
plane/curved junction angles over `5841`, `5842`, `5847` and `5854` are 0-4
degrees or 90 with nothing between, and `3001` has none of the first kind.

**The 5 levels of step are gone**, closed by `069c08b` from both sides — see the
top of this file.

### What is owed

**`5841`-`5854` are re-rendered** — see the top of this file.

**Watch the index on this checkout.** Two commits tonight swept hunks that were
not theirs -- `d4c2378` took two test helpers, `3714533` took the whole
`_curved_frame` change and its tests, so that commit's subject describes none
of what it carries. `git commit --only <path>` takes the working-tree state of
that path; only `git apply --cached` scopes by hunk.

## 5845's lens: a majority chord test was not enough

`7307236`. `arc_regions`' chord test now requires EVERY sample to land on the
silhouette, not most of them. 5845's outer roll has a far rim whose chord runs
along the silhouette for two thirds of its length and leaves it for the rest;
a majority test kept it, and the sliver it grew down the inside of the arch was
`5843`'s wedge again, narrower. LDView draws that surface solid, and so do both
engines now.

Nothing scores between -- over the arches and the golden corpus a legitimate
bulge lands 9 of 9 samples, the two hollows 6 and 2. Every golden part stays
byte-identical on naive. On occt the same rule also fills `38583`'s curved
cutout and `11090`'s jaw, both toward LDView.

**Judge this class against LDView, not against naive.** naive carries the same
stray chord and the same lens, so an A/B between the engines agrees on the
defect. `scripts/render-references.py <part> --out <dir> --engine occt` is the
oracle.

## The arch wedge: `arc_regions` grew a silhouette by a hollow

Fixed in `6433554`. `geom2d.arc_regions` unions every drawn arc's circular
segment into whatever the caller is about to grow -- contour, stroke clip,
`fill_ops`' `base`. Right for a fitted round bowing past its chords, wrong for
the rim of a concave surface: an arch's inner roll closes its chord across the
mouth, so the mouth filled and the chord drew as a contour.

`76aeed5` only made it visible, by drawing rims nothing drew before. **naive
has the same stray chord on 5843, 5845 and 5850 without it** -- the "naive has
extra chord" half of the 5843 and 5845 defect rows.

**The chord separates bulge from hollow; the segment's own area does not.**
Area was tried first and fails a case `tests/test_trace.py` already pins: a
fill polygon that follows the chord exactly leaves a real bulge 0% inside. A
bulge sits on a boundary the silhouette already has, so its chord runs along
that boundary. Measured on 5850, segment-inside-silhouette runs 99.9-100% for
every real bulge and 0.9% for the arch rim -- which looks decisive and is not,
because 5845's far curved-top rim measures 88.1% and is legitimate.

All 23 golden parts are byte-identical on naive. The only parts naive moves on
are those three arches, and it moves toward losing the chord.

## The formed-sticker over-wrap: unwrap models a sheared carrier as a circle

**The bare slope this entry describes is fixed, by a different mechanism.**
The `unwrap.py` and `shade.py` edits it calls orphaned were a live session's
and landed as `d4c2378`: a formed sticker stands ~0.29 LDU proud of the wall
it binds to, and rebuilding it flush dropped it under its own uncolored
geometry in the sew. Armed against disarmed, that commit moves 14 chunky
components on `15068dx0` and 4 on `24309dy0` -- both parts now draw their
print. What follows is a **separate** claim about reconstruction ACCURACY,
and it still needs a symptom of its own before anyone acts on it.

`unwrap._circle_frame` models every curved carrier as RIGHT-CIRCULAR: one
scalar radius `|R[:,0]|`, and `e2 = e1 x axis` to force the basis orthogonal.
`_local`, three lines below it and used by `bind` and `_radial_gap`, goes
through `inv(R)` and is exact under shear -- its docstring says so. Where the
two disagree `bind` still accepts the carrier, and `to_uv` -> `to_xyz` puts the
decal back somewhere else.

`occt.frame` already handles this case: it diagonalizes an in-plane shear into
an ellipse (`ru`, `rv`, phase) and `is_round` decides cylinder against
`elliptic_wall`. So the body draws as an elliptic wall while its decoration is
unwrapped on a circle.

Verified here on `15068dx0`: its carrier is a `cyli` of `|R[:,0]|` 49.39 whose
two cross-section columns meet at 108.17 degrees -- an 18.17 degree in-plane
shear -- and the part's own vertices around it sit 31.99 to 49.39 LDU from the
axis, which one scalar radius cannot describe.

Measured by `brick-icons-88`, not re-derived here: u and v round-trip exactly
and the reconstruction is what moves, mean 5.75 LDU and max 8.76, which throws
the top edge 7.2 px up-slope and leaves the lower two-thirds of the slope bare.
115 of the 301 parts using a `(Formed)` sticker carry a cylinder or cone
sheared past 1 degree; `11477`, `15068` and `93273` all share the same 18.17.
Seven round-tripped: 18.17 degrees gives 8.76 / 8.52 / 8.52 LDU against
0.22 / 0.12 / 0.96 at 0 degrees. **`24309dy0` is the disproof of shear as the
only mechanism** -- 0 degrees on the carrier that produced its worst error and
still 8.20 LDU.

## Baton, 2026-09-10: the pose slots are drawn, and a print no longer wears its mould's history

On `main` in the shared checkout, unpushed. Other sessions are committing
here — `brick_icons/occt.py`, `primitives.py`, `shade.py`, `unwrap.py` and
`lab/src/corpus/Lightbox.*` are theirs. Stage explicit paths.

### What the pose work still owes

`occt` and `white-occt` are both 382 of the 394 declaring parts, ingested and
baked. The other slots those parts appear in are still drawn under the wrong
camera: **silhouette-occt 40, translucent-occt 34**, and 54 across the naive
facets. Each is the same launch as `slot-white-occt-pose` with that slot's
`SOURCE` and `EXTRA` — read them off the slot's last job rather than guessing,
`onto run <node> -- cat` on the job's `meta.json`.

**Three slots cannot be fixed this way, and `decal` is one of them.** An
earlier entry here counted decal among the 269 owed; it is not owed anything.
`cli.process_one` computes the pose and then calls `decal_one` without it,
returning before the engines, because a decal sheet is the decoration unwrapped
in surface space and has no viewpoint to turn. Ten of the 269, all declaring a
pose, re-rendered byte-identical under `--force` at HEAD. `ldview` and
`reference` hold all 394 and are drawn by LDView and a browser, which never
read `declared_pose` at all.

**And `census-batch.sh` could not have drawn the decal slot regardless.**
`slot-coverage.py` derives `EXTRA='--decal'` for it, but
`compare-silhouette-truth.py` has no `--decal` flag — the launch the paragraph
above prescribes would have failed argparse on every item.

**12 parts are past 600s and look unbounded**, in
`out/pose-rerender-missing.txt`: `4110c03`, `4110c04`, `4110c07`, `4110c08`,
`4707bc01`, `4707bc02`, `4707c05`, `70027`, `70028`, `70067`, `70160`,
`70286`. All composites. Eight of the twelve died "inside a C call" — one
uninterruptible OCCT call, which only the fork's process-group kill stops.
Raising the cap again is not the move; `4110c06` and `93085p03d01` were the
only two the 240s→600s raise recovered.

**A watchdog kill must sit above the render cap, or it pre-empts it.** The run
that lost 13 parts passed `--timeout 300` with `HARD` at its 240 default. At
600/900 the cap did the stopping and every failure came back as a retryable
`TimeoutError` row instead of a permanent write-off. **The census-batch.sh
change that stops conflating the two is still unlanded** — Mike answered the
cap question, not that one.

### Pending, and not to be started without Mike

The wall's renderer verdict (weasel beats canvas2d at every rung; badges, the
kind strip and captions have never reached that renderer).

### Traps this session paid for

**`doneItems` unions the item ledger by TASK NAME, not by output directory.**
A relaunch into a fresh `--out` inherits the old run's ledger, and a batch
string it recognizes is skipped in silence — no stdout, no stderr, no
`items.jsonl` row, and the job exits 0. That is how 24 parts sat unrendered
through the run that existed to render them. Launch a re-run under a NEW task
name.

**Delivery has an owner half and a node half, and only the owner half is
fixed.** orochi's agent took notices for four hours and acted on none;
restarting it fixed that, and a replayed notice now collects. The node's ring
sweep is still starved — studio's nine-hour job never rang once — so
`--out`/`--to` will not stream per item. Compare `onto returns` against the
log's render count, and expect to run `onto fetch --stream`.

**A part's numbers are only its own on some routes.** `cells.sets_for` and
`cells.years_for` are the gates; read `part_years` through them or the two
views disagree about the same part. Three printed parts still badge `popular`
— `10238`, `3069bpw2`, `98138p07` — off their own `!KEYWORDS` number rather
than a prototype's, so they are not the same fault.

### Left running

A vite dev server on **5188** (mine, kill it) and the lab API on 8792, which I
restarted at 00:24 — it is shared, and it had to reload to serve the gated
numbers.

## Baton, 2026-09-10: occt draws the rims a substituted `cylo` swallowed

On `main` in the shared checkout, committed as `76aeed5`, unpushed. Several
sessions have this directory open -- one is on 5846's dark curved corner
(`_curved_frame` orientation) and one on the formed-sticker standoff; stage
with `git apply --cached` on your own hunks.

**The finding is in `OCCT-MIGRATION.md`, "Declared geometry the substitution
swallows".** Read that, not this. One line of it: `hlr.flatten` substitutes
`1-4cylo` as a bare `Cylinder` and never reads the file, so the two `1-4edge`
rings it declares are lost, and occt -- which draws only what a locus declares
-- had nothing to pick either rim by.

### What is left over

**The defect rows this closes are not marked.** `tests/goldens/defects.toml`
carries a peer's uncommitted edits, so touching it would sweep their hunks.
These are the open rows the fix answers, checked by eye against the render:
`7904` (missing edge arc), `98138pt1` (missing contour arc), `5841` (missing
outline contour), `5843` and `5845` (occt missing arc), `7610` (missing lots of
outlines). `5846` and `5849` are byte-identical across the fix and stay open on
their own causes.

**Every occt render slot is stale for the parts that own a `cylo`** -- 11,523
of 24,591 part files. The corpus wall is drawing the old geometry until those
are re-rendered.

**`cull_orphan_runs` is still deleting real geometry on occt**, just less of
it. `30124b` and `33089` are byte-identical across this fix and still lose the
edges `OCCT-MIGRATION.md` records, so the cause there is not the missing rims.
What the fix does settle is that a *missing edge upstream* is one way to feed
that cull: the rims are what anchor the runs around them, so `5845` went from
losing 12 of 16 ops to losing none. Look for the next upstream loss before
tuning the cull.

## Baton, 2026-09-09 night: the pose slot is ingested, and delivery was broken on this Mac

On `main` in the shared checkout, nothing pushed. `brick-icons-ca` commits to
this same tree and is running `slot-occt-r2` on studio with an
`ingest-watch.py` beside it; stage explicit paths, never `git add -A`.

### The pose re-render is in the database and on the wall

`out/slot-occt-pose2` ingested: 356 drawings and 370 measurements, under
census run 24, keyed the way `ingest-watch.py` keys its own so a rebuild stays
a no-op. The occt slot went 18,057 to 18,264 rows and re-baked exactly those
356 sheets, no UNREADABLE and no MISSING. A labeled before/after of four parts
is on the corpus wall.

**`ingest-watch.py` cannot do this ingest.** It skips a part already in the
slot, and every part here was drawn once already under the wrong camera, so a
pass over that tree indexes nothing and reports success. The overwrite went
through `db.record_render` directly, which is INSERT OR REPLACE on
(part_id, source, config_key) — and the config key does not include the
camera, so the posed drawing replaces the unposed row rather than sitting
beside it.

**38 parts are still owed, not 24** — `out/pose-rerender-missing.txt` now
holds all of them. 24 are the `2362*` and `3678*` batches that never wrote a
JSONL. The other 14 were **buried** — `batch.py`'s word for a part that took
its interpreter down with it, named in the `.inflight` marker and written back
as a row with `error: ProcessDied` so a resume cannot loop on it forever —
`4110c03`, `4110c04`,
`4110c06`, `4110c07`, `4110c08`, `4707bc01`, `4707bc02`, `4707c05`, `70027`,
`70028`, `70067`, `70160`, `70286`, `93085p03d01`. The entry below named four
of those; the log records fourteen.

**13 of those 14 are watchdog kills, and this run is the reproduction.** The
watchdog is `HARD` in `census-batch.sh`, 240s by default, and it is not the
render cap — `--timeout` is, per part, in a forked child. `HARD` is for the
pass itself wedging, and it SIGKILLs the interpreter working that batch. It
killed these at 241s to 254s, each named in the job's **stderr** — `4110c03` 253s, `70027` 254s,
`93085p03d01` 244s, and ten more at 241-242s — with one resume pass per kill.
The entry below reads it the other way ("not the watchdog") off the stdout
render times, and stdout cannot show a kill: it lists what finished, and the
slowest of those was 192.1s. Only `4110c04` is a genuine fault, dying on
signal 10 at 37.7s.

They are all composites and assemblies — `4110c0*`, `4707bc*`, `70027`/`70028`
/`70067`/`70160`/`70286` — so the tail past 240s is one family, not scattered
bad luck.

**The database is honest about them; the resume logic is not.** They carry a
run-24 measurement with `error = 'ProcessDied'` and no pixels, and
`slot-coverage.py` gates on `error IS NULL`, so they count as owed rather than
drawn. What loses them is that a burial is deliberate and permanent by design —
`batch.py` buries a part so a resume cannot loop forever on one that segfaults,
and `census-batch.sh`'s own comment says a re-run "steps over it". That is the
right guard for a part that kills interpreters and the wrong one for a part
that merely wanted more than 240 seconds, and the watchdog fires both. So
raising `HARD` alone brings none of these back: the run that killed them has
already written them off. They come back only
by being named in a list, which is what `out/pose-rerender-missing.txt` is
for.

**Do not bake occt while ca's watcher is baking it.** It sleeps its 300
seconds after each pass and bake, so the passes drift later rather than
landing on a clock — read `out/ingest-watch.log` for the last `baked occt`
line and start within the five minutes after it. A bake of the slot takes
about 100 seconds, and two of them race on the same `sheet-*.png`.

### Why the streaming delivered nothing, and what is fixed

Delivery is two steps: the node rings the owner, then the owner's agent pulls.
Both halves were broken, and neither logs a word when it fails.

**The owner ignored every notice.** From 17:55 to 21:54 orochi's agent
accepted delivery notices and did nothing with them — no archived logs, no
fetch, and `~/Library/Logs/onto/agent.log` not written since its startup
banner. Proved by replaying the pose job's own notice from msb-uai: the old
process took it and left no trace; a fresh process built from the same source
archived the logs and pulled all 745 files within a minute. Its goroutine dump
shows `deliverLoop` parked in its select with nothing to do, so the queue
looked empty to a loop that was healthy. Cause unknown, symptom certain.

I SIGQUIT'd it. The dump is at the end of `~/Library/Logs/onto/agent.err.log`,
launchd restarted the agent, and its build moved `42e6d3d` to `de9a40d` (the
binary already on disk). Replaying a notice against the restarted agent
collects correctly, so the owner half works now.

**The node barely rings.** msb-uai rang the pose job exactly once, 18 seconds
after the job's final status write — never during the 20 minutes of items,
though `pool.finishedItem` touches `news` at every item boundary. studio's
`slot-occt-r2` has had `news` since 13:09 and has no `rung` file at all after
nine hours. Both nodes accept a hand-made ring right now, so this is the
agent's own reap sweep not firing, not the transport. Unfixed, and it means
`--out`/`--to` will not stream per item however healthy the owner is.

**So keep checking `onto returns` against the log's render count before
trusting a slot to have arrived**, and expect to run `onto fetch --stream`.

To reproduce a ring: copy `~/src/onto` somewhere, add a test that calls
`ringOwner(priv, pub)` with the node's `~/.config/onto/agent/id_ed25519` and a
`replyTo` naming the owner's `orochi.local:7423` and its agent pubkey, and
`go test` it on the node. A 404 marks the job rung forever; anything else
leaves the news standing.

## Baton, 2026-09-09 night: weasel's fix flips the wall verdict, and the camera turns 394 parts

On `main` in the shared checkout, nothing pushed. **`brick-icons-ca` commits to
this same tree** and holds a fix on `build_shape` for Mike's call — do not land
a guard there. Its uncommitted work is `lab/src/corpus/Lightbox.*` and
`tests/goldens/defects.toml`. Stage explicit paths, never `git add -A`.

### In flight right now

`onto` job `79ecf756`, task `slot-occt-pose`, on msb-uai: the 394 declaring
parts re-rendered under their turn, into `out/slot-occt-pose2` with
`SOURCE=occt` so they overwrite those parts' occt rows. Deadline 1:09AM.

**Fetched and verified; ingest is the only step left.** 370 of 394 parts are
in `out/slot-occt-pose2` as 31 JSONLs, with 356 drawings under
`renders/occt/` and a `SOURCE` of `occt`, so `ingest-renders` will overwrite
those parts' occt rows. Every row is clean — none has `missing_px` over 500,
which is what a posed render measured against a posed oracle should look
like.

**The fetch was necessary and nothing arrived without it.** `--out` and
`--to` promise delivery "as items finish" and this job delivered nothing in
334 renders; `onto deliver -at items` did not start it either. One
`onto fetch --stream slot-occt-pose` brought all 744 files. **Compare
`onto returns` against the log's render count before trusting any slot to
have arrived** — that check is what caught this, and it holds regardless of
why the streaming failed, which is unresolved and is onto's business rather
than ours.

**Every one of the 370 rows carries `build` `1099.d500ca9+`,** which is the
node's stale HEAD, not the code that drew them. This is the build-stamp trap
above, confirmed on our own data: the renders are current and the stamp
says otherwise.

**24 parts are still owed, listed in `out/pose-rerender-missing.txt`.** Four
are the burials below; the other twenty are two batches that never wrote a
JSONL — every `2362*` and every `3678*` in the declaring set. Re-run that
file into a fresh directory.

**Four of the 394 were buried as `ProcessDied` and will be silently absent
from the slot:** `4110c03`, `4110c06`, `4707bc01`, `70160`. Only one was a
real crash (`4110c04`, signal 10); the rest are the in-flight parts the
resume logic buries when an interpreter dies. `batch.py`'s `remaining()`
never retries a burial, so they do not come back on a re-run — re-render
them by name, or they stay missing. This is the same defect the pending
`census-batch.sh` question is about, biting a run of our own.

Not the watchdog, though: the slowest successful render here was 192.1s
against HARD's 240, and none landed in the 219-231s band that marks a
watchdog kill. The margin is thinner than it looks, so a slower slot on
this list would start losing parts to it.

The other slots those 394 appear in (white-occt, silhouette-occt,
translucent-occt, ldview, reference) are all still stale; only occt was
relaunched.

### What landed

`flip the wall's renderer verdict`, `draw each part under the turn its own .dat
declares`, `pose the census oracle with the render it is judging`, `correct
what the level-32 sheet costs`. Each carries its own reasoning; the two design
docs carry the numbers.

### Decisions and traps not in the code

**`onto run --in <tree>` does not sync the repo.** msb-uai was still on
`d500ca9` and rendered 394 parts with the pre-pose code before I caught it —
the giveaway was `missing 2px` where a posed render against a posed oracle
gives 0 and against an unposed one gives 27,785. `onto sync <node>` first,
every time.

**And the `build` field cannot tell you which code ran, so do not judge a slot
stale by it.** `__init__.py::build()` takes its sha from the node's `git
rev-parse HEAD` and its `+` from `git status`, while `onto sync` ships files
without moving HEAD — so a freshly synced node reports the OLD sha with a `+`,
indistinguishable from a tree with local edits. Measured: after syncing
msb-uai it answered `d500ca9` to `git log` and `2` to `grep -c declared_pose
brick_icons/library.py`, which is code from 74 commits later. To ask what a
node actually holds, grep it for a symbol a recent commit added —
`reseat_plane` in `unwrap.py` came in with 908f80b.

**The wall's renderer decision has flipped and is Mike's to take.** weasel
`514cbc0e` beats canvas2d at every rung, 1.5x at 8px to 8.7x at 32px, and the
pixel check passes at 0.9-1.9 drift against a limit of 12. What still blocks
adoption is ours: badges, the kind strip and captions have never reached that
renderer. `weasel-90` was gone from ListAgents, so nobody there has been told.

**Inferring a camera turn for undeclared parts is measured and dead.** Best
rule agrees with LDraw 32 times in 351; guessing "180 about Y" blind agrees
320. Do not re-propose it — the design doc says why, and
`scripts/assess-pose-inference.py` is the harness if anyone wants to re-check.

**`14769ptk` is a separate problem and is still open.** Its K is sheared by the
iso camera, not facing away, and it declares no turn. `120,45` makes it legible.
Nothing decides which parts should get that, and the 394 declarations are no
evidence either way.

### Still queued, still unbuilt

1. Re-render the 394 in the slots other than occt, and ingest all of it.
2. **Drop `runs.kind`** and **add `parts.touched_at`** — `docs/runs-are-just-runs.md`,
   both designed, both waiting on a quiet hour and on the watcher holding the
   old `db.py`.
3. **LDraw 2026-08 is not ingested.** 144 parts we do not have; use
   `ingest-ldraw` and read its first step before downloading.
4. **The decal finder gap** — 1,739 parts carry decoration we can see and did
   not draw, in two unrelated halves. The 764 with decoration in the part file
   itself are the better first target.
5. Six parts titled "without Pattern" are flagged `printed` because
   `partindex` substring-matches "pattern".

## Baton, 2026-09-09 night: LDraw poses 394 parts, the decal slot is not owed a job, and weasel's cliff is gone

On `main` in the shared checkout, nothing pushed — `git log --oneline @{u}..HEAD`
counts it. **`brick-icons-ca` is committing to `main` in this exact directory**
and has a fleet job running. Stage explicit paths, never `git add -A`, and read
`git diff --cached` before every commit. `lab/src/corpus/Lightbox.*` and
`tests/goldens/defects.toml` are its uncommitted work, not yours; untracked and
unowned: `corpus-loaded.png`, `corpus-skeleton.png`,
`scripts/surface-drop-probe.py`, `store-queue/`.

### What landed

Each commit carries its own reasoning. `badge the parts LDraw gives a preview
orientation`, `draw the wall from a weasel checkout when asked`, `call a slot
that ran and drew nothing failed, not untried`, `sort the parts the decal
finder gave up on by what they hold`.

### Decisions made in conversation and written nowhere else

**The ldview "dropped lettering" bug is not a bug, and the camera work it
implies is UNBUILT.** `14769ptk` renders its K in full; LDView draws at
`DefaultLatLong=30,45` (`config.angle = "iso"`) and the glyph lies flat in XZ
on the tile face, so latitude 30 halves its Z extent and the yaw shears the
rest. Proved by projecting the part's own color-80 polygons at 30/45 and
matching the render stroke for stroke. Same root cause as `87544dq0`, whose
sticker faces away.

**Mike's rule for fixing it: swing the camera only in 90 degree increments.**
The library agrees — all 394 `!PREVIEW` declarations are signed permutation
matrices (180 about Y on 357 parts, 180 about X on 23, 180 about Z on 8, plus
or minus 90 about Y on 3 each). Quarter turns reach both problem parts but by
different axes: `87544dq0` needs longitude, `14769ptk` needs latitude — iso
plus 90 in latitude (120,45) makes the K legible while the tile keeps its rim.
A longitude quarter turn never helps a top face.

**Weasel's per-command cliff is gone and the wall verdict is still open.**
The rejection in the entry below assumed the cliff; `1538bdfa` removes it.
Measured here on one machine in one sitting, scene/nearest at 7,500 commands:
installed 1.4.0 78.0ms, local at `89276eea` (the batch commit's parent) 92.2ms,
local with the batch 3.2ms — but the batch build failed the pixel check on
every rung (mean absolute channel difference 40.6 to 84.8 against a limit of
12). Weasel root-caused that as `flushBatch` binding the run's adopted bitmap,
so solids sampled it at (0.5, 0.5), and **merged the fix as `f0a47538`**.
Re-run `/bench` against it: `WEASEL_SRC=~/src/weasel npm run dev`, weasel's
`packages/core` dist built first.

**Two traps for that re-run.** Absolutes on this machine drift about a quarter
between sittings, so all three builds must be measured in one sitting — never
compare against a figure in weasel's TODO from another day. And the missing
badges I first reported to weasel were **ours**: `lab/src/bench/toDrawCommands.ts`
records badges, the kind strip and captions as `unsupported` and emits no draw
command, so they have never reached that renderer. Correction already sent.

**The decal slot is not owed a fleet job.** `out/slot-decal` is fully ingested,
zero drift either way. The 2,527 the coverage bar was asking for is 2,480 parts
that ran and drew nothing plus about 55 live parts never tried; the rest are
obsolete. `scripts/triage-decal-empties.py` sorts the 2,480 by what their
`.dat` holds — 975 have decoration only in a subfile, 764 in the part file
itself, 659 none in the geometry, 82 are LDraw texmaps. So 1,739 carry
decoration we can see and did not draw, and that is a `unwrap.py` gap in two
unrelated halves. The 764 are the better first target and 166 of them are
Sticker parts, which smells like the trap `908f80b` documented: artwork
covering a face edge to edge leaves it with no body facets, so no plane is
built.

**A count `brick-icons-ca` queried differently.** It read 2,913 decal `none`
rows where this session said 2,480. Both are right: 2,480 filters to
`printed = 1 AND obsolete = 0` with no render, 2,913 is every distinct
`part_id` with `state = 'none'`.

**`parts.preview` was seeded into the shared `corpus.db`** — 394 rows. Part
count, title-length sum, `printed` and `obsolete` sums are identical before and
after, so nothing else moved. Reverse with `UPDATE parts SET preview=NULL`.

**Do not land a guard on `build_shape`.** `brick-icons-ca` found
`ShapeUpgrade_UnifySameDomain` returns an invalid shape on about one part in
five, which is what the "missing surface" defects are. Its fix costs a median
3.1x more faces and it is holding for Mike's call. Both sessions patching that
call is the thing to avoid.

### Processes that are not yours

The lab API on 8792 is `brick-icons-ca`'s (pid 80287) and carries the `posed`
tag. A vite on 5178 is THIS session's — the previous one there died when a
`vite.config.ts` edit triggered its reload. Kill it if you want your own.

### Still queued, still unbuilt

1. **Drop `runs.kind`** and **add `parts.touched_at`** — `docs/runs-are-just-runs.md`,
   both designed, both waiting on the same quiet hour. Still blocked: the
   watcher (now pid 57175, covering `out/slot-white-occt` too) holds the old
   `db.py` in memory and would insert into the column the first drops. Adding
   a column is safe under it; dropping one is not.
2. **LDraw 2026-08 is not ingested.** 144 parts we do not have. Use the
   `ingest-ldraw` skill and read its first step before downloading. Wants the
   fleet quiet — it re-syncs `vendor/ldraw` to every node.
3. **Per-part camera**, above. Nothing written.
4. **The decal finder gap**, above. Nothing written.
5. Six parts titled "without Pattern" (`92241`, `47545`, the Friends torsos)
   are flagged `printed` because `partindex` substring-matches "pattern".

## Baton, 2026-09-09 night: the "missing surface" defects are occt drawing extra lines on printed parts

On `main` in the shared checkout, nothing pushed. **At least two other sessions
commit to `main` in this same tree** — commits landed between my own commands
all evening. Stage explicit paths, read `git diff --cached`, and re-read
`git log` rather than believing a tip named in a doc.

`lab/src/corpus/Lightbox.*` and `tests/goldens/defects.toml` are a peer's,
uncommitted, and were still theirs when I finished: my own Lightbox hunks went
in through `git apply --cached` on a filtered patch, never `git add <file>`.

### The finding, and it is not what the defects say

Ten-odd defects read as a part "missing its main top surface" — `30258p05`,
`10202p04`, `3070bp1k`, `25269p00`, `25269`, `14769pt0`, `39789`, `96904`,
`3941`, `30136`, `30137`. **Nothing is missing. occt draws extra lines, and
the extra lines read as a hole.**

`3070bp1k` is the specimen — a 1x1 tile with a TV logo. occt and naive emit
the SAME fill paths in the SAME colors, identical counts. Compared as sets of
SEGMENTS rather than as path strings — most string diffs are the same polygon
written from a different starting vertex, which is a trap — occt has 218
segments to naive's 224, and 23 occt-only. Five of them matter:

    (128.00,   6.00) -> (128.00,  53.04)   len 47.04
    (128.00,  54.82) -> (188.91,  85.28)   len 68.10
    ( 67.09,  85.28) -> (128.00,  54.82)   len 68.10
    (128.00,  53.04) -> (190.69,  84.38)   len 70.09
    (128.00, 115.73) -> (128.00, 164.00)   len 48.27

On a 256px canvas whose top face is the rhombus (128,6) (18.27,60.87)
(128,115.73) (237.73,60.87). They render as a black Y across the blue top.

**The base part is clean and that is the lever.** `3070b`, the same mould
without the print, draws 41 segments and not one of these; every vertical it
has at x=128 is a real corner edge. Same mould, print added, Y appears. The
oracle in CLAUDE.md — strip a print and you get its base — is what makes this
cheap to test across the rest of the list.

**Two suspects, both disproved, do not spend the evening on them again.**

- *UnifySameDomain was skipped, leaving every triangle its own face.* No.
  `_unify_survives` returns True for all of these and the merge is
  aggressive: 3070bp1k goes 369 sewn faces to 16. Also 25269 88->31,
  25269p00 136->38, 30258p05 129->25.
- *`_undeclared_ops` fired* — the `if not ops` fallback at occt.py:2299 that
  takes HLR's whole sharp set, which its own docstring calls the failure this
  engine exists to avoid. No. Instrumented, it returns 0 ops for every one of
  them, printed and plain.

**Root cause: `ShapeUpgrade_UnifySameDomain` returns an INVALID shape, and an
invalid face does not occlude.** The five lines are the tile's own hidden
geometry -- its underside rim at y=7, its back corner vertical, its cavity
edges at y=4 -- drawn because HLR was told they were visible.

The loci are not the lever, and the guess above was wrong: `authored_loci`
returns the SAME 33 loci for 3070bp1k and 3070b, and the print adds none. What
differs is which of them HLR hands a visible sharp edge to -- 18 against 13.
Both parts carry identical 3D geometry on the five loci and no print geometry
projects onto them.

The break is one call, and it is measurable either side of it:

    3070bp1k  sewn, before UnifySameDomain   valid True   369 faces   14 picked, 0 extras
              after UnifySameDomain          valid False   16 faces   19 picked, 5 extras
    3070b     after UnifySameDomain          valid True    16 faces   14 picked, 0 extras

The merge folds the print's 326 coplanar triangles into the top face and leaves
two degenerate sliver wires inside it, one 0.01 LDU wide. The face then reports
an area of 400.192 against the 400.000 of its own outer square, `BRepCheck`
calls it invalid, and HLR sees through it to the inside of the part. Which is
why it reads as a missing surface: you are looking at the underside.

**A guard that separates the class, but is too broad to land as it stands:
throw away a merged shape `BRepCheck_Analyzer` calls invalid and keep the sewn
shape it came from.** Across the class and a
set of controls it separates them exactly -- 3070bp1k, 30258p05, 10202p04,
25269p00, 14769pt0, 3941 and 39789 all reject their merge; 3070b, 25269, 96904,
30136, 30137, 9359, 80400, 6141p01, 3005, 4740 and 3001 all keep it. So does
6342851a, whose valid merge the `_undeclared_ops` docstring reasons from.

It is not free, and the price is now measured. Over 300 random parts the merge
comes back invalid for **62 of the 298 it decided -- 20.8%** -- and those parts
keep a median 3.1x more faces without it (mean 15.3x, worst 203x). 10202p04
goes from 13.8s to 69.3s at 3,757 faces against 91.

**Do not read the 20.8% as 20.8% of the library drawing wrong -- measured, it
is not.** Eight parts drawn from that population at random, none from the
defect list, render before and after the guard as: two identical to the pixel,
three differing by 5px or less or by one antialias component, and three by 41
to 85px, one of those scattered over 20 components, which is fringe rather
than a defect. Against 3070bp1k losing a whole Y across its top face, none of
the eight is a real fix. They all pay the faces.

So the invalidity is real and mostly harmless, and a guard keyed on it is
overapplied by roughly the whole sample. What the broken parts have in common
is narrower than invalidity: the merge folds a PRINT into one large flat face.
That is why the defect list is printed tiles and not a random cross-section.

`ShapeFix_Shape` is not the cheaper answer: it leaves the shape invalid and
takes 3070bp1k from 5 extras to 2.

**The narrow fix is built and measured, and it is the one to land.** Keep the
merge; drop only the inner wires that are CRACKS, and keep every genuine hole
on the same face. A crack is an inner wire with perimeter^2/area above 100.
That number is dimensionless on purpose -- a length tolerance would need a
different value at every part scale -- and it sits in a 50x gap that the
library itself opened: over the class and its controls a genuine hole measures
12.6 (circle), 16.0 (square), at worst 18.8, while a crack left by the merge
runs 980 to 12,275.

    part        faces   healed  cracks   picked        px changed
    3070bp1k       16        1       2   19 -> 14      519  (n=1)
    30258p05       25        1       2   27 ->  9      648  (n=4)
    10202p04       91        1       1  169 -> 14     4955  (n=26)
    14769pt0      119        1       1   66 -> 49      396  (n=3)
    25269p00       38        1       1   67 -> 62      514  (n=1)
    3070b, 3001, 30137 and every other control: 0 healed, 0px changed

Face counts do not move, because the merge is kept -- 10202p04 stays at 91
faces where rejecting the merge gave it 3,757, and renders in 8.6s against
HEAD's 11.0s. The cost that made the broad guard a decision is simply absent.

Two things it does not do, both harmless so far: 3941 heals four cracks and
draws the same 102 edges either way, and most of these shapes stay INVALID
afterwards, since their invalidity has causes that never move a stroke. That
is the point -- whole-shape validity was never the right question.

Superseded, do not rebuild: the area-sign test (face area exceeding its own
outer wire's). It catches 3070bp1k, whose cracks ADD 0.192, and misses
30258p05, whose cracks SUBTRACT 2.445 and so read as a genuine hole.

**Landed** at `99cbce7`, with the class-and-controls table above as a
parametrized test in `tests/test_occt.py`. 122 tests there pass and the
`BRICK_GOLDENS=1` drift gate is clean.

**Measured over 400 random parts** (`scripts/crack-heal-drift.py`, which draws
each part twice in one process and compares the drawn segments -- re-run it
rather than trusting this paragraph): 33 changed, 367 unchanged, 0 errors.
Of the 33, thirty-two lose segments and one gains a single 1.26-LDU vertical
(`2873d04`, at the end of its hinge barrel, and both drawings read correctly).
Across the changed parts, 25,437 segments become 24,722.

**So roughly 8% of stored occt renders are now stale.** The `occt` slot holds
renders drawn before `99cbce7` by an engine that no longer draws the same
thing. `build` in the JSONL cannot date them: it
reads the node's `git rev-parse HEAD` plus a dirty flag, and `onto sync` ships
files without moving HEAD, so a freshly synced node reports the OLD sha with a
`+`. To ask what a node is actually running, grep it for a symbol the commit
added. Re-rendering the slot is owed and unscheduled; `slot-occt-r2` on studio
was still filling that same slot with pre-fix code as this was written.

### The crack repair's stale renders are refreshed — done 2026-09-10 07:30

**1,564 parts redrawn in all four occt slots and ingested.** The list is
`store-queue/occt-crack-stale.txt`; `scripts/crack-heal-scope.py` finds the
flag set and `scripts/crack-heal-drift.py --batch` judges it, both resumable
under `--skip-done`.

Slots now hold occt 18,979 · white-occt 19,742 · silhouette-occt 10,335 ·
translucent-occt 6,213. The rebuild replaced 3,818 renders and skipped none;
the bake reported no UNREADABLE and no MISSING in any slot.

**17 parts died in OCCT, and 14 of them died in exactly one slot of four** —
so these are mostly nondeterministic, not parts that cannot draw. Only
`u9234c01`, `32020c01` and `32288c01` died in three. A retry pass over the 17
should recover most; they are absent from their slot rather than wrong in it.

Three traps this run paid for:

- **`--to` under-delivers, and a job exiting 0 does not mean its drawings are
  home.** Every slot had files still on a node afterwards — 32, 30, 28 and, in
  translucent's case, 1,240, which was 580 missing SVGs. Row counts arrive
  ahead of the drawings, so the JSONL tally cannot see it either. Check each
  node with `onto fetch --dry-run <node>:brick-icons/<tree> <tree>` before
  ingesting, per slot, and fetch explicitly where it names a number.
- **`onto run --in` never re-syncs, and `onto warm` only moves git.** A node
  runs whatever it last got, which can be older *or* newer than HEAD: keiei
  spent the first narrowing pass on an engine without the
  `rims_declared`/cylo-ring work while msb-uai had it. Compare
  `shasum -a 256 brick_icons/<f>` against `git show HEAD:brick_icons/<f>` for
  cli, geom2d, shade, trace and occt before trusting a fleet render.
- **`onto sync` ships this checkout's uncommitted edits to the fleet.** It
  carried another session's in-progress `tangent_wall_planes` — live code,
  called from the render path — to all three nodes. Where the tree is dirty,
  scp HEAD's copies over the node's afterwards.

### `counts` dates the stale renders, and the stale set is decidable without drawing one

**Four slots are stale, not one.** `occt`, `white-occt`, `silhouette-occt` and
`translucent-occt` all pass `--engine occt` and so all go through
`build_shape`: 52,843 renders over 20,013 distinct parts. Only run 24's 356
`occt` renders were drawn after the fix.

**A row does say which engine drew it -- by what its `counts` omits.** Runs 21
and 22 record `unify_crash` three times across 11,585 `occt` rows and
`faces_healed` zero times. The counter mechanism was live, so had the fix been
in that code some rows would carry the key; none do. That dates both runs
pre-fix from the database alone, with no appeal to a timestamp or a build
stamp.

**`heal_face_cracks` returns the shape it was handed when it heals nothing**
(`if not healed: return shape`), so a part that keeps every inner wire goes
down an identical pipeline and draws an identical picture. Watching
`faces_healed` therefore bounds the stale set soundly *by construction* rather
than by sample, and costs a shape build instead of a render --
`scripts/crack-heal-scope.py`, no HLR, no decoration, no fill, no raster. Over
the 58 parts the 400-part drift run had already judged it flags all 33 it found
changed and clears all 25 controls, with no false positive. Read off the
census's recorded phases the sweep is 4.0h against 65.9h to redraw the `occt`
slot alone.

**Swept and narrowed, and the answer is `store-queue/occt-crack-stale.txt`:
1,561 parts, 3,851 renders across the four slots.** The probe flagged 2,949 of
the 19,753 parts holding an occt-slot render (0 missing, 0 errors, 46 minutes
over three nodes at 18 workers); the double-draw pass then judged all 2,949
and found 1,561 that actually move a stroke. Of those, 1,496 lose segments and
58 gain them; 395,363 segments become 344,318. Re-derive the flag set with

    onto run --detach --timeout 4h --task crack-heal-scope --in brick-icons \
      --each out/scope/batches.txt --workers 6 --retries 1 --with keiei,studio \
      --env PATH=/Users/mike/.local/bin:/opt/homebrew/bin:/usr/bin:/bin \
      --out out/scope/jsonl --to out/scope/jsonl \
      msb-uai -- .venv/bin/python scripts/crack-heal-scope.py --skip-done \
      --dir out/scope/jsonl --batch '{}'

**The list is sound but not tight, and the sweep measures by how much.** It
covered 381 of the drift sample's parts: all 28 of those it had found changed
are flagged, and 24 of the 353 it had found unchanged are flagged too -- so 28
real out of 52 flagged, and **roughly half the flag set heals a face without
moving a stroke.** The full double-draw pass agrees: 1,561 of 2,949, or 52.9%.
Healing a face is necessary for the drawing to change and nowhere near
sufficient, because a healed face is often hidden or already occluded by
something else. Read `faces_healed` as a cheap filter that removes 85% of the
library, never as the answer.

One gap left. The converse is untested: whether a part whose merge carries no
crack can still draw hidden edges, which would make the repair incomplete. The
five above are fixed; nothing says they are all of them.

### Two of the ten are a different bug and must not be chased with the rest

**`39789` draws identically under naive and occt** — the axle-hole crosses sit
outside the studs in both. Whatever that is, it is upstream of the engine
choice, and its defect row says `engines: ["occt"]`, which is wrong. `30136`
and `30137` have their own history (`elliptical-prims-local-frame`,
`junction-weld`) and should be checked before being folded in.

Sort the rest by rendering each under naive: same picture means not occt.

### Evidence on the wall

Three sheets, in the `brick-icons` zone: the flagged tiles as occt | naive |
ldview, the focused `3070bp1k` + `25269` pair, and the earlier four-slot
`30258p05` comparison. The wall is ephemeral; re-render from
`.venv/bin/python -m brick_icons.cli <part> --engine naive --shading outline
--shade-style flat3 --angle iso --format svg --out <dir>` against the stored
occt render, whose path is in `renders`.

### Still owed from the six asks

(1) `runs.kind` and (2) `touched_at` are both written up in
`docs/runs-are-just-runs.md` and both unbuilt, waiting on `slot-occt-r2`
(studio, deadline 22:09, drawing ~1,150/hour with ~4,400 left when I looked,
so it should land near 21:50). (6) the LDraw 2026-08 ingest waits on the same
job — it rewrites `vendor/ldraw` underneath it. (3), (4) and (5) are done;
the list at "Six things asked for" says which commits.

**Stop `scripts/ingest-watch.py` before touching either schema.** It is still
running against `out/ingest-watch.log`.

### A trap worth keeping

**Headless Chrome against the lab is slow and flaky** — two to four minutes a
shot, and it sometimes returns nothing. `--virtual-time-budget` hangs on the
wall, which polls forever; the lightbox needs it to capture anything at all,
because `--screenshot` otherwise fires before the detail fetch returns. There
is a wrapper with a hard cap in this session's scratchpad. Neither the
playwright nor the chrome-devtools MCP server would connect all evening.

## Baton, 2026-09-09 night: the scene renderer is measured and rejected, and the lab works off localhost

On `main` in the shared checkout, nothing pushed —
`git log --oneline @{u}..HEAD` counts it. **Another session is committing to
`main` in this same tree right now**: `c4d13b5` landed under this session
between one command and the next, and it is not the only one. The baton
registry reported no siblings, so do not trust it here. Stage explicit paths,
read `git diff --cached` before every commit, and re-read `git log` rather than
believing any tip named in a doc.

Uncommitted and not this session's: `lab/src/corpus/Lightbox.*` and
`tests/goldens/defects.toml`. Untracked and unowned: `corpus-loaded.png`,
`corpus-skeleton.png`, `scripts/surface-drop-probe.py`, `store-queue/`.

### Three things landed

Each commit message carries its own reasoning; this is only what they are.

**The lab was unreachable from any device by IP.** `crypto.randomUUID` exists
only in a secure context, `http://localhost` counts as one and a LAN address
does not, and weasel's core and labkit call it thirteen times between them
while building their stores — so the first render threw and the page went
black. `lab/public/crypto-shim.js` supplies it. Alongside it,
`lab/public/error-trap.js` paints the reason a lab page failed onto the page
itself, which is what found this and is the durable half.

**`/bench` measures the wall's paint loop against weasel's scene renderer, and
the answer is no.** See `docs/superpowers/specs/2026-09-09-wall-scene-benchmark-design.md`.
Weasel costs ~0.007ms per draw command above roughly a thousand commands and
~0.0013ms below — 8–12x slower on the dense low-zoom wall, 2.5x faster when
sparse. `Wall.tsx`'s executor moved to `corpus/draw2d.ts` unchanged to make the
comparison possible; that extraction is behavior-neutral and the wall renders
correctly at HEAD.

**The decal coverage row counted ~10,000 parts as never attempted** that the
slot was never going to draw. `coverage_of` now takes `inapplicable` and
returns a sixth label, `notApplicable`.

### Decisions made in conversation and written nowhere else

**Do not re-propose weasel's scene renderer for the wall without rerunning
`/bench` first.** The rejection is a measurement, not a preference, and it
inverts if the per-command cliff is lifted. The cliff is weasel's — written up
in `~/src/weasel/todo.md`, **which is untracked in that repo**, so both notes
there (this and the `randomUUID` guard) live only in that working tree and want
a real home.

**`<SceneCanvas>`, the full component, was deliberately never evaluated.** Mike
staged it behind the paint number: the interaction stack — tools, selection,
undo, gestures, hit-testing — is a separate question the wall does not need
answered while the paint number says no.

**The lab API on 8792 was restarted by this session** to pick up the Python
coverage change. It was another session's process.

### Queued, still unbuilt

The six asks in the baton below this one. **Check each before starting it** —
the Reference/Legacy/OCCT/Decal toggle (item 3) now appears in the corpus
topbar, so a peer has built it or part of it.

**New, low priority: flip a part so its decoration faces the camera.**
`87544dq0` — "Panel 1 x 2 x 3 Reinforced with Hieroglyphs and Anubis Head
(Left Half) Sticker" — is the example Mike raised. The view is one global
`--angle` for every part (`cli.py`), so a part whose printed face points away
under that angle renders its blank side. The job is to detect which face
carries the decoration and turn the part to show it. Not investigated beyond
confirming `--angle` is global and not per-part; the mechanism above is
inferred, not measured, so verify it against a render before building.

## Baton, 2026-09-09 evening: occt filling on two nodes, and six asks queued unbuilt

On `main` in the shared checkout, nothing pushed (`git log --oneline @{u}..HEAD`
counts it). Other sessions hold `lab/src/corpus/Lightbox.*` and
`tests/goldens/defects.toml` in this same tree — stage explicit paths and read
`git diff --cached` before every commit.

### In flight right now

`slot-occt-r1` on msb-uai and `slot-occt-r2` on studio, together the whole
never-tried remainder of the occt slot. **They do not overlap** — r2's list
was built by subtracting r1's parts from the full owed list and the
intersection was checked empty before launch. Deadlines 4:53 PM and 10:09 PM;
`onto jobs` for the truth.

`scripts/ingest-watch.py out/slot-occt out/slot-occt-r2 --every 300` is
running against `out/ingest-watch.log`, appending results as they land and
baking the slot. It is NOT `census-ingest.sh` — that rebuilds. New today; both
render skills now start it at launch.

**When they land:** let each `onto fetch --stream` finish its quiet pass, give
the watcher one more, stop the watcher, then `scripts/slot-coverage.py` and
report asked-for / drawn / failed / missing.

### Six things asked for — three built, one designed, two waiting

Updated the evening of 2026-09-09. Struck items are done; the rest read as
they were written.

1. **Drop `runs.kind`** — `docs/runs-are-just-runs.md`, complete, waits only
   on the jobs. This is the next task.
2. **A per-part `touched_at`.** ~~Designed~~ — `docs/runs-are-just-runs.md`
   carries it beside (1), `c4d13b5`. Unbuilt, waiting on the same jobs.
3. ~~**Engine toggle beside the slot dropdown**~~ — `430c4ae`, reordered to
   OCCT / Legacy / Reference / Decal in `dfa0aee`. Decal is a fourth toggle
   position (Mike's call): no viewpoint, no engine flag, and the whole family,
   so it offers no facet list.
4. ~~**Hide the decal slot in a lightbox where it does not apply**~~ —
   `19f0914`. The server's `cells.not_applicable` was already right; the
   lightbox was ignoring the field. The slot you arrived on survives the
   filter.
5. ~~**Base parts never issued unprinted inherit years from their prints**~~ —
   `12c0402`. Mike confirmed the envelope, not the intersection. **370 parts,
   not the 467 this doc claimed** — that figure reproduces under no reading I
   could find (422 if obsolete bases are included, 377 if `parts.printed` is
   ignored). `prints` is the new `part_years.matched` value and joins
   `keywords` in `cells.BORROWED_COUNT_ROUTES`, so its literal 0 reads as
   absent rather than as a count.
6. **LDraw 2026-08 is not ingested and nothing has been fetched into
   `vendor/ldraw`.** We are complete at 2026-07 (all 356 of its part files are
   present). 2026-08 adds **144 parts we do not have** — 121 stickers, 5
   printed, 18 plain moulds — plus 72 new subparts, 3 primitives, and
   revisions to 33 parts we already hold, so it is not purely additive. The
   two update archives are in this session's scratchpad and will vanish;
   re-fetch from `library.ldraw.org/library/updates/lcad2608.zip`. Use the
   `ingest-ldraw` skill and read its first step before downloading anything.

### Traps this session paid for

**studio does not push job output home.** It measured 73 parts with zero
files delivered, and `onto deliver --at items` did not wake it. `onto fetch
--stream <task>` works and is what both jobs use. msb-uai pushes fine.

**`outline-flat3__32062` is drifted in `tests/goldens/hashes.txt` and it is
not ours.** A control worktree at clean `908f80b` reproduces the drifted
hash — the freeze went stale under Sep 8 evening's shade.py commits
(`bbc6436`, `513f5ea`, `a87b422`). Do not refreeze it as if it were yours.
Only `outline-flat3__4740p03` was refrozen, and a control proved that one was.

**Both nodes needed `onto sync -force`,** each holding uncommitted peer work a
sync would have deleted. All of it was fetched off first and parked in
`out/rescued-from-studio/` and `out/rescued-from-uai/` (gitignored). It wants
an owner or a delete.

**`npx tsc -b --noEmit` reuses a cached build state and reported clean on a
tree `npm run build` then rejected.** Run the build as its own step, before
the commit, never in the same command.

## Baton, 2026-09-08 evening: decals are mirrored, and one legend class is designed but unbuilt

On `main` in the shared checkout. `3feb3d6`, `6be8830`, `6a38636` are the
legend swatch shape, the ingestion log route and the extensionless page URLs;
committed, unpushed. Other sessions are editing `markShapes.ts`, `badges.ts`
and the paint goldens in this same tree, so stage explicit paths.

### The decal slot is filled, ingested and baked

11,215 parts over three keiei runs, then `index-store-attempts.py` and
`index-slot-renders.py --source decal`, then `bake-thumbs.py --source decal`
(9,894 of 9,894, no UNREADABLE, no MISSING). `renders/decal` and the database
agree at 9,894. Still owed: 38 `TimeoutError`, 23 `ProcessDied` — 8 of those
are artifacts of two jobs being killed rather than real faults. The 2,913
`none` rows are decorated parts the finder drew nothing on, which is the next
paragraph's problem, not a gap in the fill.

**Use the `ingest-renders` skill for this. It already has the bake step** —
§3, "Bake, or the wall stays a round behind". This session hand-rolled the
ingest and stopped after the rows, leaving the wall a round behind until the
bake was run separately.

### Decals came out mirrored — FIXED, and the slot is now stale

A decal binds to a body plane, and `planes_from` builds planes only from
color-16 facets. Artwork covering its face edge to edge leaves that face with
no body facets at all, so no plane is built for it and `bind` matches the face
BEHIND the sheet instead — within `BIND_TOL` on a 0.25 LDU sticker, and
antiparallel, which hands `up_aligned` a mirrored frame. `6041468c` has 0 body
facets on its printed face against 354 decoration facets; `190265d`, which
keeps an unprinted border, has 311 and always read correctly. Nothing to do
with printed-vs-sticker.

`unwrap.reseat_plane` moves the bound carrier onto the plane the decoration
itself lies in, pointing away from the same `inside` centroid `planes_from`
already orients against — so it can only supply an orientation that was
missing, never contradict one that was there.

**80 of the 393 corpus parts (20.4%) were mirrored.** `decal-hashes.txt` is
re-frozen against the fix; before/after sheets for `6041468c/d/k` and a sample
of the 80 are on the wall.

**`renders/decal` is now wrong for those parts and has NOT been re-rendered.**
That is 9,894 parts to refill, re-index and re-bake — a fleet job nobody has
authorized yet.

### A "not applicable" legend class: designed, NOT BUILT

Nothing of this is in the tree. It exists only here.

A twelfth cell state for a part the slot does not apply to — a plain brick on
the decal wall — drawn as a thick dark-gray border, which gives it the slash
for free, since `paint` slashes any cell that has a border.

- **The rule is agreement between two signals**: the part is plain
  (`parts.printed = 0`) and no decal was drawn for it. Measured: 11,508 cells
  qualify, 0 parts disagree today, and 697 decorated parts never attempted
  stay `unknown`, which is correct — they are still owed. Where the two ever
  disagree the tiebreak is manual, in a curated file; it starts empty.
- **Precedence ~12**, just under `currently out of scope` and above every
  problem state: nothing was owed here, so nothing failed.
- It needs a new fact on the cell, so `cells.py` supplies it — the wall cannot
  derive it, and a per-slot rule in the client would be the wrong shape.

Two dead ends already paid for. `state = 'none'` in `attempts` does **not**
mean "nothing to decorate": the decal pass only attempts decorated parts, so
`none` means the finder failed on one. And requiring both signals to speak
explicitly leaves 9,028 plain bricks in `unknown`, which is the thing that
looks wrong on the wall today.

### Also asked for, not started

Wall cells inset their captions and badges by 2px — canvas, not CSS, so it is
`Wall.tsx`'s `cornerPad` and the strip geometry rather than a stylesheet.

## The decal slot draws, and its fill is running

On `main` in the shared checkout. `750815a`, `422d3a0`, `9427d0a` are the
decal sheet, the store fill and the lightbox 3D panel; unpushed. Another
session is working the wall's topbar in the same tree, so stage explicit paths.

Two decisions from conversation that the code does not carry:

**Head-on and flat, not the part seen face-on.** The slot draws only the
decoration, unwrapped off its carriers -- `unwrap.decal_sheet` -- rather than
the part rendered down the print's normal. Stickers, printed parts and
decorated assemblies all go through the one path.

**`MAX_DECALS = 4` stays.** The first six over-cap parts in the library
(10057pm0, 10057pm1, 10066p01-03, 100942p01; nine to eleven panels each) are
one decoration shattered over the facet planes of a sculpted head, hair or
wheel. No panel is a readable picture, the largest included, so unwrapping
five or more onto a sheet would tile shards.

### What is running

`onto jobs` -- task `slot-decal-keiei` on **keiei**, 6 shards over the 11,215
parts the slot still owes. keiei is provisioned now
(`scripts/provision-node.sh`), and its output is byte-identical to this
machine's: same LDraw manifest hash as `external-deps.lock` records, same
sha256 on `3941p01.decal.svg` and `004402cc01.decal.svg`.

The earlier in-place run on orochi drew 1,173 parts before it was killed, and
those are indexed -- `renders/decal/` plus rows, via
`scripts/index-store-attempts.py` for the attempts and
`scripts/index-slot-renders.py --source decal` for the drawings. **Two ingest
steps, not one:** the store pass writes its `renders` rows into each shard's
own scratch db (so four writers do not contend on `corpus.db`), so the logs
and the drawings are taken up separately.

**Both launches were clamped to a 30-minute deadline** despite `--timeout 4h`
-- the agent's `-max-job-time` default, which a reinstall reverts. Relaunching
under the same task name continues the run, because `batch.Runner` skips what
its JSONL already holds. keiei's shard lists live in its own tree
(`out/slot-decal/keiei-*.txt`) and travel with `scp`, not with the sync.

**A node's `vendor/` survives `onto sync`, but its job output does not.**
The sync resets what the node holds and is not sending, so a re-sync drops
`out/` -- including the `--each` shard lists, which then makes a launch die in
seconds with an empty log.

## Engine parity: the two engines already agree, and a corpus ranking is running

On `main` in the shared checkout. `git log --oneline @{u}..HEAD` for what is
unpushed; several sessions have this directory open, so stage explicit paths.

**The question was whether naive and occt can be made byte-identical. They
cannot, and they do not need to be — they already draw the same picture.** On
ordinary parts they share 99.5% or more of their ink. Where they disagree at
the op level they usually agree on page: same op count, same sil/edge split,
same arc/line split, different cut points along the same strokes, identical
pixels. An SVG-text or op-list diff reports those as disagreements nobody can
see, which is why the on-page measure is the one that matters.

Three decisions from conversation that are not derivable from the code:

**Rank by chunky component count, never by shared-ink share.** Shared ink is
area-weighted. Of four known open occt defects, three score 87–96% and would
sort below cosmetic differences on smaller parts; 4913's filed defect is two
small arcs, 4.1% of ink. `engine-diff-census.py` reports both, and `chunks` is
the column to sort on.

**naive is not ground truth.** 9258 came out of a random sample drawing a 2x2
plate with no studs at all, against occt drawing all four — naive-only 0.0%,
occt-only 49.8%. naive is the byte-locked reference, not the correct answer,
so a low score is not evidence against occt and the two directions must stay
separate.

**The `white-*` census slots cannot be reused for this.** They are filled
renders — 534 black and 302 white fills on the one sampled — so solid area
swamps stroke differences. The pairs have to be re-rendered at
`--shading outline`, which is what the running job does.

### What is running

`onto jobs` — task `engine-diff-outline` on msb-uai, 96 shards over the whole
library, `--from-library` so the shard set does not depend on that node's
corpus.db (which is an older copy than this one). Rows stream to
`out/enginediff/` via `onto fetch --stream engine-diff-outline`; a killed
shard resumes because `batch.Runner` buries what it cannot finish.

Two things about that node. **resvg is not on any fleet node's agent PATH** —
0.47.0 was copied into `~/.config/onto/work/brick-icons/.venv/bin/resvg` on
msb-uai, gitignored so it survives syncs, and the job passes `--resvg`
explicitly; a node without it fails every part in a second looking like a
render error. And **onto sized the pool to 1 worker off a 16.5G memory
estimate** the job does not come close to using; it was widened with
`onto workers`. Check the width before trusting an ETA.

`shards.txt` at the tree root on msb-uai is scaffolding written over ssh, not
a repo file — `--each` reads its list from the tree, and the next sync removes
it. Recreate with `seq 0 95 > shards.txt` on the node.

### Open

`tests/goldens/defects.toml` is uncommitted and carries two of this session's
edits alongside a peer's: evidence on `3941-top-features-unfilled` that both
missing features are absent as *strokes* under plain outline, so "unfilled" in
its title understates it; and a corrected scope on `35485-ring-is-broken`.

That correction matters for planning. The note said 101 oblique cones; it is
**1,493 across 344 parts**, plus 354 more cones dropped for an elliptical
cross-section that the oblique fix does not address. The 101 came from ranking
by `skew-deg`, which is a per-part max whose axis column is unread for rings,
discs and edges — so its top is junk axis columns `frame` already absorbs, and
35485 itself ranks 5,923rd. `scripts/measure-cone-drops.py` re-derives it.

The fix itself is unbuilt and needs a call: recognize a degree-1-in-v BSpline
whose boundary curves are parallel circles, or carry the primitive's own
description alongside the face. The second generalizes — `_curved_frame`
reading the surface instead of a record of what built it is the root of the
whole class. `brick_icons/occt.py` is a peer's active surface; coordinate
before editing it.

## The shading thread: three fixes, one regression caught, one lead open

`22453b4` `_absorb_dome_walls` closed the 3626cp7d head band on occt; `d46962e`
carries its `_inside_ramp` guard (a peer's commit swept my working-tree change
in) and `23ae627` the tests. `5ee73ca` packs the `--debug-colors cycle` palette
to 48 separable colors, regenerated by `scripts/gen-debug-palette.py`.

**Do not re-land the dome absorb without the extent guard.** Lending a wall a
dome's radial ramp is only safe when the ramp REACHES it: 2947bc01's shaft
carries 12 facets of a dome 6.9 gradient radii away, and SVG clamps outside the
ellipse, so the shaft painted flat dark with the ellipse's own edge crossing it
as a ghost of the ring behind. Dropping the group merge does not fix that --
the ramp itself is the damage.

**The witness bug is fixed** (`513f5ea`), and the shape of it generalizes:
`_bbox_pairs` and `_overlap_witness` both carried a 0.5 px floor and they GATE
EACH OTHER, so relaxing the inner one alone leaves every render byte-identical
-- which is what sent me to the outer one. A pair under the floor got no
ordering constraint at all rather than a weak one. Tubes hit this
systematically: a cylinder behind a facet dome meets each facet in a band a
fraction of a pixel tall. Cost is 2-3x on `order_faces` for the worst parts;
if that ever bites, the lever is a cheaper witness for thin overlaps, not the
floor coming back.

**Still open on this thread, in order.** `2310`'s stud borehole and `59443`'s
extra back chord / missing front rim are byte-identical across that fix, so
they are a different cause and undiagnosed. `3626cp7d-floating-ink-diamond` and
`3626cp7d-lips-lose-a-facet` are filed with reproductions and untouched. Mike
asked about a thumbnail status color update that belongs to no commit in
`lab/` -- the handoff names a session "Status icon for thumbnails" holding
uncommitted `paint.ts` / `Wall.tsx` / `params.ts`; find out whether that
survived.

**`tests/goldens/defects.toml`: two sessions' notes disagree.** The section
below says never stage it; the section I inherited said committing it is fine
so long as nothing is reverted. I committed it twice (`aaf34d8`, `f26a93a`,
explicit paths, nothing reverted) before reading the other note. Worth Mike
settling.

## Working through the open occt defect rows: what landed, and what each probe settled

On `main`, in the shared checkout -- five other sessions had this exact
directory open when this was written, so **stage explicit paths and never
`git add -A`**, and confirm the branch before assuming it. `git log --oneline
@{u}..HEAD` for what is unpushed.

Four fixes are committed: `bd537b1`, `c95e2c9`, `99a9693` and `d46962e` (which
narrows `c95e2c9`), each carrying its own measurements. **`tests/goldens/
defects.toml` holds a note per row and is deliberately uncommitted** -- it is
Mike's shared file; never stage it and never revert it. The new row
`92692-knuckle-gradient-crescents` lives only there.

**An oblique cylinder builds now** (`bd537b1`). A cyli whose axis leans out of
its cross-section plane was rejected, and a rejected primitive is a HOLE in the
sewn shape -- so 49492 drew as three disconnected pieces of a shepherd's crook
and 28660's elbow drew stitched across. Both rows are closed. The same
rejection still drops 101 oblique CONES in the 150 highest-skew parts, which is
what `35485-ring-is-broken` is: an oblique cone is a ruled surface whose normal
turns with height, so `_limb_params` does not hold and `_curved_frame` has no
case for it. `scripts/oblique-cohort.py` names the cohort.

**A facet crease lying on a hidden authored line is no longer drawn**
(`c95e2c9`). `select_authored` matches in 2-D, so any tessellation crease
projecting along an authored line's screen path was drawn as that edge. That
was `49612`'s line down the dome (seven creases) and `53119`'s stray lines (77
ops to 34); it also cleans the cheeks and brow on `3626bpsk` (40 ops to 15) and
the hub diagonals on `3649`. It never adds ink. **Cost:** the lines ride the
same HLR pass, which is 1.0-1.1x on most parts, 1.26x on 4019 (471 authored
lines) and 1.59x on 3649. If that ever matters, the prune to look for is which
lines can be confused at all -- not a second HLR pass, which doubles the phase.

**Two corrections from Mike's read of 92692.** The black stub on the ridge in
front of the studs was mine: `c95e2c9` judged EVERY plain segment locus against
the type-2 spans, and a condline locus is one too, so three silhouette pieces
were dropped along that ridge. `d46962e` narrows the mask to type-2 loci, which
is all its evidence ever covered. ~~The stray ink that pass removed from
53119's swirl and 3626bpsk's cheeks came back with it~~ -- **that reading was
wrong, and the condline avenue is closed; don't design a third approach.**
Measured at `bbc6436`, 53119 at iso: HEAD draws 35 elements, the wide mask
leaves 19, and dropping every `sil` locus out of `select_authored` leaves the
same 19. What goes with them is the swirl's DECLARED silhouette -- the top
blob's outline and the overhang curve -- not stray ink. `d46962e` is right.

**53119's remaining stray ink is a rim circle, not a condline.** Two black
dashes on the skirt at (245,311) and (444,311) of the 700 px render survive
both experiments above; they are fragments of an `ell` locus that HLR calls
visible in pieces. `_drop_lines_hlr_hides` cannot reach them -- it takes plain
seg loci only, and its docstring says why the loose-copy trick a line allows
does not carry to a circle coincident with its own cylinder. That is where the
row goes next.

**The knuckle gradients are CLOSED** (`bbc6436`, plus the occt half swept into
`2407e53`). Not coverage: each knuckle is a `4-4cylse`, which no substitution
claims, so it sews as 16 planar facets whose normals run right round the axis
-- and `attach_group_gradients` reads that 2-D spread as a dome. The origin
separates them: a cylinder's normals lie in the ONE plane perpendicular to its
axis, so the uncentered cloud is rank 2 and a dome's is rank 3. s2/s0 measured
over the specimens is 0.0000 on every faceted cylinder against 0.22 on 3960's
dish, so `_relax_facet_cylinders` cuts at 0.05 and re-fits those groups as a
ramp across the tube, reading the camera-facing facets only. Disarming it in
process leaves all 22 specimens byte-identical; only 92692 and 2947bc01 move.

### Settled by probe, so nobody re-derives them

- **The tube rows (`79306-f1`, `14653-f1`) are not hidden-line misses.**
  Per-face renders against naive: naive draws the whole tube as ONE outer-wall
  face, occt splits each cylinder at the limb and the far-end crescent falls to
  the back span plus the far annulus -- both of which a ray there really does
  hit. Their TONE is what reads as a scoop cut out of the tube. Same question
  as `35480-bore-reads-flat`, and it is Mike's to answer.
- **`3626bpsk`'s tab is one pierce seam; `67811`'s notch is none of them.**
  `scripts/pierce-seam-ab.py` drops each kept seam in turn. On 3626bpsk seam 2
  alone draws the tab (5089 px); on 67811 dropping any one of 17 moves at most
  16 px while all-vs-none moves 4905. Four narrowings are now disproven --
  straddling, containment in a real face, distance to the plane's material
  (2.0 LDU on the bad part against 1.99 on the good one), and same-surface
  (every seam on all three parts is cylinder-to-cylinder at one radius and
  axis). The pass has no test left that separates them, which points at
  `order_faces`' single witness rather than at the seam.
- **`39789`'s dark fans are the stud logo, and naive draws them identically.**
  Only the cup-handle loop off each stud rim is occt's; undiagnosed.
- **`3484` and `6589` drop no surface at all** -- every cyli, con, disc and
  ring builds a face, so neither is the 49492 class.

**A third fix landed** (`99a9693`): `sector_face` drew its arcs off a `gp_Ax2`
and computed its two radial ends from `uh` by hand, and under a placement
orthonormal only to three decimals the two frames differ by 6e-5 LDU -- 600x
MakeWire's tolerance, so the wire never closed and 92692's ring sector built no
face. Rare (no part in a random 300), and the second row in this sweep whose
whole symptom was a surface that silently never reached the shape.

**The single witness in `order_faces` is now the biggest named cause.** It owns
`2310` (a stud painted over the slope that hides it, seen per-face), and it is
where the pierce-seam rows point after four narrowings failed. One witness per
screen-overlapping pair cannot order two faces that interleave;
`_refine_order_clips` is the machinery that already knows this, and whether it
reaches these pairs is the question to ask first.

### Where to pick it up

1. **32 occt rows are still open.** `scripts/surface-drop-probe.py <part>` is
   the first question to ask of any "missing wall / shows through" row; it
   takes a second and it answered 49492 outright.
2. **The oblique CONE is the next real surface gap** (35485, plus 101 of them
   in the high-skew cohort). Decide whether a ruled surface can carry a fill
   before building one -- a BSpline through ThruSections would occlude,
   contribute no fill, and trip
   `test_every_corpus_surface_kind_is_one_the_face_producer_handles`.
3. **The stored `renders/occt` slot is stale** for every part these three
   fixes move -- `4107582e` may already be one of them: it renders with its
   inner square at HEAD. Re-render before reading a wall sheet as current.

## Baton, 2026-09-08 afternoon: store ingested, and the snap verdict was wrong

On `main`, in the shared checkout with two peers. `tests/goldens/defects.toml`
is Mike's and stays dirty; never stage it. Fourteen commits are unpushed.

**The corpus wall is current.** Nothing was ever stranded on studio -- its whole
`renders/` tree was already local and both exit-1s were the fetch inheriting the
store job's status. The 704 queued parts with no `.svg` were 654 the renderer
failed on and 56 in batches it never reached; `store-occt-tail` got 43 of those
56. Two `ingest-bake` passes ran. **What is left is 660 timeouts at the 120s
cap, and 294 of them have a clean occt census row at 300s** -- most between 120
and 240 seconds. That is a cap change, not an investigation.

**Two structural zeros on the wall, one fixed.** `error_elsewhere` matched
`source LIKE '<facet>-%'`, so a slot naming no facet -- `occt`, `naive`,
`ldview`, `reference` -- matched its own name plus a hyphen and found nothing;
the occt wall read zero "problem in another slot" while 654 of its parts had
just timed out. It marks 5,400 now. **The other zero is still there:**
`timed out` and `render error` read 0 on `occt` because `measurements` has no
rows with that source at all -- `rebuild` reads `renders/**` and `out/census*/**`
and nothing else, so the store's own failure logs in `out/store/*/` have never
been ingested. The census logs largely cover the same parts (619 of the 661
already carry an occt error row), which is why this has gone unnoticed. **A
peer closed the ingest half in `847a916`; the wall half is still open** -- see
item 3.

**The snap verdict in `OCCT-MIGRATION.md` was wrong twice and is now right.**
First reading: pass 1 is inert on occt. Second: pass 1 deletes edges. Both
wrong. `_snap_rim_crossings` pass 1 rewrites an arc's two angles and nothing
else, so it cannot drop an op -- `24130` draws 218 elements with the snap alone
and 218 with the cull alone, and only both together lose three.
`cull_orphan_runs` is what deletes, and the snap only moves the endpoints that
stop it recognising a junction. That is item 3, and it is a live defect in the
shipped occt path.

**The lesson worth keeping:** an eyeball pass over a full-frame render is not
sensitive enough to catch a missing stroke. Counting `<path>` plus `<line>` is,
costs nothing, and is `scripts/snap-element-delta.py`.

### Open, in the order I would take them

1. **`cull_orphan_runs` deletes real geometry on occt** -- see the item list
   below, which carries the numbers and the disproof.
2. **The wall's hash carries its whole client state** -- BUILT 2026-09-13,
   `docs/superpowers/specs/2026-09-08-wall-hash-state-design.md`.
3. **CLOSED by a peer while this was being written** (`847a916`): `db.rebuild`
   takes up every log under `out/store` as a run of kind `store` and files one
   row per part in a new `attempts` table -- state, secs and error, keyed by
   run, part and slot. `scripts/index-store-attempts.py` does the same against
   a live database without a rebuild. **What is not yet done is the wall:**
   `timed out` and `render error` still read 0 on `occt` because
   `cells._LATEST_MEASURE` reads `measurements`, not `attempts`.
4. **The 660 timeouts want a 300s cap**, not another fetch.

**One thing needs a person:** the lab API on `127.0.0.1:8792` was started before
today's `cells.py` change and has no `--reload`, so the wall still shows zero
"problem in another slot" until someone restarts it. It is not this session's
process and two peers were live on it.

# Handoff — `main`: the corpus lab, and the OCCT engine

## The head band is closed on both engines

`3626cp7d`'s dark panel is fixed on occt as well as naive (`_absorb_dome_walls`,
`22453b4`). The `3626cp7d-occt-barrel-dark-band` entry in
`tests/goldens/defects.toml` carries the mechanism and corrects two things this
file used to say: the limb-split pieces never disagreed at the limb, and a
side-on cylinder never full-turns by construction -- no occt cylinder is missing
a dome ramp.

## Two decal fixes landed and are pushed

`match a decal's flat carrier by proximity` and `repair a ring before snapping
it to the precision grid` -- see `git log` for both; each commit message
carries its own measurements and blast radius. `BRICK_GOLDENS=full` was green
at the second one, with both seams re-frozen.

**`tests/goldens/defects.toml` is dirty and shared.** It holds work from at
least three concurrent sessions in this one checkout -- two `3626cp7d` entries
of mine plus other sessions' `classes` edits and new rows. Commit it if you
like, but you will carry everyone's; never revert it. This is why every commit
here used `git commit -F - -- <paths>`: a bare `git commit` takes the whole
shared index, which is how a decal fix once landed inside a commit about
`onto`.

**A peer session (`brick-icons-30`) was told the ingest is clear to run.** It
rebuilds `corpus.db` into a temp file and `mv`s it over the live one. Nothing
in the decal or shading work touches that database, but do not open it
expecting stability while that is in flight.


## Baton, 2026-09-08 midday: hands, wall and pinch fixed; three things open

On `main`, in the shared checkout. `git log --oneline @{u}..HEAD` for what is
unpushed; `tests/goldens/defects.toml` is Mike's and stays dirty.

**76382's hands were a tolerance bug, not a hand bug.** `occt.frame` judged a
primitive's axis against `ORTHO_TOL = 1e-4`, but a .dat writes a placement
matrix to three decimals, so a *rotation in a part file is only orthonormal to
about 1e-3* -- 76382 hangs each hand off 0.985/0.696/0.707, whose Gram
off-diagonal is 1.0e-3. Every cylinder in the hand was read as skew, dropped,
and drawn from tessellation instead. Both tolerances are 3e-3 now, which the
measurement puts in an empty gap: no cyli has an axis residual between 2e-3 and
5e-3, no kind is out of round between 1e-3 and 3e-3, and authored skew starts
ten times higher. `scripts/measure-ortho-residuals.py` re-derives both.

**The reproduce that made it quick:** the hand renders correctly at identity and
breaks under any rotation, while moving the CAMERA ten degrees changes nothing.
That pair says the fault is in the transform algebra and not the pose, and it
cost four renders. The grip's cavity is drawn but coarse against LDView's clean
open C, which is what is left of `76382psj-...` in `defects.toml`.

**Chrome's pinch zoom was invisible to the wall.** Measured at page scale 3:
`devicePixelRatio` stays 1 and `innerWidth` stays 1280, while
`visualViewport.scale` reads 3 and `visualViewport.width` reads 427. Three
things now move together, and **any one alone is worthless** -- the mip level
reads off cell x camera x pinch; the canvas backing store is sized off dpr
TIMES the pinch (without it a sharper tile is downsampled straight back into
the same device pixels); and `visibleRange` takes an origin so it covers only
the slice still on screen. The third is not a cost, it is what pays for the
other two: at 3x the visible area is a ninth, so nine times fewer cells each
want nine times the pixels and the totals are conserved.

**The wall's "max update depth" is closed.** `clampView` hands back its argument
when nothing is out of bounds but builds a fresh object the moment it clamps, so
a camera pinned against an edge rewrote state on every pointer event while its
four numbers stood still. `updateCam` compares by value now. **That fix used to
fail two tests** and the reason is worth keeping: the level pick hung off
`[cam]`, so it depended on a same-valued re-fit writing state to run at all. It
keys on the drawn cell size and the viewport instead.

### Open, in the order I would take them

1. **CLOSED. The wall is current; 660 parts of the queue are timeouts.**
   Nothing was stranded on studio -- `onto fetch -dry-run
   studio:brick-icons/renders renders` reports every one of its 9,597 files
   already local, and both exit-1s were the fetch inheriting the store job's
   status. The 704 queued parts with no `.svg` were 654 the renderer failed on
   (651 `TimeoutError` at the 120s cap, 2 `MemoryError`, 1 `RuntimeError`) and
   56 in batches it never reached. `store-occt-tail` rendered those 56: 43
   stored, 9 more timed out, 4 already had renders. Two `ingest-bake` passes
   ran; the occt slot holds 7,931 renders and 1,689 new thumbnails are baked.
   **What is left is the 660 timeouts**, which want a longer per-part cap or a
   faster path, not another fetch.
2. **CLOSED. `snap-ab-occt` finished 177 of 177.** **The verdict is written up** in
   `OCCT-MIGRATION.md` under "The snap passes on occt" and the remaining parts
   can only confirm or overturn it -- read the finished file against it rather
   than starting the analysis again. **The loose thread is answered, and it went
   the other way:** pass 1 is not harmless. `24130`'s 2,053px component is its
   foot ring's whole front arc, and 13 of the 106 parts pass 2 never touches
   come out with fewer drawn elements than they went in with.
   `scripts/snap-element-delta.py` re-derives the list; the section carries it.
   **CLOSED:** the job finished 177 of 177 and the table is the final one.
3. **`cull_orphan_runs` deletes real geometry on occt.** `30124b` draws 68
   elements with the cull disabled and 66 as it ships, and one of the two is a
   **structural crease** -- the fold between two faces, leaving them meeting
   with nothing drawn between them. `33089` loses 7 the same way. No snap is
   involved; this is the shipped path. The cull exists to peel 2654a's
   inner-rim fraying and is reaching past it. **Disproven, do not
   re-propose:** `join_tol=0.75` is a canvas-px literal handed projected LDU
   (about 39 output px at `30124b`'s scale) and is genuinely wrong, but
   scaling it draws 65 against the shipped 66, so it deletes MORE and is not
   the cause; `cap` and `tol` both derive from the drawn extent and are
   scale-free. The crease terminates where its junction partner is sub-stroke,
   which is the docstring's own fray case -- so the anchor test is probably
   right in principle and wrong against occt's geometry. That is where to
   start. Probes are in the scratchpad and are not committed; they monkeypatch
   `hlr.cull_orphan_runs` to identity and render the four corners.
4. **CLOSED 2026-09-13: the wall's hash carries its whole client state** --
   camera, caret, and every `Selection` field, readable by default or as one
   `w=` token behind the `condenseHash` param.
   `docs/superpowers/specs/2026-09-08-wall-hash-state-design.md`.
5. **Pass 2's sweep-direction bug is fixable and nobody has said whether to
   fix it.** The refit emits the circumcircle through (pinch1, pinch2, apex)
   the long way round: 23801 goes from a 41.7-degree separator to 288.7. The
   fix is to pick the sweep that keeps the apex BETWEEN the pinch points --
   NOT to tune `SEP_REFIT_MAX_GROWTH`, which does not separate the damaged
   parts from the clean ones. Mike has seen this and not yet called it; pass 2
   is stylization, so fixing the bug still leaves whether the effect is wanted.
6. **Printed and sticker parts want a `decal` slot** holding a 2D extraction of
   the printing (Mike). Not started, not designed, and a peer has uncommitted
   decal-binding work in `brick_icons/shade.py` and `unwrap.py` -- same seam,
   so agree who owns it first.

### Settled this session, so nobody re-opens them

- **A printed part's years are its own.** LDraw calls the Gryffindor 1x1 brick
  `3005pz0` and Rebrickable calls it `3005pr0018`, so every print fell through
  to the plain brick: 1954-2026, 5,144 sets, 77 colors, for a crest made in one
  2018 set in one color. The `.dat`'s `!KEYWORDS` line names both catalogs'
  numbers and `match` takes that ahead of base, sheet and design. `base` fell
  from 4,218 rows to 817; the rest name no catalog number at all.
- **The reference sheet's halves share a scale**, and it takes `--engine`,
  defaulting to occt. Every `-trim` needs `-alpha off` -- resvg writes an alpha
  channel over an opaque background and trim otherwise collapses to 1x1 without
  failing.
- **The reference cannot be sharpened by a flag.** `-CurveQuality` is already
  12, LDView's ceiling, with `-AllowPrimitiveSubstitution=1` set, and 3820 at
  quality 1 against 12 differs by 2.2% of mean pixel value, so it is live. What
  is left is **authored facets**, which substitution cannot reach.
- **The wall keeps `part` and `source` in its hash**, so a refresh no longer
  closes the lightbox. One jsdom location outlives every case in
  `CorpusWall.test.tsx`, so the suite resets the hash between them.
- **`printed` and `composite` are field-is-the-container badges now** -- a 45
  degree halftone screen at 0.62 pitch, and the two trominoes drawn 2.6x so the
  disc is a hole cut through their join. The `brush` mark stays in the set with
  nothing pointing at it; it is what `printed` used to be.

## Baton, 2026-09-08 midday: the wall's tile path is fixed; three things are open

On `main`, in the shared checkout. `git log --oneline @{u}..HEAD` for anything
unpushed; `onto jobs` for what is running.

**The wall bug is closed.** Four symptoms Mike reported -- the reference grid
blank, the cell-size slider not pulling sprites, the SVG rung leaving one cell
drawn, and panning eventually stopping loading altogether -- were three faults
in one path, all landed:

- **The draw was gated on freshness.** A sprite painted only when the sheet's
  sha matched the store's exactly. Re-encoding the reference slot to WebP moved
  every sha at once, so all of its cells fell through to flat fills and the
  wall showed an empty grid with NOTHING saying why. `hasTile` gates the draw
  now, `isStale` only decides whether to fetch a better tile, and `staleCount`
  warns when a slot goes stale wholesale. The `-stale` paint goldens were
  re-frozen; a stale entry and a missing one have parted ways.
- **The loose-tile cap counted cells already in hand**, so a viewport holding
  more than `MAX_IN_FLIGHT` of them starved everything behind -- permanently,
  since the requested set only grows. That was the pan-until-it-stops symptom.
- **`levelFor(128)` returned the vector rung**, so the cell-size slider's own
  maximum skipped the 128px bake. The vector is the fall-through now.
- The sheet URL carried no version while every bake rewrites the atlas in
  place; the server stamps the image's mtime into the manifest.

**The thing that cost the most time, so nobody repeats it:** the cell-size
slider does NOT drive the level. It is `params.cell * cam.scale.x`, and the
wall auto-fits the whole corpus, so the fit cancels the slider -- at cell size
100 the effective cell is 6.64px, below every threshold. Only CAMERA zoom
changes the rung. Reproducing a tile bug by dragging the slider proves
nothing.

Headless: the site is vite on **`[::1]:5178`** (IPv6 only -- `127.0.0.1:5178`
refuses, `localhost` works); the API is FastAPI on `127.0.0.1:8792`. Port 5173
is a different project. HMR leaves stale wall state, so reload fully after an
edit before believing a symptom.

### Open, in the order I would take them

1. **`76382p__`'s minifig hands are still a mess** (Mike, this morning). Not
   looked at at all -- no diagnosis, no defect row.
2. **The four naive-tail rows are measured but undecided.** Both engines
   scanned over 500 random parts with `scripts/measure-snap-gaps.py`:

       engine   move >= 0.5px    pass-2 refits   median move
       occt     177 (35.4%)      53              0.013 px
       naive    201 (40.2%)      59              0.098 px

   So pass 1 is NOT vacuous on occt and the populations are close. What is
   missing is whether occt's moves are REPAIRS -- three on `4019` were checked
   by eye and all three were, but that is one part.
   **`scripts/snap-render-ab.py` timed out over the 177 affected parts and
   wrote nothing**, because it only writes `--results` at the end. Make it
   append per part before re-running it.
3. **studio is baking the occt render slot** (`onto jobs`, task
   `store-occt-studio`, 7,397 unprinted parts). `fetch-occt-studio` streams it
   home. **When it finishes, run `out/ingest-bake.sh` once more** -- the pass
   that ran this morning started while studio was still writing, so its last
   batches are indexed but unbaked. 10,708 printed parts of the gap are still
   unrendered.

### Traps worth keeping

- **`onto fetch <node>:<path> .` FLATTENS.** It dumped 659 SVGs into the repo
  root. Give it the matching directory, never `.`.
- **`onto sync` stages untracked files to build its patch**, so `renders/`
  travels with every sync (`*.svg` there is deliberately not ignored) and once
  put one 111 MiB over its 8 MiB limit. It also ships a peer's uncommitted
  edits to a render node, which is why studio was given unprinted parts only.
- **`onto sync --force` deletes node files the sync is not sending.** Three
  files existed ONLY on studio (`lab/ab.html`, `lab/src/corpus/abBadges.tsx`,
  `abOldBadges.ts`); they are rescued into the working tree, untracked, and
  want committing or deleting by whoever wrote them.
- **`onto` has no dependency primitive** -- it 409s while a tree is locked. Do
  not build a poll-and-submit job for it.
- **Nothing fetches on its own.** `--out`/`--to` only record a destination; a
  `fetch --stream` must be launched and must outlive the job it follows.
- **A crash report from `IntUnifyFaces` is by design** -- `_unify_survives`
  probes UnifySameDomain in a forked child because it segfaults on cracked
  meshes. Exactly 1 part in 500 trips it: `23799`.

## Baton, 2026-09-07 night: naive's tail is audited, half of it landed

On `main`, in the shared checkout. `git log --oneline @{u}..HEAD` for anything
unpushed.

**Do this first: work the rest of naive's post-processing tail.** The audit
that names every row is `OCCT-MIGRATION.md`, section "What naive does that occt
does not" -- read that, not this. Four rows are still open and they are one
cluster:

    _snap_rim_crossings pass 1   snap a partial arc's ends onto the junction
                                 it grazes
    _snap_rim_crossings pass 2   counterbore separator refit -> `refits`
    _refit_candidates            the moved seam as an arc candidate
    _fold_arc_loops              chained fold-arc spans -> `loops`

`hlr.visible_segments` runs all four on the naive branch and none on the occt
branch, so `fill_ops` gets `refits=()` and `loops=()` and their downstream
passes (`shade.refit_fill_boundaries`, the `loops=` sub-region outlines) never
fire. `fold_ells` is built from `fit_ells` inside `_visible_segments_analytic`,
which occt never enters, so `cull_orphan_runs(protect=...)` is vacuous there
too.

**The question is whether they are NEEDED, not how to port them.**
`OCCT-MIGRATION.md` item 4 has said so since the port started and it is still
the right instruction. Pass 1 exists because naive's occlusion is SAMPLED --
`visible_subops(n=64)` stops up to a sample short of the true graze, leaving an
arc end "just next to" the stroke it should touch. occt does real hidden-line
removal and may land the graze exactly; if it does, pass 1 is machinery with no
defect to fix. Establish that with a measurement on a counterbore part before
writing any code. Pass 2 is a different animal -- it is stylization (make the
separator read concentric with the bore), not a repair, so it is a design call
rather than a gap.

**Two traps if you do port any of it.** The engines emit ops in different
spaces: naive in canvas px at `render_px`, occt in projected LDU normalized
later by `fit_segments`. `_snap_rim_crossings`'s `max_snap` is degrees and
carries over; its `vertex_tol=0.25` is op units and does not. And the pass runs
BEFORE `fit_silhouette_arcs` on naive -- match that order rather than inventing
one.

**What landed tonight** -- `git log` for the shas; the audit doc marks each row.

- Decoration authored as an analytic primitive is drawn. It never survived the
  sew: an author partitions a wall into colored and color-16 sectors of the
  same surface, `UnifySameDomain` merges them back (correctly, as geometry),
  and the color is gone. The faces are built from the primitive list instead.
  `unwrap_decoration` also gets naive's two arguments now -- the analytic list
  as carriers, and `ellipses_out`.
- occt's drawn ops go through `dedupe_segments`, with a new occt-only
  `keep_order`. A circle arrived as contiguous spans of itself and each was
  stroked separately.

**Two rows are closed as WRONG, not as done.** Do not re-propose either.
`ink_prims` cannot be ported: its first rule is "color is not 16", and a
printed part whose *body* is authored in a color (`9359`, a green brick with a
white TAXI print) has every structural edge it owns caught by it -- porting it
took the stud rims off `9359`, `80400`, `6141p01`. And
`test_a_fill_boundary_carries_no_sampled_boundary` now skips pure-black fills:
a junction-lens pocket is a difference against the buffered stroke band, so its
boundary is a buffer boundary by construction and counting it measures pocket
gnarliness rather than the defect the test is for. **Mike has not signed off on
that test amendment** -- it is a two-line skip in `tests/test_occt.py` and
reverting it fails the dedupe on `32062` alone.

**Not in scope and still open:** `004490h`'s bottom line of small text draws as
dots and dashes where LDView draws letters. `shade.RESIDUE_CRUMB` set to 0
recovers a few glyph pieces and not the start of the line, so the cull is a
contributor and something upstream fragments the text as well. Its `$` glyphs
came back with the decal arc recovery; the line did not.

**`out/ellip-before/` is untracked and is the only copy of the pre-restage
SVGs.** The originals were overwritten. Do not clean it up. `out/audit-2a/`
holds tonight's A/B sheets and is disposable.

**Four other sessions share this exact working directory** -- `brick-icons-60`,
`brick-icons-4b`, `brick-icons-9d`, `brick-icons-bb` -- and "Status icon for
thumbnails" is in the `.claude/worktrees/defect-sweep` worktree. Stage explicit
paths, never `git add -A` or `git commit -a`, and confirm the branch before
assuming it. `tests/goldens/defects.toml` is Mike's, written by the lab UI, and
is permanently dirty.

## Baton, 2026-09-07 evening: the orthographic reference is a real slot now

**LDView is being replaced, and Mike has said so plainly** -- "it has a
ceremonial place on the board because nobody has the heart to fire it but it is
not fit for purpose". It disagrees with the library three ways and none is
tunable: it renders perspective where our projector is orthographic, so no
pixel comparison means anything; `-CurveQuality` only applies with
`-AllowPrimitiveSubstitution`, so what it draws is not the part's geometry
(4070's "hexagonal recess" was LDView redrawing an r=4 `4-4cyli`); and its
internal color table overrides LDConfig. That is why every finding taken from
it has been structural. It stays on the board for now.

**The replacement is `ortho`, and it bakes.** `fa4c653` gave it a headless
driver -- `scripts/shot-sink.py` serves `lab/dist` beside the library and
launches its own Chrome, so no dev server and no person opening a tab.
`e278a7a` made it a slot: `ortho` is in `db.SOURCES`, renders index at
`renders/ortho/<part>.png`, and the bake is

    .venv/bin/python scripts/shot-sink.py --list <parts> --out renders/ortho

resumable by re-running it. **Its `_CANONICAL` argv is a config key and nothing
runs it** -- the renderer is a browser drawing a whole list in one WebGL
context, and a per-part CLI flag would launch Chrome 24,591 times.

**Two traps it cost to find.** Headless Chrome has no GPU, so WebGL is off
unless SwiftShader is named: `--use-angle=swiftshader` **and**
`--enable-unsafe-swiftshader`, mandatory since Chrome 131. Without them the
page loads and renders nothing, which reads as a broken renderer. And
`shot.html` was not in vite's rollup inputs, so `lab/dist` had no page to
serve; `npm run build` in `lab/` after touching `shot.ts`.

### What is next, in order

1. **Bake the corpus.** Nothing has run past five parts. `--batch` restarts the
   browser per batch so a leak costs one batch; sizing it is unmeasured.
2. **Frame registration, and it is the one that decides whether this is worth
   it.** Mike: "we'll be using it to drive our gradient fill sampling too."
   `shot.ts` fits its own bounding box with a 1.02 pad, so a pixel in the
   reference does NOT map to a point on our face. Sampling needs it to share
   our pixel fit exactly, not approximately.
3. **Shading, explicitly deferred by Mike.** `LDrawLoader.smoothNormals` is at
   its default `true`, so a faceted cylinder shades smooth while our `flat3`
   tones per facet group. The key light is a guess at LDView's `-LightVector`;
   the `0.55` ambient already matches `shade.ramp_b`'s floor exactly.
4. Part color has no override -- the render is whatever colors the part file
   names. Still true, but no longer the magenta bug it looked like; see the
   late baton.

Items 1 and 2 are done: see the late baton at the top. The slot was renamed to
`reference` there, so the migration this section warned about never came due.

## The coplanar sticker measurement is done, and `f832da6` has two regressions

**The coplanar paint-order fix redraws 87% of the sticker class**: 3,884 of
4,454 measured parts move pixels, 4,091 change paint order, median 2,740 px or
6.3% of the frame. 59 parts errored (51 timeouts, 3 GEOS, 5 killed by a
relaunch) and cannot move the answer -- 86.1% to 87.4% whichever way they fall.
`scripts/coplanar-affected.py` (`f130bf8`) is the tool; rows in `out/coplanar/`,
the 59 in `out/coplanar/retry-batches.txt`, already on studio and never run
because a peer took the tree.

**Consequence nobody has acted on: the wall's `silhouette-occt` slot is stale
for about 3,900 stickers**, several stored as blank grey discs that now draw
their artwork.

**`f832da6` fixed 35480 and broke two other parts.** Filed as
`3626bpsk-tab-under-neck-stud` and `67811-notch-through-hub-wall`, both open,
both with the in-process reproduction and both narrowings that are already
disproven. Mike's call was **leave it and file them**, not revert. The sample
was 60 parts: seams kept on 14, pixels move on 5, 2 better, 2 worse, 1 neutral.
A full-corpus bound is cheap -- `_pierce_seams` fires without rendering.

**`35480-bore-reads-flat` is waiting on Mike and nobody else.** Looking down a
bore, `max(0.0, n . L)` in `shade._axis_binned_stops` floors every bin past the
terminator and a quarter of the visible tube pins to one tone. Fixing it is a
lighting-model change that moves every render in the corpus.

**`tests/goldens/defects.toml` carries four rows written this session and is
unstaged by design.** It is Mike's file. If it is ever reverted, those rows go.


## Baton, 2026-09-07 evening: occt drops naive's decal unwrap, and the audit that follows

**Do this first: go through the naive engine's tricks and check each has an
analog in occt.** Mike's ask, and the one below is the first row of that table
-- found by reading the two call sites side by side, so the rest of the audit
is the same exercise over `hlr.py` against `occt.py`.

**`occt` hands `unwrap_decoration` an empty carrier list and throws away the
recovered ellipses; naive passes both.**

    hlr.py:523   shade.unwrap_decoration(tri_faces, analytic, proj,
                                         ellipses_out=decal_ells)
    occt.py:1621 shade.unwrap_decoration(faces + deco, [], proj)

`unwrap.py` already IS the "scrape the decal off and draw it back as one
piece" machinery Mike asked for -- it maps a decal into its carrier's
parameter space, unions it there at full precision, and re-projects onto the
exact surface, dissolving the author's faceting on the way (its own docstring:
3941p01's 36-quad panel becomes one rounded rectangle in (theta, h)). It
covers planar, cylinder and cone. On occt the analytic carriers never reach
it, so a decal can only bind to a plane OCCT happens to have built, and
`ellipses_out` -- the planar arc recovery for printed shapes -- is collected
nowhere.

**Two parts to work against, both from tonight's sheets.** `004490h`
("WANTED DEAD OR ALIVE"): the bottom line of small text draws as dashes and
dots where LDView draws letters, and the rule under it is dotted. Setting
`shade.RESIDUE_CRUMB` to 0 recovers some glyph pieces and NOT the start of the
line, so the crumb cull is a contributor and something upstream fragments it
too -- do not stop at the cull. `003428d` is Mike's named case for planar arc
recovery: an oval printed plate whose decal circles should come back as arcs.

**Tonight's landed work is `73af254`, pushed.** occt_faces built no face for
any non-round disc or ring; 2,619 of 24,591 parts carry one. All 576 parts
with a stored `silhouette-occt` render were re-rendered (`ellip-restage`, plus
a 10-part retry at MEM_GB=12 for the ones the 4GB cap killed). 523 of 576
moved: 135 changed the silhouette, which is this fix; the other 388 only
repainted inside an unchanged silhouette, which is the coplanar paint-order
fix landing, not this one.

**`out/ellip-before/` is the only copy of the pre-restage SVGs and is
untracked.** The originals were overwritten. Without it the before/after
sheets in `out/restage/ellip-sheets/` cannot be rebuilt.

Still returning `[]` from `occt_faces`, each its own problem: an elliptical
`con` (four of them are `71689`'s residual 233,860 missing px) and a skew
axis (`4609`'s 149,786).


## Baton, 2026-09-07 afternoon: what is running and what to do first

On `main`, in the shared checkout. `git log --oneline @{u}..HEAD` for anything
unpushed; nothing of mine is uncommitted.

**Do this first: measure how many stickers the coplanar paint-order fix
actually changes.** `a38e5a8`, gated to same-color pairs by `83ba303`. The
whole `4263304` family reads as fixed at HEAD and broken in the stored
`silhouette-occt` renders -- `4263304a` stored says `SF` and draws `BNSF` at
HEAD, `c` says `56` and draws `2256`, `d`'s cross is gray and draws yellow, `f`
draws one lozenge of three, `g` draws fragments of two vent panels, and
`ec01`'s far half is blank. The question is the size of that class over the
4,513 sticker parts. **Do not measure it with a census** -- paint order changes
which color wins INSIDE the silhouette and `compare-silhouette-truth` scores
`alpha > 128`. `scripts/render-hash.py` hashes the rasterized RGB under the
alpha mask and is the tool; `scripts/hlr-shell-affected.py` is the model for a
cheap in-process A/B that toggles the fix's own constant. **`brick-icons-00` is gone**, so nobody
can be asked about its A/B; its `ab-control` output is on disk at
`out/abhash/ctl-printed/` -- 2,812 parts, 2,794 ok, and 2,808 of them stickers,
which makes it the control half of this exact class. It was taken by checking
out `coplanar-control`, not by an in-process toggle, so it carries the
editable-install question: a cross-check, not an input. The branch must not be
deleted.

`4263304ec01` is the one still wrong at HEAD: the formed sticker's near flap
reads flatter than LDView's and the arrow loses part of its fill. Its own row
if anyone wants it chased.

**Two jobs were running when this was written** -- `onto jobs` for the truth.
`hlr-restage-list` (orochi, 6 shards) writes `restage/hlr-loose-faces.txt`,
the re-render list for `b350c40`; when it finishes, re-run
`scripts/hlr-shell-affected.py` over `out/restage/occt-parts.txt` with
`--log` pointed at the merged shard logs and `--out restage/hlr-loose-faces.txt`
and the resume path does the merge for you. `ldview-bake` re-bakes the LDView
thumbnails; it skips anything unchanged.

**Three other sessions share this exact working directory** and one more is in
the `defect-sweep` worktree. Stage explicit paths, never `git add -A`, and
confirm the branch before assuming it. `tests/goldens/defects.toml` is Mike's
and is permanently dirty; `lab/src/corpus/badges.ts` is `brick-icons-de`'s
badge work in flight.

## The slots lost `census-`, and the LDView gap is stickers nobody rendered

`5df13cb`. Every slot came out of a census run, so the prefix said nothing:

    census-occt        -> silhouette-occt   (strokeless; fills carry the outline)
    census-naive       -> silhouette-naive
    census-white-occt  -> white-occt        (opaque white fills, strokes drawn)
    census-white-naive -> white-naive

`occt` and `naive` keep meaning flat3 with 2px strokes -- Mike's call, against
handing those names to a different config. Both are still empty.

**A census TREE is a directory and a slot is a slot, and they used to share a
name.** The directories are all still `census-something`; `db.census_source`
now reads the facet out of the directory name and `index-census-renders.py`
keeps `TREE` and `SOURCE` apart. `renders` and `measurements` rows are
migrated and `out/thumbs/<slot>` is renamed, so nothing re-renders or
re-bakes. Anything holding a slot name -- a script, a saved URL, a lab
bookmark -- needs the new one.

**The uncommitted `labelX` change in `lab/src/corpus/badges.ts` is
`brick-icons-de`'s** -- it was launched to take over the lab's badge rendering,
which its own process argv says. Leave it alone. Two sessions guessed at the
owner before anyone read that: `ps -eo pid,command | grep '[c]laude'` prints
every session's launch prompt and settles it in one command.

**The LDView slot is complete: all 24,591 parts.** The 2,794 that were
missing -- 2,701 of them stickers -- were coverage the slot never got, not
anything refusing to draw: they render at 0.2-0.6s each, in color, artwork
intact. Filled on studio as task `ldview-fill` (112 batches of 25, 5 workers,
about four minutes), fetched, indexed, and the thumbnails re-baked. Four parts
(`11055df1`, `11244p05`, `11408p03`, `11477d0u`) had a database row pointing
at a file that was gone, so they were not in the missing list either; drawn by
hand and now present.

**`census-ingest.sh` rebuilds `corpus.db` every 900s and it is the authority.**
It rebuilt three minutes after the hand ingest and replaced it, keeping the
24,002 files that were on disk when its scan started and dropping the 589 that
the final fetch delivered mid-rebuild. Nothing was lost -- the files are the
truth and its next pass indexes them -- but a hand ingest races it, so either
index into it or wait a pass and check, rather than trusting a count taken a
minute after a swap.

## Defect sweep, 2026-09-07 midday: the borehole class closed, and where the rest stand

`b350c40` closes "something occluded is drawn anyway" on occt. **HLR reads a
face's orientation once the faces are connected in a shell and lets a
back-facing one occlude nothing** -- and `build_shape`'s sewing leaves an LDraw
part inward, so its own front faces stop hiding anything. 79306-f1 drew 3 LDU
of its bore's limb straight across the end annulus that hides it; ray-traced,
every point of that run is occluded, and the run stops exactly where the outer
wall takes over. `hlr_edges` now hands HLR `_loose_faces(shape)`, the same
faces in a compound. **Reversing the shell fixes 79306-f1 too, and so does an
oriented solid; neither generalizes** -- both need a closed volume, which a
cracked part is not.

Closes `79306-f1-far-end-should-be-hidden`, `4913-hole-in-base-shows-through`
and `14653-f1-left-hole-should-be-invisible`; takes the two arcs that cut
across 96904's recess floor, one stray arc off 53119's base ring, the
scallops off 3062b's stud collar and the crescent sliver out of every one of
3894's Technic holes. Outline and shaded alike, each read against LDView.

**A differing SVG is not a moved drawing here** -- this change reorders
elements, so 11090 and 59443 differ byte for byte and rasterize identically.
Rasterize and diff before crediting it with anything.

**Bounded on 137 sampled library parts: 44 differ in bytes, 29 move a pixel,
and not one moves for the worse.** 15 of the 44 rasterize identically. Of the
29, 26 lose strokes; the 2 that gain one -- 44302a and 5091 -- gain it where
new occlusion splits a run in two. All 29 were rendered and looked at: the
crescent inside a bore, the scallop over a stud collar, one big phantom
ellipse inside 77813's ring. No errors, and no measured cost in time on either
side. Job `01a6b72d`, task `hlr-shell-ab`, still grinding on 71986 (an 11L
ribbed hose, slow on both sides) when this was written; the remaining 22 parts
add nothing the first 137 have not said.

`59443-a-strip-along-the-bottom` reorders its SVG under the fix and is pixel
for pixel identical, so that row is untouched.

**4070 is byte-identical under it and its verbal description is wrong.**
LDView's "hexagonal recess" is `-AllowPrimitiveSubstitution` drawing the r=4
`4-4cyli` at low curve quality; the innermost ring is a real circle, the
`stud2a` collar's inner rim. What ours actually misses is the recess behind
it -- nothing at all is drawn inside the collar bore where LDView shows wall.

### The re-render list, and how to get one for the next engine change

`scripts/hlr-shell-affected.py` names the parts `b350c40` moves without
rendering any of them: HLR twice a part, shell against loose faces, visible
edge sequences compared, 0.3s against up to 40s for two renders. Against a
full render A/B of 160 parts it caught all 49 whose SVG changed and named 13
more that did not -- a superset by design, because a wasted re-render costs
seconds and a missed one leaves a stale drawing on the wall. Its output is
`restage/hlr-loose-faces.txt`, and it feeds

    .venv/bin/python scripts/build-render-store.py \
        --list restage/hlr-loose-faces.txt --sources occt --force

**Compare the SEQUENCE, not a sorted set.** Sorting first looked like the
honest comparison and missed 9 of 33 parts whose pixels move: the stages under
HLR read ops in order, so the same edges in a different order still trace
differently. That is the same trap as reading a byte diff as a moved drawing,
from the other side.

### 2310 and 39789 are confirmed and neither is a hidden-line miss

Both were ray-tested against the shape occt itself builds, with
`IntCurvesFace_ShapeIntersector` and the projector's own view direction --
**HLR's answer is right for that shape in both.** So the disagreement with
LDView sits upstream, in which surfaces reach HLR at all, and no visibility
rule will move it.

- `2310` -- naive draws it stroke for stroke the same, so it is not an occt
  fault at all. `compare-silhouette-truth` gives 0px missing against the
  part's own triangles, so our outline is exactly our geometry. What LDView
  shows is a flat wall where both engines draw a half cylinder: the r=6
  circle at (0,12,0), which is outside the material in every direction tested
  (every ray count even). Its filed engine list should say `naive` too.
- `39789` -- occt alone draws four ~85-degree arcs of the r=8 recess rim at
  each of the three axle holes, curving across the stud in front. naive draws
  none of them and LDView shows none. Ray-tested, 34 of 36 samples of what
  occt draws are genuinely clear to the camera in occt's shape, and the 2 that
  are not sit at exact tangency. The lead is the occluder set: compare what
  `occt.build_shape` holds against `primitives`' occluders for this part.

### The constant stroke width is the biggest remaining cause, and it is already filed

Rendered at `--line-width 1 --silhouette-width 1` against the 2 the config
ships, all shaded, all read against LDView:

**`38317-left-stud-shading-is-very` is that and nothing else.** At 2 its two
studs are solid black lozenges -- four `#000000` pockets out of seven fills in
the SVG, the junction-lens inking filling what the strokes leave -- and the
right one carries black bars across its wall. At 1 both are clean rings. It
is not a shading fault; re-file it under `3832-doubled-stud-ellipses` /
`65068-studs-drowned`, on occt.

`96904`'s fat slot and `96910`'s heavy insets lighten at 1 and still sit
wider than LDView's hairline, so they are that class plus something else.
`39789`'s bracket arcs are unchanged at 1, which is the other half of the
ray-test finding above: they are real geometry, not ink.

**The class reaches both engines and every part small in its own frame**, and
the filed measurement (3832) is naive-only and from before the switch. Fixing
it means scaling the stroke to the drawing rather than pinning it at 2 output
px -- which moves every render in the corpus, so it is Mike's call, not a
session's.

### Every occt row, rendered at iso and read against LDView

Confirmed, still open, worst first:

- `49492-occt-deletes-several-extruded-segments` -- **the crook is barely
  drawn**: a thin malformed loop where LDView has a fat smooth hook. The part
  is `t16o`/`t16i`/`t04o`/`t04i`/`t16q` and nothing else round;
  `occt_faces` handles `edge`/`cyli`/`con`/`disc`/`ring` and no torus, so all
  of it falls to tessellation. Same for `3484-occt-handle-missing-arcs-extra`
  (its fork is drawn straight-sided, cavity gone) and
  `35485-ring-is-broken`, both of which are `s\*s01` subfiles plus a `cyli`.
  Analytic torus is the shared answer and it is a feature, not a fix.
- `2310-crap-on-darkest-face-and` and `39789-occt-has-issues-with-top` --
  both confirmed, both diagnosed above; neither is a visibility fault.
- `92692-joint-where-front-tube-meets` -- the tube/ring joints read as
  separate capped cylinders.
- `96904` keeps its slot drawn far fatter than LDView's hairline; the annulus
  itself is present and always was.

Shaded-only, so `--shade-style flat3` is needed to judge them and an outline
render says nothing. All three now rendered that way. `38317` and
`96910` are the stroke-width class above. **`35480` is FIXED by `f832da6`,
and the earlier reading of it here was wrong** -- absorb never ran on the
part. Its two fangs were a bore drawn where it is buried inside the plate:
UnifySameDomain merged the stud's `stud2a` with the `4-4cyli` continuing below
the plate top into one face straddling that plane, and `order_faces` gives a
pair one bit. `_pierce_seams` keeps the seam. Buried-bore ink on the plate top
is 0.00 px^2, against 605.17 for the lobe and ~42 for the limb fangs;
`debug/35480-pierce-seam/verify.py` reprints those against the tree as it
stands. Diagnosed independently by two sessions.

**What it does NOT close: `_refine_order_clips` is one-directional.** It hands
back area a face wrongly lost and there is no pass that takes away area a face
wrongly kept, so any other cycle break that drops a constraint still leaves
ink with nothing downstream to remove it. No part shows it right now, so it is
here rather than in `defects.toml`.

**Two rows filed off the back of it, both `35480`, both open.**
`35480-bore-reads-flat` is the one that needs Mike: looking down a stud the
tube has no depth because `max(0.0, n . L)` in `shade._axis_binned_stops`
floors every bin past the terminator, and looking down a bore puts the
terminator mid-span. Fixing it is a lighting-model change and moves every
render in the corpus, so it is his call, like the constant stroke width --
check a Technic pin hole first to scope it. `35480-wall-fill-hairline` is the
visible fill-fragment seam on the plate's outer wall; `f832da6` moved it one
pixel without touching it, which is what makes it worth a row.

`11090-curved-lower-face-in-occt` and `11090-hand-at-top-is-missing` are
`9fdfb72`'s alone (the sheared cross-section), pixel-identical under this fix
by both sessions' measurement, and belong to whoever filed that commit.

`53119`'s two ticks on the dome survive. Its banding half closed overnight.

## The badges: 1 and 2 are landed, the wall is still a hand-written paint loop

`f721151`. The three defects Mike reported had one cause and two of them are
gone.

**The marks are path data now.** All twelve live in `lab/src/corpus/markShapes.ts`
as SVG path strings with a fill/stroke/alpha spec; `badges.ts` fills them into
a canvas and `BadgeSwatch.tsx` emits them as `<path>`. **Nothing in the set is
allowed to be a draw call again** -- that is what put a rasterizer behind the
legend. Two escapes are declared rather than baked, and both are load-bearing:
technic keeps a `transform` because a shear thickens a stroke's pen and baking
the shear into the endpoints would not, and the sticker's peel keeps `punch`,
which is `destination-out` on the canvas and a mask in the DOM.

**The Legend, `tags.tsx` and the Lightbox status are HTML.** `BadgeSwatch`
renders a CSS stadium with the mark as inline SVG; `labelX` is gone from that
path entirely. The peel's hole is a CSS `mask-image` with two layers and
`mask-composite: exclude`, because what it cuts is the field, which the disc's
`<svg>` does not paint.

**The misaligned text was `measureText`, and it is fixed on the canvas too.**
`actualBoundingBoxAscent` is reported FROM the current baseline, and
`drawBadgeDirect` measured the label under `middle` and painted it under
`alphabetic`. Measured on the render, not on the formula: the word sat 7.0
device px high on a 17px badge and 18.0 on a 44px one -- a constant fifth of
the badge, which is why it looked like a fixed offset at one size. Measuring
under the baseline it paints on brings the canvas to within 1 device px of the
HTML. **The earlier note that the arithmetic was provably exact was measured
with the default baseline in force, not the one the code sets.**

**A/B, in process, both paths from one set of badge records:** nine of twelve
marks are byte-identical on the canvas; the other three (archive, minifig's
eyes, the sticker's cap) differ only in antialias coverage where a rect or an
arc now rasterizes as a path -- 185 px of 756,000, worst channel delta 47.
A moved shape would read 255 where white ink meets a gray field.

Also landed: the scratch canvas is allocated at dpr, which is what made the
sticker badge alone render soft; `Path2D` objects are kept per path string
rather than reparsed for every badge on a wall paint.

### Next: the wall's paint loop becomes weasel's scene, on `wall-scene`

**Branch `wall-scene`, worktree `.claude/worktrees/wall-scene`.** Both exist.
Mike asked for this one off the shared tree because four other sessions are in
`/Users/mike/src/brick-icons` and the wall is the file they are most likely to
touch. Run `npm install` in the worktree's `lab/` before trusting a test run --
a symlinked `node_modules` shares `node_modules/.vite`, and a stale cache there
serves modules from the wrong tree with no error.

`Wall.tsx:594` is a bare `<canvas>` with a hand-written renderer; the lab
imports weasel only for viewport math (`worldToScreen`, `zoomAt`, the drag and
pinch actions). `@weasel-js/core` exports `createNode`, `ContainerNode`,
`ImageNode`, `LeafNode`, `drawText`, `renderSceneToCanvas`, `registerCanvas`
-- **`grep -rn "renderSceneToCanvas\|SceneNode\|createNode" lab/src` still
returns nothing.**

**Mike wants old against new benchmarked, and that decides the shape of the
work: the hand-written loop stays, behind a flag, until the numbers are read.**
A sequential A/B measures the box and not the change -- that is already filed
twice in this repo, once at 36x against 18x for the same commit and once at
0.90x on a peer's machine. So the two renderers have to be alive in one process
and interleaved, alternating paints rather than running one suite then the
other. Deleting the old loop first makes the measurement impossible to take.

What to measure is a full wall paint in ms, at a fixed corpus, cell size and
camera, across the zoom levels that change what gets drawn (thumbnails, then
badges and captions, then vector). Report one line per paint as it runs; a
silent harness is indistinguishable from a hung one.

**One thing the new renderer must not give back:** badge marks are path data
now, and `badges.ts` keeps one `Path2D` per path string rather than reparsing
about thirty of them for every badge on every paint. `drawText` is the reason
to do this at all -- it is where the baseline arithmetic belongs -- but a scene
node allocated per cell per frame would cost more than the loop it replaces.

**Look at the badges at `/badges.html`, not at a description of them.** It
draws every badge as HTML at four sizes on a light ground and a dark one, the
real `<Tags>` row, the status pills, and the canvas sheet underneath. The
sticker's peel is a hole, so it is invisible against a ground its own color --
that is what the two grounds are for.

## 2026-09-07 late morning: coplanar paint order, and an A/B the census cannot run

Merged to `main` (see `git log --oneline --first-parent -8`): the coplanar
paint-order fix, an RGB render-hash sweep, an orthographic reference renderer,
cmd-0, and `DEVELOPING.md`. Branches `coplanar-order` and `ortho-reference` are
merged and disposable. **`coplanar-control` is not** — see below.

**Stickers lost half their artwork to the paint sort.** `shade.order_faces`
skipped every coplanar pair with `continue`, adding no ordering edge, so the
ready-heap's mean-depth tiebreak decided. A decoration blob on a tilted face has
a mean depth that lands either side of its background's, so artwork in the far
half sorted behind its own background and vanished — Mike's "it works on exactly
half". Measured, mean depth contradicts file order in 7 of 12, 5 of 7 and 1137
of 2195 coplanar pairs on 6155286u, 6148328ak and 6177969acc01. The fix orders
coplanar pairs by list index, which is file order because `_with_decoration`
appends decoration last, and LDraw draws decoration after the surface it sits
on. 6148328ak gets its red border back; 6177969acc01's checkerboard resolves.

**The census cannot see a change like this, and this is the load-bearing
decision of the session.** `compare-silhouette-truth` builds `ours` as
`alpha > 128`. Paint order changes which color wins *inside* the silhouette,
never whether a pixel is opaque, so a full census would have returned
near-identical numbers whether the fix was right or catastrophic. Mike asked for
a census pass; what is running instead is `scripts/render-hash.py`, which hashes
the rasterized RGB under the alpha mask. Do not "correct" this back to a census.

**The A/B is half done.** `ab-control` (job `edbad6eb`, studio, deadline 7:06PM)
sweeps all 8235 parts at the pre-fix revision, into `out/abhash/control`, with a
fetch stream running. Still owed: sync the fix revision and run the same sweep
as `ab-fix` into its own directory, then diff the shas — the parts that differ
are exactly the parts whose drawing moved.

The two revisions must differ **only** by the fix. `coplanar-control` is
`f41a962` plus the sweep script and nothing else; the fix side is `f41a962` plus
those plus the one `shade.py` hunk. Do not sync `main` for the fix run — `main`
carries 23 other commits since `f41a962`, several of them engine changes, and
using it conflates them into the diff. Keep `coplanar-control` until the A/B is
read.

**The goldens are green, and the earlier red was mine.** The first version of
the coplanar rule applied the index tiebreak to *every* coplanar pair, which
also reordered two faces of the same body — `3005`'s stud wall and the top face
it stands on are coplanar where they meet, and index order painted the stud
under the brick. That broke
`tests/test_occt.py::test_the_stud_paints_over_the_top_face_it_sits_on` and
drifted `outline-flat3__3005`; `brick-icons-c6` caught the unit test. The rule
now fires only when the two faces carry different colors, which is what makes
one decoration on the other and the only case where LDraw's emission order is
an instruction about paint order. Sticker renders are unchanged from the broad
rule; goldens need no re-freeze.

**LDView stays.** Mike said "we're ripping out ldview" and then reversed it an
hour later: leave it in so the new orthographic renderer can be compared against
it. The new one (`lab/shot.html`, `lab/src/shot/shot.ts`,
`scripts/shot-sink.py`) is merged but unfinished — the key light is a guess at
LDView's `-LightVector` rather than the ortho path's own `--light` convention,
there is no part-color override, and it has no `db.SOURCES` slot, so it is not
a wall column yet. It works: one browser draws a list in one WebGL context.

**Mike named a fourth case of "occluded thing drawn anyway", verbally, so it is
in no defect row: 4070.** Its icon draws three concentric circles at the bore —
collar outer edge, bore mouth, and an innermost ring that should not be a circle
at all, because the bore interior is the hexagonal LDraw recess and its far
geometry sits behind the near wall. He said it generalizes: "there are lots of
cases where there's a borehole somewhere that we're not properly occluding".
Worth testing against `79306-f1`, `4913`, `14653-f1` and `59443` as one fault
rather than four. Note the older finding that 4070's *dropped ledge edge* is an
HLR visibility misjudgement with 0 ABSENT edges — that is the same stage failing
in the other direction, culling what it should draw.

**Queued and unstarted:** Mike reports the translucent renders are "too fancy
and are culling surfaces that need to be rendered now because everything needs
to be rendered in this mode". Nothing has been looked at.

**cmd-0 is unverified by test.** It now clears `camInitialized` so the zoom
level resets and not just the camera. jsdom does no layout, so the refit yields
an identical camera object, neither branch of the level effect runs, and a test
written against `pickLevel` or `levelFor` passes with the fix reverted. It needs
a real browser or nothing.

## 2026-09-07 midday: a sheared cross-section is an ellipse, not a reject

`9fdfb72`, on occt. `frame()` lumped two unrelated defects together and
dropped both. They separate cleanly:

- **A skew axis** — the axis column leaves the cross-section plane — really is
  unrepresentable, because there the axis is the extrusion direction. Still
  rejected. 18% of parts carry one; 10126's oblique cylinders are the open
  question, unchanged.
- **A sheared cross-section** — `u` and `v` not square to each other, axis
  fine — is an exact ellipse, because a linear map sends a circle to one. It
  is now diagonalized: the singular values of `[u v]` are the semi-axes,
  and `frame()` returns a ninth element, the phase that keeps the sector where
  the part put it. Drop the phase and 11090's quarter swings 135 degrees.

11090 is the part that showed it: its tube wall is two `1-4cylo` at 89.2
degrees. Rejected, the wall reached the kernel as **neither a face nor
triangles** — `hlr.flatten` recurses into a subfile only when
`primitives.from_ref` does *not* recognize it, so a substituted primitive that
then builds no face leaves nothing at all. The base drew as a hole with the
bore floating inside it. 51482 also loses a hidden edge that was leaking
across its knurled boss.

538 primitives across 52 of 800 sampled parts were rejected for shear alone,
so this reaches roughly 1,600 parts. No specimen carries one, which is why the
corpus never saw it — and also why the corpus cannot guard it. **11090 is
worth adding to `specimens.txt`**; nobody has, because freezing while the gate
is red would tangle it with whatever is red.

**The `=full` gate is red on 31 rows, not one.** Every one is a naive-engine
row (no golden combo passes `--engine`), so occt work cannot move them and
this is drift from naive-side changes that landed without a re-freeze. The
list: `outline-flat3__` 3001, 3005, 3020, 3024, 3040b, 3040bp08, 3068bp00,
32062, 3649, 3673, 3941, 3941p01, 3942bp01, 3960, 4019, 4070, 4589, 4740p03,
50950, 6143, 6589, 87087, 99781; `outline__` 3001, 3941, 3942c, 4589, 6143;
`wireframe__` 3001, 3941, 4589. Whoever re-freezes owns deciding whether each
is an improvement.

**11090's second defect is real and untouched by this.**
`11090-curved-lower-face-in-occt` is the base, closed. `11090-hand-at-top-is-
missing-a-curve-too` is the clip, and it is a different fault: **in the clip
region occt draws 3 arcs against naive's 7**, unchanged by the fix above (3
either way, 8 pixels of antialias). The one to look at runs the length of the
clip's right lobe — the limb where its 225-degree cylinder turns away.

Count arcs by region on this part, never over the whole drawing. Whole-part it
reads 3 against naive's 8, which looks like the clip gap and is not: the fix
above takes occt's base arcs from 5 to 0, and those 5 were bore limbs only
visible through the hole in the wall. Naive draws 1 base arc there, so the
base is a separate 1-arc gap, the short curve at the collar.

`tests/test_occt.py::test_the_stud_paints_over_the_top_face_it_sits_on` fails
at HEAD with nothing applied (`assert 12 > 13`) — it belongs to the coplanar
paint-order thread above, not to this.

**Diff renders composited onto white.** A `--shade-style none` SVG has a
transparent ground, and resvg leaves the RGB under it at zero, so
`Image.convert("L")` reads the whole frame as black and every diff comes back
0 changed pixels. Two comparisons here read as perfect agreement that way and
were 1040 and 2598 pixels once composited.

## Overnight defect sweep, 2026-09-07: what is fixed and what the rows are lying about

Mike asked for a night on `tests/goldens/defects.toml` and the census's failed
parts. Branch `defect-sweep` (pushed, `origin/defect-sweep`) holds two commits
off `84b1706`, both a clean fast-forward onto `main`; `brick-icons-11` was asked
to merge them, because `main` is checked out in the shared tree and a worktree
session cannot move it.

- `d8181bf` **GEOSException is fixed.** `shapely.clip_by_rect` is GEOS's fast
  rectangle clipper and does not check its input: handed a polygon carrying a
  zero-area interior ring it builds a 3-point LinearRing out of that hole and
  throws, on input GEOS itself calls valid. 813c03-f2's fill carries a
  three-point hole of area 4e-13. `geom2d.window()` falls back to intersecting
  with the box, and shade's four `clip_by_rect` sites go through it. It is
  deliberately NOT the module's `_only_area` intersection — one caller windows a
  MultiLineString, and stripping that to empty is a wrong answer, not a safe
  one. Reachable only where the old code raised. 813c03-f2 draws its rails,
  sleepers and uprights correctly now.

- `0a39ae8` **Gradient banding is fixed, and the filed cause was wrong.** The
  linear path emitted a stop per facet through `style.ramp(nv)`, so two facets
  at nearly the same offset and opposite azimuth wrote two tones and the run
  ALTERNATED between them. 44300's chamfer band: 67 stops, two colors, hairline
  stripes across the fillet. `curved-surface-gradient-banding` proposed "merging
  equal-color runs"; that would not have touched it, because the tones alternate
  rather than repeat. `_axis_binned_stops` bins by offset, averages BRIGHTNESS
  in the bin and ramps once — exactly what the radial path already did. 44300 is
  now 10 stops over 4 tones and one flat surface; 7037's rounded face loses its
  striping. Cylinder-wall ramps are unchanged to the eye at 6x (3062b, 3005),
  and a unit test pins a monotone sweep against being flattened.

  Closes `7037-gradient-banding` and `curved-surface-gradient-banding`, and the
  shaded half of `53119-occt-has-a-bunch-of`. Its stray lines are untouched.

### `outline__3673` was stale, not broken — and the gate is why nobody knew

Resolved and re-frozen in `145c345`. It read as a naive regression: an arc and a
subpath gone from the strokes-only combo, which is the one that exists to catch
that. Bisected over 323 revisions, eight steps, with the freeze of that single
case as the test — first bad commit `1d0450b`, "run the orphan cull on the occt
path, and drop floating islands". Rendered either side, the dropped run is one
2-output-px dot on the pin's barrel: the rule working, on exactly the case it
names. The drawing is better without it.

**The bookkeeping is the finding.** `BRICK_GOLDENS=1` freezes 3005 alone, so
every other row in `hashes.txt` is decorative until someone runs `=full`. For
three days nobody did, and the corpus described a pre-`1d0450b` engine.
**`=full` is the only run that bounds a `shade.py` or `hlr.py` change**; a green
`=1` does not, and should not be cited as if it did.

**The island threshold has room on both sides.** It is relative — a run under
1.2% of drawn extent goes whatever its kind — so the parts it can reach are
those whose real features are small against their overall size, and a pin is the
worst case. Instrumented and swept over all 22 specimens on both engines, 133
candidate islands: the three dropped are 1.077% (3673 naive), 0.902% (3941p01
occt) and 0.585% (6589 naive); the smallest one KEPT is 6.988% (99781 occt).
The threshold could sit anywhere between 1.1% and 7% and change no decision on
this corpus. That bounds the specimens, not the library — a census-scale answer
needs the same counter and a fleet run.

`tests/goldens/defects.toml`'s uncommitted block is **Mike's**, not any
session's: `brick_icons/lab/defects.py` rewrites the whole file on every filing
from the lab UI. Do not commit it.

### The split-arc class is a naive-only defect, and occt already draws it right

Started, not finished. `4524-ring-whole-circle` / `27448` / `30152a` are filed
`engines = ["naive"]`, and an LDView A/B at iso says that is the whole story:
naive draws 4524 as a phantom raised collar — four concentric ellipses, the
bore's bottom rim nearly whole and offset well below the top rim — where LDView
has a flat plate whose hole shows one thin crescent of far inner wall. occt
draws it essentially as LDView does. Since occt is the engine of record, this
class is worth much less than three filed entries suggest; the entries predate
the occt switch. Picture is on the slopboard, `brick-icons` zone.

Naive's arc ops for 4524: two full ellipses at cy 414 (the top face's bore rim
and outer rim — correct, that face is wholly visible) and partials at cy 500
(146 deg) and cy 580 (261 deg). So `dedupe_segments` is not unioning spans into
a whole circle; the underside rims survive occlusion they should not, and the
"whole circle" reading in the entry is a symptom rather than the rule. Anyone
picking this up should re-file it against what the A/B shows, or close it as
naive-only.

**The one thing both engines get wrong is a stray tick inside the bore** — a
short mark across the hole on 4524, on naive and occt alike. That is the same
shape as `30152a-annulus-dots`, which was deliberately filed apart from the
split-arc entry on the same part. That separation looks right, and the tick is
the part of the class that survives the engine switch. It is the piece worth
taking.

### The census's failure rows are stale, and "stale" is not "fine"

Latest run per part, on occt: TimeoutError 413, ProcessDied 243, TypeError 29,
LinAlgError 4, ValueError 3, RuntimeError 2, GEOSException 2.

All 29 `TypeError: coordinate list must contain at least 2 coordinates` rows are
build `830.557ae4d` and the crash is gone. **Do not read them as clean.**
Re-running them at HEAD under a 120s cap: 2393, 4273a, 32208 and 15092 draw,
while 15461, 18942, 19086, 19159 and 28578 now hit the TIMEOUT instead. The
crash became slowness on at least five. Same shape as `6177970ec01`'s
ProcessDied: re-derive a failure row before quoting it.

Also verified healed at HEAD: the three `ValueError` stickers (4221407f,
4510086c, 6015425b) by `c673dd3`, 6342851a by `b5b2694`, 5241, 2976c01 and
72632. Still failing: 41896c01 and 72632c01/c02 on time, not on a crash.

## Read first, 2026-09-07 early: occt only, and where the wall stands

**occt is the engine from now on**, until Mike says otherwise. Say "on occt" in
any report so a naive number is never mistaken for the current one.

**Several sessions share this exact working directory** -- `ListAgents`, or
`node ~/.claude-msb/skills/pass-the-baton/baton.mjs successor --since 0`, for
who is here right now; the roster turns over hourly, so do not trust a list
written down. Same tree: their uncommitted edits appear in yours and
`git switch` moves the branch under all of them. **Stage explicit paths; never
`git add -A` or `git commit -a`.** Confirm the branch before assuming it.
`git log --oneline @{u}..HEAD` for what is unpushed; `git status --porcelain`
for whose work is in flight.

**Vitest does not typecheck, so a green suite is half an answer.** Run
`npx tsc -b --noEmit` in `lab/` as well. `main` was red on
`lab/src/corpus/Lightbox.tsx` for a while tonight and is clean again as of
`931b342` -- the point is the habit, not that one break.

**Nothing of mine is in flight.** Every change described below is committed
and pushed.

**`tests/goldens/defects.toml` is dirty because the lab writes it, and it is
Mike's file, not a session's.** `brick_icons/lab/defects.py` holds
`DEFAULT_PATH = tests/goldens/defects.toml`, and the `add`/`update` routes
write the whole file straight back to disk -- so every defect filed through the
lab UI lands there uncommitted. Three sessions in one night each read those
lines as a peer's work in progress and stepped around them. Nobody should
commit that file but Mike. If you have a correction to an entry, make it in the
tree and say so; do not stage the file to carry it.

**`corpus.db` and `out/thumbs` are rebuilt and current, and neither is in
git.** They already hold the sticker renders and the ldview slot, so a fresh
ingest buys nothing -- and `scripts/census-ingest.sh 900` may be looping in
another session, which is the one thing not to race. Check `pgrep -fl
census-ingest` before starting one.

**The `naive` render store is gone on purpose** (`6078305`), at Mike's ask. All
49 of its parts are drawn by census slots too, so it covered nothing on its
own. It stays in `SOURCES` and `_CANONICAL`, so with no rows it just stops
being listed. It is a committed deletion, not lost files:
`git checkout 6078305^ -- renders/naive` restores all 49. A `git ls-tree HEAD`
coming back empty is what a committed deletion looks like, not proof the files
were never tracked -- that reading cost a peer a false alarm.

**Every sticker draws now, and the last five were three separate faults.**
`43e09bd` and `cdb54ee` built the undeclared-edge fallback and took the
2,701-part bucket to 2,695. `c673dd3` and `b5b2694` finish it. All five were
rendered and looked at: each draws its plate outline, no facet cloud.

- `4221407f`, `4510086c`, `6015425b` -- `ValueError: need at least one array
  to concatenate` out of `cull_orphan_runs`. OCCT's entire visible edge set
  for each is two 0.22 LDU stubs, the plate thickness seen edge-on at the far
  left and far right. They sit at opposite ends of a 276-314 LDU bbox, so the
  ghost length lands at 0.55-0.63 and no op clears it; `real` came out empty
  and `np.vstack` had nothing to stack. The cull only ever removes, so with no
  stroke graph it now returns the segments untouched.
- `6342851a` -- "produced no edges". A `box5-12` plate with 8,888 artwork
  triangles coplanar on its top face and two type-2 lines drawn along the
  print. UnifySameDomain merges all of it into 6 faces, so both lines land in
  the INTERIOR of one and match none of HLR's 9 visible edges. **A declaration
  only counts where OCCT has an edge to hang it on**, so the fallback's guard
  is now that nothing was drawn, not that nothing was declared. This
  deliberately reverses `cdb54ee`'s "a real type-2 and still nothing is a
  different fault and still raises" -- 6342851a was the only part in the
  census on that row (5241, the other, has drawn since `43e09bd`) and it is
  not a fault. Restore the guard by putting `and not out.get("2")` back on
  `occt.visible_segments`'s fallback line.
- `6177970ec01` -- nothing wrong with it. Renders in 90 s at 823 MB peak. Its
  `ProcessDied` row is exactly the stale-row trap below: collateral from a
  pre-`18310b7` runaway that named whichever part held `.inflight`.

Both fixes are byte-safe by control flow, not by sampling: each branch is
entered only where the old code raised. (`43e09bd`/`cdb54ee` were measured by
instrumenting `occt._undeclared_ops` -- a byte-diff against a worktree does
not work here, because the editable install beats `PYTHONPATH` and both sides
run HEAD.)

## The dashboard now says where the time goes and what it costs on disk

Two things Mike asked for tonight, both landed and pushed. `git log --oneline
@{u}..HEAD` for what is unpushed; the commits are `a11741a` (phases),
`9f9282b` (footprint) and `2d25603`.

**A phase records under the path of the phases open around it**, and a
parent's time now INCLUDES its children -- `render/geometry/engine/hlr`. The
nested-subtraction the old accumulator did is gone with it: a level's leftover
is `parent - sum(children)`, worked out once when the tree is read. That is
what lets a seam be added at any depth without redefining the band above it,
which was the whole reason `geometry` had stayed one number.

- Seams are `flatten`, `repair`, `arcfit`, `engine`, `cull` under geometry,
  and `build_shape`, `hlr`, `loci`, `faces`, `face_polys` inside the engine.
- **The OCP import is 0.783s, paid once per process** by whichever part a
  worker draws first, and unnamed it read as that part's geometry -- 78% of
  it on 3001. It is its own phase now. Read it as a per-batch constant, not a
  per-part one.
- **Legacy rows all sit directly under `render`**, including `decoration`.
  It runs inside `geometry`, but the old accumulator subtracted nested time so
  a legacy `geometry` does not contain it. Nesting it where it runs would read
  that exclusive number as inclusive and take the same tenth off `render`'s
  leftover twice. `stats.LEGACY_PATHS` is where that decision lives.
- Storage did not move. Same `measurements.phases` JSON, keys gain slashes.

**The tree is shallow until r7 lands.** Every row carrying a breakdown when
this was written predates the change, so the wall draws `fill` and `geometry`
as siblings with nothing under them. `brick-icons-1c` relaunched the overnight
occt census as **r7, job `4b141c6f`, at `2d256033`** -- with the
instrumentation, 12h deadline -- so those rows will carry nested paths. They
verified 3001 through `census-batch.sh` on studio first: 14 slash-keyed
phases, and the same measurement r6 gave (missing 0px, extra 14584px, 99th
0.45px), so the geometry is untouched and the two runs stay comparable on
everything but the tree.

**The footprint section counts size on disk, as `du` does** -- the bakes are
303 MB of bytes against 615 MB of blocks, because a 32px thumbnail is mostly
block overhead, and two cells measured differently cannot be compared.
Per-slot render sizes come from `renders.path` in the database rather than a
directory walk, so they count exactly what the wall can reach and follow an
ingest without any change. It is its own route with a five-minute memo:
`/api/corpus/stats` re-polls every few seconds while a census is open and
walking `out/` takes about seven.

**The lab API has no `--reload`.** Anything server-side needs
`pkill -f "brick_icons.lab --port 8792"` and a relaunch before you can see it.
It is a background process, shared with the other sessions here, so say so
when you bounce it.

### The C-grip filled solid because a ring was judged on a column it never reads

`b0c5d85` closes `3820-c-grip-fills-solid`. Every vertex of a `ring`, `disc`
or `edge` sits at local y=0, so the matrix's axis column is not their geometry
-- and `occt.frame()` rejected them anyway when it was not square to the other
two. 3820 caps its grip with two `2-4ring2` whose axis column is 14 degrees off
the ring's own plane, so both fell back to tessellation and the grip filled
solid with no inner rim. Those three kinds are now judged on `u . v` alone and
take `u x v` as the axis. **`cyli` and `con` still fail on any shear** -- there
the axis IS the extrusion direction and a skew one is a real oblique surface
with no exact counterpart.

**It is a wide change, not a narrow one.** 4,479 of the library's 24,591
parts carry at least one such primitive -- 18.2%, a median of 6 each, 43,768
in all. 2,169 of those parts are printed, so 2,310 are in the engine loop
today.

**A/B the change in-process, never against a census render.** Setting
`occt.PLANAR_KINDS = ()` before a render restores `frame()`'s old behavior
exactly, so one process draws the before and another the after -- a worktree
cannot, because the editable install beats `PYTHONPATH` and both sides run
HEAD. Read against its census render, 32054 looked like this fix turned a
near-solid black blob into a clean shaft; A/B'd, it is the same drawing either
way and something else on main had already fixed it. `b0c5d85`'s message
claims it and is wrong. 3820 A/B's exactly as advertised.

**98642 is the second case and it A/B's.** A minifig torso carrying two 3820
hands: with the fix off its left hand is two disconnected slivers floating in
space, with it on the hand is a C-grip ring. Missing area against LDView goes
17,947px in 1 component to 4,905px in 2 -- the component count RISES because
what was one missing blob is now the two thin slivers either side of a drawn
ring. Numbers from `scripts/compare-silhouette-truth.py`'s own scoring at
default stroke widths, so they are comparable to each other and NOT to a
strokeless census row.

**That comparator gates coverage, not tone.** `ours` is the alpha channel
thresholded at 128, so a fill going from one flat gray to a lit band does not
move it at all: 3820 scores missing 0px both with the fix and without, while
the picture is the whole defect. Use it to catch a hole appearing, never to
decide whether a fill got better. Of the 39 affected parts swept, the only one
whose coverage moved is 98642; 4600, 32054, 41334 and 35485 score byte-identical
with the fix armed and disarmed, 41334's 188,496px in 23 components included --
that one is a pre-existing defect this does not touch.

**`2531` and `u9543` have no rejected frames, so this did not touch them**, and
both already drew their open ring correctly. The defect entry grouped them with
3820 and that grouping does not hold -- the discriminator was never openness,
it was the skew axis column.

**The naive golden gate says nothing about an occt change.** `hlr.py` imports
`occt` only inside the `engine == "occt"` branch, and
`test_frozen_hashes_still_reproduce` says in its own comment that it holds the
naive engine still. `BRICK_GOLDENS=1` also passes `--only 3005`, so the fast
mode is one part. Cite `=full`, or cite `tests/test_occt.py`.

### The translucent slot is rendering, and `onto` has four traps in a row

**Mike said do it.** `translucent-occt` over all 8,235 census parts is running
on msb-uai as task `translucent-full`, job `271b71e2`, 6 workers, deadline
18:07. A fetch stream pulls into `renders/translucent-occt/`. `--opacity 0.5`
was already declared by `0faba98`; nothing about the drawing needed writing.

**`0bc8dd3` gave the store the runaway guard it never had.**
`build-render-store.py` built its `Runner` with `isolate=False, mem_gb=0`, so a
store run had `--timeout` and nothing else -- and that is `signal.setitimer`,
whose handler runs only between bytecodes, so an occt render inside one OCP
call ignores it and keeps allocating. It now passes `isolate` and an 8 GB cap,
matching `compare-silhouette-truth.py`. The 300-part trial, run before the fix,
wedged at 295 on 14.4 GB, which is what the guard is for.

**What the slot costs, measured on the 191 trial parts that exist in both
slots.** 2.4x the disk (79 KiB median against 34), and 1.5x the ink (0.231
coverage against 0.158). 11 of 191 land above 0.35 and read as black masses at
thumbnail size. The driver is stud count, not complexity -- every stud has an
anti-stud tube beneath it and translucent draws all of them, so `47405`, a 6x12
wedge plate, goes 0.13 to 0.39 while `63522`, a 2x4 brick, stays perfectly
readable. Whether the slot belongs on the wall or only in a detail view is
undecided.

**Four traps, each of which cost a restart:**

- **`--in brick-icons` is mandatory.** Without it the node has no venv and the
  job exits 127 in under a minute.
- **`out/` does not sync.** A parts list living there is not on the node; scp
  it into `~/.config/onto/work/brick-icons/out/` first.
- **`onto` collapses a space-separated argument list into ONE item.** Passing
  300 part ids inline handed the renderer a single "part" 1,900 characters
  long. Use `--each <list in the tree>` with `'{}'`.
- **Workers sharing one `--log` share one `.inflight` and race on it**, which
  surfaces as `FileNotFoundError: ...inflight` and spurious failures.
  `census-batch.sh`'s header warns about this. Interpolate: `--log
  'out/store/translucent/{}.jsonl'`.

**And a fifth for syncing.** `onto sync --in brick-icons <node>` is required
after a commit or the node runs the old code silently. It refuses while the
node holds job output you have not fetched -- **fetch first; `--force` past
that warning deletes the node's renders.** The fetched renders live under
`renders/`, which is tracked, so 40 MB of them push the sync patch over its
8 MB limit: move them aside before syncing.

### What is not done

- **A translucent slot, both engines. This is the only thing waiting on Mike,
  and the only named item still unstarted.** No such source exists, and **he
  has not said which picture he means**: `--wireframe` (occlusion off, every
  hidden edge drawn, no fills) and `--opacity 0.5` (fills go semi-transparent,
  occlusion still applied) are different drawings. Ask before building.

- **The island cull's 1.2% threshold is bounded on 22 specimens, not on the
  library.** Across 133 candidate islands the rule drops nothing above 1.08% of
  drawn extent and spares nothing below 6.99%, so it is not a marginal call
  there -- but the specimen list is curated for curves and studs, not for small
  features on big parts, which is the shape that would fall through. A
  census-scale answer wants the same counter in `cull_orphan_runs` and a fleet
  run, and the fleet is busy with r7 until 13:15.

- **`3820`'s fix has an obvious next question nobody has asked yet.** `cyli`
  and `con` still reject a skew axis, correctly, because there the axis is the
  extrusion -- but 20 of 10126's cylinders are genuinely oblique and OCCT has
  no exact counterpart for them. Whether an oblique cylinder is worth building
  as a swept surface, or whether tessellating it is the right answer forever,
  is undecided.

- **`10126-unfilled-wedge`** in `tests/goldens/defects.toml`, filed
  naive-only. 20 of 10126's cylinders have a genuinely oblique axis and stay
  tessellated on occt after `b0c5d85`; the other 60 rejected primitives are
  planar and now build exact faces. On occt it draws no white wedge.

- **Badge artwork has one rendering, and it should stay that way.**
  `931b342` put the detail views on `BadgeSwatch`, which is the canvas swatch
  lifted out of `Legend.tsx` and draws through `drawBadge` like the wall does.
  `drawBadge` now takes an optional `label`, stretching the disc to a stadium
  with the word on its own field; no label is the old path exactly. Resist a
  DOM reimplementation of any mark -- the corner-badge lean fixed in `434cc2d`
  existed because the corner path and the strip path had already drifted.

**An agent rebuild silently resets a node's limits.** studio's agent went
`0906.2329` to `0907.0049` mid-evening and lost both `-max-job-time` and
`-max-work-size`: a 6h `--timeout` came back clamped to the 30m default, and
the work quota reverted from 30G to 10G. Nothing says so except the deadline
`onto run` prints, so read it -- 30 minutes means it happened again, and the
fix is `onto install -max-job-time 12h -max-work-size 40G` on the node.

**A pipeline hides the exit code of the thing you care about.**
`bake-thumbs.py | grep | tail` reports *tail's* status, so the bake died
partway through the ldview slot -- 17,371 of 21,797, stale sheets -- and the
run was recorded as exit 0. Write to a log and grep the file.

**Killing a census does not kill what it started.** `onto kill` took r6 off
the job list and left two `compare-silhouette-truth.py` processes alive on
studio, still writing r6 JSONLs -- the orphan case `census-batch.sh`'s
watchdog exists for, except the watchdog dies with the job. Check
`pgrep -f compare-silhouette-truth` on the node rather than trusting the job
list; 1c killed these by hand, and left alone they would have competed with
r7 for cores all night. r6's 8 completed batches are still in
`out/census/occt-r6` and are real measurements at `4905d45`, against r7's 687.

## The census can stop a runaway now, and old failure rows cannot be trusted

`18310b7`. A part that spends its life inside one OCP call -- OCCT's HLR does,
for tens of minutes -- was unstoppable by every cap meant to stop it, and kept
allocating meanwhile. studio reached 24.1 GB of 24.5 GB swap with one render at
4.4 GB after 60 seconds and a batch's renders still alive 36 minutes into a
300s cap.

Three holes, each enough on its own:

- `--timeout` arms `signal.setitimer`, whose handler runs only between
  bytecodes. Sampling the biggest render put 1935 of 1935 samples inside a
  single `cfunction_call` into OCP, under `HLRBRep_Data::NextEdge`. `Runner`
  now has an `isolate` mode: the part renders in a forked child with its own
  process group and the parent kills the **group** -- the group, because
  `occt._unify_survives` forks a grandchild that outlives a kill aimed at its
  parent and keeps rendering as an orphan.
- `census-batch.sh`'s HARD watchdog had never once killed anything. `pgrep`
  returns one pid per line and there are always at least two, so
  `kill -9 "$py"` handed kill every pid as a single argument, which it rejects
  outright into the `|| true`.
- The watchdog also skipped every check when `.inflight` was missing, which is
  exactly the orphan state: no part claimed, renders alive, nobody looking.

**Memory has a cap for the first time, and it cannot be an rlimit.** Darwin
accepts none -- `setrlimit(RLIMIT_AS)` and `setrlimit(RLIMIT_DATA)` both fail
with EINVAL at every value, and `ulimit -d` the same. The parent prices the
child's process group with `ps` and kills it past `--mem-gb`, 4 GB by default
in the census. A healthy part on this corpus peaks under 1 GB.

**So no `ProcessDied` count from before `18310b7` says what it appears to.**
The runaways ran until the node was out of swap and macOS killed whatever it
could reach; the row names whichever part held `.inflight`. Re-derive before
quoting one.

**A census job's `--out` carries the JSONLs and not the renders.** `KEEP`
writes SVGs to `out/census/renders/<engine>` on the NODE, which no `--out`
names, so they stay there and the part reads as `redraw` -- measured, no render
-- forever. 1,039 sticker renders sat on msb-uai that way. The fix is a second
fetch, not a re-render:
`onto fetch msb-uai:brick-icons/out/census/renders/occt out/census/renders/occt`.
Do it as part of every round.

## Superseded, 2026-09-06 late: occt only, and what is unverified

**occt is the engine from now on**, until Mike says otherwise. He said so while
redirecting msb-uai off a naive retry pass. naive is the reference
implementation, not the product; spending a node on a naive bucket spends it on
the engine we are not shipping. Say "on occt" in any report so a naive number is
never mistaken for the current one.

**The sticker census answered its question and is finished.** `census-sticker-occt-r2`
ran the 2,201 stickers occt had not attempted: **1,027 drew, 1,152 failed**.
Ignore any 76% figure -- that was an early slice, and the settled rate is 53%.

**The failures are one thing, and the library says so itself.** A sticker built
on `box5-12.dat` failed 185 of 185, and that primitive's own first line reads
"Box with 5 Faces without Any Edges". Generalized through the subfile tree the
rule is near-exact: of the parts measured, **217 that declare no type-2 or
type-5 line anywhere failed and none drew; every one of the 85 that drew
declares one.** So `OCCT engine produced no edges` is the engine correctly
reporting a part that declared nothing -- not a bug, and not worth chasing part
by part.

- **The fix, if it is wanted, is engine-side and is one change**: where a shape
  has declared faces and an empty authored-edge set, fall back to the silhouette
  of the fused solid. That converts ~200 errors into renders.
- **Seven parts declare an edge and still failed** -- `003497b`, `003497bc01`,
  `004690a`, `163145bc01`, `163555bc01`, `162275dc01`, `164325d`. Six of the
  seven are *formed* stickers or their flat siblings. That is the class worth
  looking at; the 217 are not.
- **Minifig torsos are not the problem** -- they are in the drawn column. The
  failures are flat: plain N x M rectangles, round discs, flags.
- Reference photos: a sticker id is its sheet number plus a letter, and the
  sheet is the catalog entry, whose Rebrickable name gives the set. e.g.
  `003497b` -> sheet `003497` -> set `271-1`.

**Stickers file under `census-occt`, not a slot of their own.** Mike reversed an
earlier decision here; `234100c` removed the `census-sticker-*` sources again.
`census_source` falls back to `census-<engine>` for any tree naming no declared
facet, so dropping the sources was the whole change and `out/census-sticker`
files itself correctly.

**The wall's ground is one color at every rung, and bakes carry no ground.**
`thumbs.GROUND` is `(0, 0, 0, 0)` and the wall paints `thumbGround()` under the
sheet, the loose PNG and the live SVG alike (`3e9cfdd`, `4b2fa8c`). Before that
each rung answered "what is behind this cell?" differently and a cell jumped
`#ffffff` to `#c9cbcf` on one wheel notch.

- **A ground has to clear the fills, not just the page.** An OCCT lit face is
  `#cccccc`; `--wzl-gray-200` is `#c9cbcf`, which is 1.01:1 against it and hid
  13% of all drawn ink across 400 parts -- two thirds of it on a pale part. The
  ground is white, and it lives in `--corpus-thumb-ground`, which the Lightbox
  already used. Measure any candidate against `#cccccc`, never only against the
  page background.

- **Changing it is a repaint, not a rebake.** A rebake is only forced by
  clearing `out/thumbs/<slot>`, because the sha check skips a part whose render
  has not changed -- so a stale slot reads as *unchanged* rather than broken.
  All five vector slots were re-baked (26k parts, 569 s).

- **A corner badge centers on its caption's ink**, not on its own radius
  (`434cc2d`). `badgeGeometry` keeps `inset` for across the cell and gains
  `rise`/`fall` for down it. The lean was 0.21 of the type size: 0.13 from
  `radius + pad`, and `CAPTION_INK_RISE` = 0.0823 because canvas sets a caption
  on `middle` and Oswald's ink centers above that anchor.

**The `ldview` slot is back, and why it vanished** (`ae2464e`). Re-encoding it
to WebP made every one of its files invisible to the rebuild, which indexed
`(".svg", ".png")` and nothing else -- so it wrote no rows, and the picker lists
whatever `renders` has rows for. The list is `db.RENDER_SUFFIXES` now.
`thumbs.bake_part` gained the raster branch that had to exist beside it: PIL
opens a raster, resvg keeps the vector path, and that is why ldview had no
thumbnails before.

**The slot is now the whole library** (`75d6a31`). 21,797 renders -- every
in-scope part; stickers and the `|` category stay out. studio drew the 17,901
missing ones in 26 minutes under `scripts/ldview-batch.py`, which takes a
comma-separated batch so onto's `--each` can own the pool, and skips a part
whose `.webp` is already there so it resumes. Two things it had to fix first:
`process_one` wrote LDView's PNG into `renders/ldview/` before converting it,
which `db.rebuild` would index as the render, and which raced a fleet fetch
listing the slot -- five rounds in a row 500'd on `lstat ... no such file` and
15,000 renders sat on the node for half an hour. The PNG goes to a temp dir
now. `bake-thumbs.py` also died on the first zero-byte file an interrupted
fetch left behind, abandoning the twenty thousand parts after it; it logs
UNREADABLE and continues.

**Both pages poll now** (`bd5c6de`, `0f66367`). The wall fetched its slot list
once at mount, so a page open across an ingest showed a menu that no longer
matched the store. The dashboard stopped reading whenever no run was open, on
the reasoning that the database is static between runs -- it is not, and the
only way to see an ingest or a rebake was a reload, which redraws every chart.

**The Google Fonts link is gone from all three lab pages**, and `thumbFontReady()`
in `main.tsx` stays. Labkit's `oswald-latin-variable.woff2` (200-700) serves both
weights and the stylesheet's ten faces never loaded. **The gate is not dead
weight with it:** held the woff2 back 12 s and zoomed to captions, and without
the gate they draw in the fallback face and **never repaint** -- a caption keeps
whatever face was loaded when it was drawn. Removing the link rests on labkit
shipping that face, so re-check it before bumping `^1.4.0`, not after.

**The wall opens far below every decoration threshold.** It refits to about
6.5 px per cell; glyphs need 22, badges 56, captions 110, and the sprite-to-
vector swap lands between 151 and 166. So an empty-looking wall is the default
view, not a regression. One wheel notch is 1.1x regardless of `deltaY` and is
anchored at the cursor -- which is how to crop the same cell at two zooms. About
24 notches from refit to badges, 30 to captions, 34 to vector. `vectorGround()`
caches on first call, so judge grounds after a full reload, never over HMR.

**Two traps that cost real time tonight, both fixed, both worth knowing:**

- **A stale lab server 500s every DB route.** `db.connect` raises when the file
  is at a higher schema than the code, so a server started before a schema bump
  fails every request. Restart it after a bump.
- **`bake-thumbs.py` fed every render to resvg**, which reads SVG only. LDView
  emits PNG, so one ldview row killed the whole bake with "provided data has not
  an UTF-8 encoding" -- which reads like a corrupt file rather than the wrong
  kind of one. It skips rasters now.

**Sharing this tree:** `brick-icons-4b`, `brick-icons-b8`, `brick-icons-40` and
`Status icon for thumbnails` are all in this same directory. Stage explicit
paths, never `git add -A`; their uncommitted work in `paint.ts`, `Wall.tsx`,
`params.ts` and the stats files is not yours. `tests/goldens/part-status.toml`
and `wall-census-naive.png` sit *staged* in the shared index and are someone
else's -- keep them out of your commits.

## Finished, badly: the naive retry passes, and two slots that do not exist yet

**Both naive retry passes are over and neither is worth re-reading.**
`census-white-naive-r3` was canceled and pruned; `-r4` timed out after 2h12m
of CPU with its batch counter still at `0/134` -- every logged item reads
`FAILED TimeoutError: exceeded 300.0s`. msb-uai is idle, carrying one stale
record (`475fecdf`, "the supervisor is gone and wrote no result") from a pass
that was scoring stickers at a false `missing 0px / extra 0px`. Both passes
ran naive, against the occt-only decision at the top of this file.

studio's `census-white-occt-r3` reached 19 of 59 batches and is also gone. Run
the next round through the `census-round` skill, which holds the traps.

**Do not quote a ProcessDied count from any run before `18310b7`.** The
watchdog that produced those rows had never killed anything -- `pgrep` returns
one pid per line and `kill -9 "$py"` handed kill every pid as a single
argument, which it rejects outright into the `|| true`. So the runaways were
never stopped, the node ran out of swap, and macOS killed whatever it could
reach: a `ProcessDied` row names whichever part happened to be holding
`.inflight`, not the part at fault. That includes the claim this section used
to make -- that 149 of occt's remaining 698 rows are ProcessDied and 57 of
those are the segfault `00f4e32` survives. **The 57 has to be re-derived from
a post-`18310b7` run before it means anything.**

**Two slots Mike asked for, neither built:**

- **`ldview`** is already in `db.SOURCES` and `_CANONICAL`, and the wall builds
  its slot list from `renders` rows, so nothing needs designing -- the store
  simply has no ldview rows. One bug is in the way: `build-render-store.py`
  hardcodes `dest = renders/<source>/<part>.svg`, and LDView emits a raster.
- **transparent, both engines** -- no such source exists. It needs
  `translucent-naive`/`translucent-occt` in `SOURCES` and `_CANONICAL`, and
  **Mike has not said which picture he means**: `--wireframe` (occlusion off,
  every hidden edge drawn, no fills) and `--opacity 0.5` (fills go
  semi-transparent, occlusion still applied) are different drawings. Ask before
  building.

**Filed but uncommitted:** `3820-c-grip-fills-solid` and `10126-unfilled-wedge`
in `tests/goldens/defects.toml`, beside Mike's own uncommitted
`3484-occt-handle-missing-arcs-extra`. 3820 is fixed by `b0c5d85` and the
reading below was wrong: the failing case was never the open ring, it was a
skew axis column on a planar primitive -- see the section on it above.

**Landed today:** `f224fdf` + `b86e88c` (TriangleOccluder vectorized, then
culled by the ray chunk's screen box -- 3.8x at 304 tris to 21.7x at 4,240,
interleaved), `a2d43dc` (`measurements.build`, schema 5), `533c47a` (the
`census-round` skill), `00f4e32` (the UnifySameDomain segfault guard). Every
one gated byte-identical on the 22 specimens.

**Measurement discipline, learned the hard way today:** never quote a speedup
from sequential runs -- alternate the order and take the min per side -- and
`measurements.secs` is the whole oracle pass, not the geometry phase, so a
geometry speedup does not divide into it. `2613aeb` added
`measurements.phases`, which makes that unmixable.


On **`main`**, pushed through `6a780c5`, with the goldens re-freeze, its
crash fix, and the whole `labkit/annotations-arc-5` arc committed on top and
unpushed. A plain `pytest`
skips the drift tests, and `BRICK_GOLDENS=1` renders only `3005` — neither is
verification; only `BRICK_GOLDENS=full` (~18 min) is.

**START HERE: the goldens are re-frozen and `BRICK_GOLDENS=full` is green**
(16 passed, 17m31s). The drift `fbfda92` caused is re-measured below, against
BOTH halves of that commit this time.

Re-freezing it turned up a hard crash, now fixed: `6589` at
`--shade-style flat3` died with a GEOS side location conflict on the NAIVE
engine, so the part drew nothing at all. One of its merged fill elements is a
valid but sub-0.04 px spike, and `_donate_escaped_spurs` buffers each
element's own BOUNDARY by 0.02 to find the seam — which self-intersects at
such a spike's tip and hands GEOS an invalid operand. The element's thinness
is not something that pass may assume away; it repairs the band now. Gated by
`test_6589_spike_sliver_does_not_break_the_spur_donation`. Blast radius
measured at byte level: of the 23 `outline-flat3` cases, the repair changes
`6589`'s hash and nothing else.

    .venv/bin/python scripts/freeze-goldens.py --out /tmp/new
    .venv/bin/python scripts/compare-goldens.py /tmp/new --out report.md

**Run the freeze one case at a time.** A whole-corpus `freeze-goldens.py` was
killed at 35/52 twice; the cause is now known — the OTHER session was
rendering `3649` at the same moment, and two of those at once is what the
machine will not carry. A `--only <case>` loop over the 52 ids finished every
time, and prints per-case timings worth keeping (`outline-flat3__3649` 330s,
`4740p03` 114s, `outline__3649` 230s; everything else under 25s).

## The wall, 2026-09-06 evening: what landed and what Mike still owes an answer on

All merged to `main`; `git log --oneline @{u}..HEAD` shows the unpushed run.
Nothing here is in flight -- this section exists for the decisions, which are
not recoverable from the diff.

**Stickers are their own thing now.** `6881734` stops `tags_for` calling a
sticker printed: `partindex.printed` reads "pattern" *or* "sticker" out of the
description, so all 2,701 sticker parts wore the printed badge. The LDraw
category wins where it applies, and the two never both show.

**The sticker badge is `239406c`.** The disc *is* the sticker and its corner
lifts off the print. Three decisions in it that the code cannot tell you:

- **POLICE, not flames, M:Tron, skull or a shield** -- Mike picked it off a
  candidate sheet. `flames` (the fire emblem off sticker `004659a`) is kept as
  the alternative and `lab/sticker-candidates.html` compares the two; swapping
  `mark` on the badge in `paint.ts` is the whole change. The other fifteen
  candidates were deleted.
- **Outlines, never a webfont.** Mike's call, and it is the right one: no font
  to ship, no race between first paint and the font landing, no fallback face
  setting the word at another width.
- **Navy, not the shared property field**, because a sticker is a thing you
  apply rather than a fact about the moulding.

**Centering a badge face means centering its drawn box.** Not its area
centroid, and never the ink left showing after the fold. I got this wrong twice
and Mike caught both: correcting for what the flap covers put POLICE a fifth of
a unit right of where it belonged. A traced face is already centered by the
trace -- all six measured [-0.002, -0.002] -- so only type needs a nudge,
because a baseline is not the cap-height center. `FACE_NUDGE` carries the
measurement and its reasoning.

**Trace artwork, do not draw it from memory.** The M:Tron, Blacktron and
Exploriens marks I first drew were wrong, and Mike said so. `brick-icons decal
<part>` unwraps a printed part's decoration flat, and the library has the real
thing: `3068bp68` (M:Tron), `2408p01` (Blacktron II), `2335p05` (Jolly Roger),
`168135h` (the City fire shield), `003238c` (a Maltese cross), `3004p21` (the
police star badge on sheet 22637), `004659a` (the fire emblem). Union the
colored subpaths, weld hairlines with a dilate/erode, simplify, normalize on
the bounding box.

**Answered, in `6467668`: the legend counts the wall, and the tags count the
menu.** It used to count all 24,591 library parts against a wall showing
23,432, so "19,928 unknown" was mostly the 13,083 printed parts the census
never targets. The state rows follow `shown` now.

The tag rows could not, and that was the whole difficulty: they are the control
that applies the filter, so over `shown` they read 0 for every tag but the one
picked, and the list you choose the next tag from destroys its own information.
They count over `untagged` -- the wall narrowed by everything *except* the tag
picks. Two tags picked will not sum to the wall's total; that is what it costs
to keep the row a menu, and the sidebar's category counts already pay it
(`CorpusWall.tsx`, "a facet's own checkbox must not zero out the moment it is
cleared").

**Answered: better part-year data. No source beats the one we have; what we
have is being read badly.** Sources first:

- **Brick Architect publishes no export**, and its terms prohibit reuse without
  permission. Its year ranges come from *Brickset*, and Tom Alphin says on the
  site that they get less accurate before the 1990s and that he intended to
  switch to Rebrickable. He gives `3005` as his worked example of a wrong start
  year; ours already reads 1954-2026.
- **Brickset's API has no parts methods** -- sets, minifigs, collections,
  themes. The year data Brick Architect takes from it is not reachable per part.
- **BrickLink's API returns `year_released`** per catalog item and only that:
  no end year, OAuth1 with a registered consumer and an IP whitelist, ~5k calls
  a day. Its bulk catalog download sits behind a login, so whether the parts
  file carries a year is unchecked -- that one needs Mike's account.
- **Rebrickable's API takes an `ldraw_id` filter**, which the dumps do not
  expose. That is from its own OpenAPI schema
  (`/api/v3/swagger/?format=openapi`), not from the docs prose. Whether the part
  object also carries `year_from`/`year_to` is unverified -- the schema declares
  no response models and the site is behind Cloudflare. A free key settles it in
  one request.

**The gap is ours.** 9,269 of 24,591 parts (38%) have years. Of the 15,322
without, 7,593 are LDraw constructs no catalog will ever hold: 3,306 shadow
parts, 2,701 stickers, 1,127 composites, 459 aliases. Two routes close much of
the rest, both from dumps, no key:

- **`elements.csv`'s `design_id` column** maps LEGO design numbers -- what LDraw
  uses for modern parts -- onto Rebrickable part numbers. **+2,020 parts**, to
  11,289 (46%). It is not in `DUMPS` yet; one more download.
- **`part_relationships`' mould rows (`M`)**, which the script already pulls for
  successors. Rebrickable splits early moulds off under their own numbers, so a
  1958 set is inventoried against `3001a`, not `3001` -- which is why our Brick
  2x4 reads 1979. Unioning a part's mould family moves the start year earlier on
  **1,610 parts** and the end year later on 850: `3001` 1979->1954, `3003`
  1985->1954, `3068b` 1975->1965. The closure is well behaved -- every family is
  variants of one part, the largest is 9.

**Decided against: the mould union.** Mike left the call to me. It is right when
the LDraw file is the generic part and wrong when it is one specific mould, and
no rule separates the two. Three were tried and all fail on parts whose names
say outright that they are late moulds:

- *union everything* -- gives `6947`, the vented-stud minifig head, 1975.
- *only where LDraw does not model the siblings* -- holds back `3001`, the one
  case that most obviously should union.
- *only plain numeric ids*, and *only the shortest name in the family* -- both
  hand `50665`, "Helmet Classic, New Mold 2019", a start year of 1979, and
  `3556`, "Brick 2 x 4 without Cross Supports [Modern]", 1954.

Right on maybe three parts (`3001`, `3002`, `3003` -> 1954), wrong on hundreds,
and the failure is silent: a modern mould backdated forty years is exactly what
`retired` and `obscure` key off. So `year_from` keeps a definition that is
consistent and explainable -- *the first year Rebrickable inventories this exact
mould number* -- which is why our Brick 2x4 reads 1979 and not 1958. If those
few matter, a hand-curated exception list is the honest fix, not an inferred
rule.

**All of this is built and loaded** -- `scripts/fetch-part-years.py` carries the
routes, and `part_years` went from 9,269 rows to **19,033 of 24,591 (38% ->
77%)**: 5,051 exact, 4,218 base, 2,020 design, 1,158 sheet, 6,586 keywords.
Printed parts reach 95%, stickers 95%, plain 61%. The CSV under
`tests/goldens/` is the durable form and `db.rebuild` reloads it, so the census
ingest's next swap of `corpus.db` keeps it rather than clobbering it.

**Stickers are not unfixable -- that claim was wrong.** Two routes give 2,680 of
2,810 sticker parts a year:

- **The sheet number.** Strip a sticker's trailing letter and the sheet is in
  the Rebrickable catalog (`003381` is "Sticker Sheet for Set 663-1"), with set
  inventories behind it. Worth 795 parts, plus 16 more from parsing the set out
  of the sheet's own name.
- **LDraw's `!KEYWORDS` line names the sets.** `003238a` carries
  `Castle, part 3846, set 375-2, set 6075-2`; those numbers go straight into
  `sets.csv`. Never touched before, and it is in `vendor/ldraw` already.

**`!KEYWORDS` is a fallback source only, and the gate is not negotiable.**
Against the years we already trust it is poor in general -- 3,865 parts overlap,
median 10 years off -- because a common part's keywords name two illustrative
sets out of thousands, not the earliest. Accuracy is a clean function of how
many sets the part is in:

| sets the part is in | exact | median error |
|---|---|---|
| 1-2 | 49% | 1 yr |
| 3-10 | 46% | 1 yr |
| 11-100 | 18% | 4 yr |
| >100 | 1% | 14 yr |

Stickers sit at the top of that table and hit **95% exact** against the 691 with
a sheet-derived year to check against. So use `!KEYWORDS` only where the
inventories give nothing -- a part absent from every inventory is by
construction a part in few sets, the regime where keywords are good. Mixing it
into parts that already have inventory years would make them worse. The route is labelled in
`part_years.matched`, and `cells.sets_for` returns None for an estimated row so
the wall cannot read a popularity out of it. That guard is load-bearing:
`part_years.sets` is `NOT NULL DEFAULT 0` and `tags_for` calls `sets <= 2`
obscure, so serving the 0 tagged all 6,586 estimates obscure -- 8,517 against a
true 1,931. Making the column nullable would have meant a schema bump, and one
of those had just 500'd the lab for every session; suppressing at the read is
the same answer without it.

**occt renders decals now** (`4b80035`, gated by `cd7ce2c`). Mike was asked
whether occt should do this corpus-wide and answered that there is no reason
not to; the question was badly framed. The real constraint was only timing --
do not change the engine under a running census. The gate is the same test
`partindex` classifies the corpus with, because color-other-than-16 is not a
print signal: every sub-part of an assembly carries its own, and running the
carrier search over `604ac01` cost 6.8s of its 8.8s geometry phase to draw
decoration it does not have.

**Also landed:** `f5538b1` hovering a legend tag dims the wall like a hovered
state; `d19f4e4` params moved into the sidebar and the part card leads with its
render; `259ea5f` params rows are full-width (a row's label and readout share
one `nowrap` flex line whose text is an *anonymous* item, so a long label
cannot be shrunk from outside the component); `78aea11` a legend toggle in the
topbar and cmd-0 to refit; `d2b9fb2` a zoom keeps the card the pointer is over,
and a jump lands centered at half the viewport height.

**Staging in this tree needs care.** Three or four sessions share it. My
`paint.ts` change had to be staged apart from another session's in-flight
badges/captions work: build your hunks on top of `git show HEAD:<file>`, then
`git hash-object -w` and `git update-index --cacheinfo 100644,<blob>,<path>`.
Their `paint.test.ts` failures are theirs; the corpus suite is otherwise green.

## Decals on the occt path: DONE, and this section used to say otherwise

`4b80035` built it. `occt._with_decoration` pulls the colored source triangles
alongside OCCT's own faces and hands both to `shade.unwrap_decoration`, which
finds the carrier among OCCT's planes — a sewn solid stamps every face 16, so
the print is not in the solid and never could be.

Re-measured 2026-09-07: `20308p02` emits the same palette on both engines
(`#b40000`, `#f6a9bb`, `#720012` and the rest, same counts), and the two SVGs
draw the pig's eyes and snout identically. `3068bp00`, `3040bp08`, `4740p03`,
`3941p01` and `3942bp01` agree too. Decoration is no longer a reason the flag
cannot flip.

**Read a printed part's SVG, never its `.gray.png`.** Under `--shading
outline` the PNG modes go through `process.draw_segments` /
`process.segments_mono`, which take strokes and contour rings and no `fills` —
`fill_ops` is called only inside the SVG branch of `cli.process_one`. So
`--shade-style flat3 --format png` silently produces line art with no shading
and no print, on **both** engines. An engine A/B run on those rasters reads as
agreement no matter how far the fills have diverged.

## In flight: the colour tint — branch `corpus-colors`, green, waiting to land

Worktree `.claude/worktrees/cgc`. Two commits on top of `main`: the colour count
itself and a merge of `main`. **Complete and green** — 645 lab tests, 70 Python
(`test_lab_cells.py` + `test_db.py`), `tsc` clean, `npm run build` emits both
entries.

It is a pure fast-forward (`git merge --ff-only corpus-colors`), blocked only by
an uncommitted `lab/src/corpus/paint.test.ts` in the main checkout. Nothing to
resolve; it lands the moment that file is committed.

**Landing it requires restarting the lab server on 8792.** `SCHEMA_VERSION` goes
3 → 4 and `db.py` has no ALTER path, so the ingest loop's next 15-minute tick
rebuilds `corpus.db` at schema 4 under a server still holding schema 3 — the
"no such column" blank wall. This is the case the note above already warns about.

What it does: extends `part_facts()` in `scripts/fetch-part-years.py` to collect
distinct `color_id` in the pass it already makes over `inventory_parts`, adds one
`colors` column to `part_years`, serves it from `cells.py`, and adds a fourth
`TINT_MODES` entry. No second table and no second importer — the abandoned
`corpus-grouping` branch's `part_facts`/`part_colors` tables are exactly what
this avoids.

**`tests/goldens/part-years.csv` is regenerated in the same commit as the loader
change, deliberately.** `import_part_years` reads it by name, so a loader that
expects `colors` against an un-regenerated golden dies with a bare `KeyError`
inside `rebuild`, which reads as a corrupt database. The loader reads
`int(r["colors"])` straight, with no tolerant default: zero colours is not a
fact about any part, so a default would put all 9,269 parts on the ramp's bottom
shade and render a missing column as a finding.

**The ramp constant was measured twice and the first number was wrong.**
`MAX_LOG_COLORS = Math.log10(80)`, over the golden's 9,269 dated parts: median 9,
p90 63, max 80. An earlier measurement said median 4 / max 81 because it joined
only the 5,051 `exact` matches and missed the 4,218 `base` ones. Log beats linear
either way — 25% of the wall in the bottom two of eight shades against 62% — but
recompute from the golden, not from `inventory_parts` directly, if the ceiling
ever needs revisiting.

### Dead, safe to delete

`corpus-grouping` at `349fc8e` — the original 19-commit branch. Its Rebrickable
backend duplicated `part_years` and does not land; the useful half was ported and
is on `main` as of `a3f5b90`. Worktrees `.claude/worktrees/corpus-grouping` and
`cg2` are disposable.

## Next: render performance

Agreed in conversation, nothing written down elsewhere. A lab render is slow
enough to be the thing that limits working in it, and the census measured why:
a naive render's median is 12s, its 90th percentile 76s, its worst 695s; occt's
median is 22s. Three things to do, in order:

1. **Run renders in a `ProcessPoolExecutor`, not threads.** `lab/runner.py`
   calls `cli.process_one` in the API server's own process, on a daemon thread
   per job, so two renders take turns on the GIL and both hold up the server
   that is also serving artifacts.
2. **Cancel a superseded render.** Change the config again and the old render
   runs to completion, and its result is thrown away.
3. **Serve a known part from `renders/` once the store exists**, so opening one
   is a file read.

**Stop the census before measuring any of this** — `pkill -f
compare-silhouette` — or you are timing eight of your own render processes
fighting for eight performance cores.

**Threading one render's booleans: tried, byte-safe, worth nothing.** GEOS
releases the GIL (a synthetic boolean load scales 4.8x over 8 threads), so the
obvious move is to thread the independent maps in `fill_ops` — the impostor
cuts in `_refine_order_clips.apply` and the per-group merge unions. Output was
byte-identical on six parts and the speed was 0.99-1.02x on every one of them.
The reason is granularity: on `0901`, 224 of 227 of those maps carry exactly
ONE item, and those single-item maps hold 56.5s of its 116s. The fill stage is
a chain of a few hundred large serial booleans, so spending a second core means
splitting one boolean — canvas tiling, which brings back the T-junction seams
the coplanar plane-merge exists to remove. Reverted; don't re-propose it
without a plan for that.

**The parallelism that is really there is in the hidden-line stage**, and it
wants vectorizing before it wants cores: `hlr.visible_segments` is 67% of
`66790`'s render and per-segment independent, but it is Python-level numpy —
895,872 `np.cross` calls with 5.4M axis-normalization calls under them — so it
holds the GIL throughout and most of that time is dispatch, not arithmetic.

**Trap from the same experiment:** threading the per-face intersection sweep
that builds `near` changed the SVG bytes. Not slower — wrong. Whatever the
mechanism, a shapely call threaded over geometry another thread also touches
has to be proved byte-identical before it is believed.

## In flight: the white census facet, third pass -- the 300s cap

Both engines are running at a **300s per-part cap, up from 120s**, `HARD=600`:
`census-white-occt-r2` (93af72b4, studio, 8 workers, 959 parts, launched 17:06,
deadline 05:06) and `census-white-naive-r2` (ed49e9f8, msb-uai, 10 workers,
1,909 parts, launched 18:08, deadline 06:08). An `onto fetch --stream` per task
collects into `out/census-white-{occt,naive}/`. **The ingest loop belongs to
the Database web UI session** -- one loop, not two.

**A retry pass needs its own directory.** A batch's JSONL is named for its
first part, so a retry batch beginning with a part that also began a batch of
an earlier pass appends to that pass's file -- and `--skip-done` then reads its
120s TimeoutError rows as done and skips exactly the parts being retried. 15 of
occt's first 37 batches started non-empty this way and one was skipped whole.
naive writes to `out/census-white/r2` for that reason; `db.rebuild` rglobs, so
a subdirectory is still indexed, and `KEEP` still points at the shared
`out/census-white/renders`. occt's running pass predates the finding and keeps
the flaw -- harmless, because a skipped part keeps its old error row and so
comes back in the next coverage list.

**`onto sync` a node while it runs a job is refused**, with a 409: sync takes
the tree lock and a running job holds it. It is a refusal, not a loss --
`out/` is gitignored and the reset's clean is not `-x`, so census output and
the rsync'd batch lists survive a sync either way. `onto sync` also wants
`--ref origin/main` here, because the branch has no upstream and onto cannot
otherwise name a commit the node is known to have.

studio was synced before `273a6dd`, so **occt's worker labels still show the
batch's first part**; msb-uai has it and naive's name the part in hand. Same
for onto's own `22/-117` progress arithmetic, fixed in `b137f50`: a running
job keeps the supervisor it launched with.

**`--env PATH` is not optional.** The agent's PATH has no `~/.local/bin`, so
`resvg` is missing and every part fails `FileNotFoundError` in about a second
-- fast enough to write a few hundred error rows before anyone looks, and
`--skip-done` then skips those parts for good. A launch without it is worse
than one that crashes.

Parts that only ever timed out at 120s are finishing at 300s, so the cap was
the binding constraint and not a rendering fault.

**onto's automatic pool sizing gets this job wrong.** It divides free memory
by the task's recorded peak -- 18.3G, which was the whole 8-worker job, not
one part -- and hands out one worker. Pass `--workers` explicitly; 8 on studio
and 10 on msb-uai are what earlier passes ran at, at ~2.3G each.

`649bdba` -- **a part the batch attempted now always gets a row.** The
watchdog kill left the part named in `<jsonl>.inflight` and nowhere else, to
be buried only on the way into a re-run of that same batch; where onto ordered
none, the part was in no census at all -- not drawn, not failed, just absent,
and so invisible to the coverage list the next run is built from. A segfault
was the same hole one level up, losing every part after the killer.
`census-batch.sh` buries the in-flight part itself and resumes the batch;
`compare-silhouette-truth.py --bury` writes that row with the facet's own
engine/angle/style/strokes. 120 naive and 147 occt parts went missing this way.

**Read a facet by `source`, never by `engine`** -- an engine's two facets are
both "naive". `census-coverage.py --facet` does; its default oracle path still
reads by engine and counts a white measurement as the oracle's.

Two earlier bugs of that same shape, both fixed: `e60f811` (renders --
`config_key` comes from the source alone, so a second facet indexed under
`census-<engine>` replaced the oracle's rows) and `a1295f5` (measurements --
`census-white-*` sorts last, won `MAX(run_id)`, and every oracle cell on the
wall showed white figures; **schema 2**, so restart any lab server after the
next rebuild).

**Do not read a white row against an oracle row.** Strokes put a ~1px band
outside the fill boundary everywhere, moving `extra_dist_px` 99th from ~0.45px
to ~1.01px on every part. The facet is worth having for its drawings.

**Not built:** the wall wants a third border color for a part that renders
correctly but slowly, distinct from one that fails. `measurements.secs`
already carries what it needs; nothing reads it for status yet.

## Superseded: the first white census pass


Ran 2026-09-06 01:19-09:19 on both nodes, **merged to `main`**, both jobs
stopped by their 8h deadline rather than by finishing.

| | naive (msb-uai) | occt (studio) |
|---|---|---|
| parts reached | 5,670 of 8,235 | 6,661 of 8,235 |
| measured | 4,378 | 5,982 |
| errored | 1,294 (1,285 timeouts) | 679 (529 timeouts, 125 ProcessDied) |
| in `corpus.db` | 4,393 renders | 5,997 renders |

Everything is collected, ingested and baked; the wall draws both slots.
**naive timed out at more than twice occt's rate** against the same 120s cap,
which is the opposite of the strokeless facet and worth a look before
budgeting another run.

To finish the corpus, relaunch the same two jobs. `--skip-done` reads the
JSONL already in `out/census-white-*`, so a second run costs only what is
left, and the batch lists still have to be rsync'd to each node -- `--each`
reads its list in the tree and `out/` is gitignored:

    rsync -a out/census-white/{naive,occt}-batches.txt \
      <node>.local:~/.config/onto/work/brick-icons/out/census-white/

`scripts/census-ingest.sh 900` rebuilds corpus.db on an interval while it
runs, and `scripts/bake-thumbs.py --source census-white-naive` afterwards is
what puts new parts on the wall -- indexing alone does not, and it is
idempotent by render sha so it only costs the new ones.

**These numbers are not comparable to `out/census`.** Strokes add a ~1px band
outside the fill boundary everywhere, moving `extra_dist_px` 99th from
~0.45px to ~1.01px on every part. The facet is worth having for its drawings,
not its measurements.

## In flight: the library-scale silhouette census, now on `studio`

Eight detached shards (4 naive, 4 occt) run
`scripts/compare-silhouette-truth.py` over `out/census/parts.txt` — 8,235
unprinted library parts, the corpus the 21-part `unprinted` list samples.
`scripts/run-census.sh` starts or resumes it; every shard streams JSONL and
skips what it already has. Read progress with `scripts/census-report.py`,
which prints coverage per engine and ranks the worst parts.

**It runs on `studio` now, not here**, in the onto working tree at
`~/.config/onto/work/brick-icons` — the rows this machine had collected were
copied there first, so the shards resumed rather than restarted. Bring results
back with `onto fetch studio:brick-icons/out/census .` and merge; a shard
writes only its own file, so nothing conflicts.

**Studio reproduces this machine's numbers exactly** — `3001` gives 14590
extra px on naive and 14584 on occt on both — so its rows merge with the ones
already collected. That is not free, and two things buy it:

- **`resvg` must be the 0.47.0 the lock pins.** Brew now serves 0.48.1, and
  resvg's antialiasing *is* the comparison reference, so a node on the wrong
  one produces plausible numbers that mean something different. Studio has the
  0.47.0 binary copied over and sha256-verified, at `~/.local/bin/resvg`.
- **LDraw must be the same snapshot.** `complete.zip` is rolling, so fetching
  it on a new machine gets a different library. Studio's copy was rsynced from
  here and verified with the manifest command in `scripts/external-deps.lock`:
  36603 files, `5f855079…`.

**Two dependencies are missing from `pyproject.toml`.** The census script
imports `scipy`, which nothing declares, and the `occt` engine needs the
`cadquery` extra on top of `occt`. A fresh checkout installing `.[occt]` gets
neither, and fails at the first import. Worth fixing in `pyproject.toml`
rather than remembering.

What it is for: the oracle needs no golden and no eye, so it answers at
library scale the two questions 21 parts cannot — which parts either engine
omits real geometry from, and how far `occt`'s silhouette sits from the part's
own polygons, which is the open blocker on making it the default. On the parts
both engines have measured, **naive omits real geometry more often than occt**
(roughly 11% against 5%), though occt's failures are far larger when they land.

**occt segfaults on some parts, and it has killed its shards three times.**
The crash reports are all one frame — `SIGSEGV` in
`ShapeUpgrade_UnifySameDomain::IntUnifyFaces`, OCCT's own C++ — and `92738`
under `--engine occt` reproduces it on demand, exit 139. Five parts are known
to do it: `92738`, `u9236c03`, `76110p01`, `u9105p01c04`, `47326p01`. A native crash writes
no row, so each shard now names the part it is rendering in `<jsonl>.inflight`
and records it as `ProcessDied` on the way back in — which means **a shard that
dies needs one restart to get past its killer, and a second run to make
progress.**

`scripts/census-shard.sh` does that restarting, and every shard runs under it
now — `run-census.sh` launches shards but does not watch them, so one crash
costs that shard the rest of the night.

**The whole census is one onto job**, `scripts/census-run.sh`, which starts
every shard in parallel and waits. It is one job rather than eight because
onto locks a working tree to a single job, and that is the right shape: the
census is one workload on one tree. `onto jobs` shows its CPU and peak group
RSS; `onto logs -f <id>` follows every shard interleaved, with a progress line
joining them every five minutes.

**Shards are split per engine, not shared.** The two engines run at different
rates and are rarely the same distance through, so a shared split spends half
the machine on whichever one is nearly done. `scripts/census-reshard.py
<engine> <n>` re-splits just that engine's unfinished parts into n fresh
shards, leaving out anything already recorded in any of its JSONL files, so no
work is repeated and old files stay as the record. Studio runs 3 naive and 5
occt against its 8 performance cores — naive had 22 core-hours left against
occt's 102, and occt is the blocker.

**The census's renders are NOT the store's renders, and they cannot be
promoted into it.** `--keep` saves what the oracle drew, and the oracle draws
strokeless on purpose — `--line-width 0 --silhouette-width 0`, so fills carry
the silhouette with no stroke overhang to subtract from the comparison. The
store's canonical render is the ordinary stroked drawing `db.canonical_argv`
names. Copying one into the other puts a file under a key describing a
different drawing; it was tried and backed out. `out/census/renders` is
evidence for a finding, to be looked at beside the numbers. The store gets
filled by its own job, which is part 2 of the database plan.

**The per-part cap is 120s, it does not bound wall clock, and the tail is
worse than it looks.** SIGALRM lands between Python bytecodes, so a part stuck
inside OCCT or shapely runs straight past the cap — one measured 695s against
it. Worse, when the shards were stopped on 2026-09-04 at 23:18, **all eight had
written nothing since 22:57**: twenty-one minutes of eight-way render time with
no row to show for it, and no timeout fired in any of them. The four occt
shards were on `4480c04`, `7757`, `85834` and `12890`. Treat a cap as a
throughput hint, not a guarantee, and read progress from the log's mtime rather
than from the fact that processes are alive.

About a fifth of the corpus hits the cap, burning roughly 40% of the CPU on
parts that record nothing but "too slow". A `TimeoutError` row is a
rendering-cost finding, not a defect.

## The corpus database

`docs/superpowers/specs/2026-09-04-corpus-database-design.md` is the design and
`docs/superpowers/plans/2026-09-04-corpus-database.md` the plan, and part 2 —
the job that fills the store — has its own plan at
`docs/superpowers/plans/2026-09-04-render-store.md`. **Part 1 is
built and its tasks are checked off**: `brick_icons/db.py` holds the schema and
every accessor, `scripts/build-corpus-db.py` rebuilds `corpus.db` from files,
and `tests/test_db.py` covers it.

**Part 2 is built and running.** Every task in the render-store plan is checked
off but the last, which is Mike's to take (below). `brick_icons/batch.py` holds
the guard both batch jobs now share, `scripts/build-render-store.py` renders a
part list into the store, and `scripts/run-render-store.sh` shards it:

    scripts/run-render-store.sh 8 180 naive     # RETRY=1 to re-take timeouts
    scripts/render-store-report.sh              # where it has got to

Parts 3 and 4 — the lab's findings view and the regression gate — are unwritten,
each its own plan.

**The store run needs a second, slower pass.** Resume treats every logged part
as done, so anything the per-part cap cut short is dropped rather than retried.
`RETRY=1 scripts/run-render-store.sh 8 600 naive` takes exactly those, and a
`ProcessDied` part is still never retried. Run it on a quiet box: the first
22 parts timed out at 23% against a desktop running Chrome, and the renders are
single-threaded at ~80% CPU each, so contention is the whole story.

Two decisions taken 2026-09-04, so they are not re-argued from scratch:

**One pass, iso only.** The store holds one canonical render per part per
source, all at iso — the pose the goldens already use. This inherits their
blind spot knowingly: no golden combo sets `--angle`, so nothing here says
anything about other poses, and the one bug that hid was every round part
crashing the naive engine at a side elevation. A second pose costs about 110
CPU-hours per engine — the renders, not the disk, which is ~115MB — so the
version worth proposing later is a side elevation for the parts the database
can already single out, round ones and anything the census flagged, not
another whole pass. Adding a pose needs the pose in the file path, since
`config_key` distinguishes them in the table but the path does not.

**The census's renders stay out of git for now.** They live in
`out/census/renders/<engine>/`, gitignored, with rows in the database. Roughly
16,500 of them at full coverage, ~230MB.

**`db.census_trees()` is the one definition of where those renders are, and a
caller that keeps its own list is a bug.** The census runs one tree per node —
`out/census`, `out/census-naive`, plus run 1's archive `out/census-run1` — so a
caller looking only in `out/census` indexes one engine, returns a smaller number
than it should, and raises nothing. That is the shape that reads as "the census
hasn't finished yet". `rebuild(census_dirs=None)` calls it; pass a list only to
index something narrower.

Each tree is imported as **its own run**, which is the only thing separating
pre-fix rows from post-fix ones: `out/census-run1` is not a disjoint set of
rows but a literal *prefix* of the live files, same filenames continued in
place, and the rows carry no timestamp or commit. Post-fix occt rows are
therefore `run(out/census) EXCEPT run(out/census-run1)` — 2,517 parts, matching
the count `CENSUS-RUN2.md` records as never attempted. **Beware the run ids:**
run 1 in the database is `out/census`, the live tree; the archive is run 3.
Read `args.dir`, never the id.

**The database cannot tell you which code produced a timing, and two traps
follow.** `runs.commit_sha` is whatever was checked out when the *rebuild* ran,
not what produced the rows — it says nothing about the engine that timed them.
And a run is a directory, so job `62bb81bd`'s pre-fix rows sit in `out/census`
beside the backfill's HEAD rows and share a run id. Comparing engines off the
database alone therefore reads occt as 1.16x slower than naive when it is
about 2.5x faster; `scripts/census-plot-engines.py` reads the HEAD timings from
`out/census/backfill/*.jsonl` directly for that reason. Accuracy is unaffected
— the SVG is byte-identical across the perf commits — this is a timings-only
hazard.

A part drawn by two trees under one engine is **one row**, won by whichever
tree sorts last — the nodes run an engine each so nothing collides today, but
an archive carrying renders would, and the render total would not move. The
rebuild counts it as `replaced` rather than leaving it silent. Renders sitting
directly in `renders/` instead of `renders/<engine>/` are skipped: three
`<part>.occt.svg` files from an early smoke run are there, and their stem would
file a row under a part id that does not exist.

**`corpus-grouping` was cut before `census_dir` became `census_dirs`** and its
`_rebuild()` test helper still passes the old name in four places, so its
tests raise `TypeError` rather than conflicting. It matters only if that
branch is ever revived; nothing on main or in v2 carries it.

**The tracked store is bigger than that, not equal to it.** Measured on the
first stored renders, the canonical stroked drawing has a 29KB median and a
long tail — `0901` is 699KB of real geometry, 1481 elements, already at 2dp, so
there is no precision bloat to trim. That puts the naive half between 230MB and
640MB, and the run leaves `renders/` **uncommitted** for that reason: the
rendering is the expensive half and it is safe on disk, so committing later
costs nothing. Firm the number up with `du -sh renders` and decide then.

The decision that shaped it, argued in conversation: **a render is the most
expensive artifact this project makes, so `renders/<source>/<part>.svg` is
tracked in git and the database is derived from it.** Not the other way round.
Store the SVG plain rather than gzipped — git's own zlib and delta compression
are what make a re-rendered part nearly free, and a pre-compressed blob defeats
both. `corpus.db` is gitignored and rebuilt by walking `renders/` and the TOML.


## The corpus wall — merged to `main`

A pan/zoom canvas showing every one of the 24,591 parts as one cell, thumbnail
where a render exists and a status color where none does. Merged as `d54ca18`;
all 23 tasks of `docs/superpowers/plans/2026-09-05-corpus-wall.md` landed.

Run it: `.venv/bin/python -m brick_icons.lab` and `cd lab && npm run dev`, then
`/corpus.html`. `scripts/index-census-renders.py` indexes census renders and
`scripts/bake-thumbs.py` bakes the sheets; both are idempotent.
### 2026-09-06: the wall, after a day of it

Committed on `main` through `a3f5b90`, **unpushed**. All of it is live at
`/corpus.html` with `.venv/bin/python -m brick_icons.lab` and `npm run dev`
running.

**A schema bump means restarting the lab server on 8792, and it is part of
landing one rather than something to notice afterwards.** The server is
long-lived and `scripts/census-ingest.sh 900` rebuilds `corpus.db` from the
working tree every 15 minutes -- so a bump goes live on the next tick,
underneath a server still holding the old schema, whether or not anyone
restarted anything. Every cells request then fails (`no such column: source`
was schema 2's version of it) and the wall draws blank, which reads as a
frontend fault and has cost an hour twice. `db.py` has no `ALTER` path at
all: `SCHEMA_VERSION` goes up and a rebuild recreates the table. Restart
8792, and say in the commit that you did.

**What a cell knows.** `part_years` carries first year, last year and set
count for 9,269 parts, derived from Rebrickable's public dumps by
`scripts/fetch-part-years.py` into the committed
`tests/goldens/part-years.csv` -- `db.rebuild` reloads it, because a rebuild
drops the database and the ingest cron rebuilds every 15 minutes.
`brick_icons/tags.py` turns those plus the library's category and flags into
tags: sticker, minifig, technic, duplo, printed, obsolete, retired, popular,
obscure. Retired means the last set is two years back; obscure covers the
sideline themes whatever their set count; a part the catalogs do not list gets
neither popular nor obscure, because that is missing data rather than rarity.

**What a cell shows.** Its state color, and now: a slash corner to corner when
it is undrawn and bordered; its state's border over the thumbnail when it is
drawn (under the drawing at the vector rung, over it on an opaque bake); a
gray R bottom-right when retired and a goldenrod star top-left when popular;
its years top-right and its part number bottom-left past 110px; and a wash
over the whole cell when retired, painted by the viewer at
`params.retiredWash` rather than baked -- **the bake has one ground again**,
and changing how a retired cell looks costs a repaint, not 7,600 rebakes.
Out-of-scope cells are not squares at all: a lavender sticker glyph, or the
category's initial, at 60% of the cell.

**What is out of scope**, in `db.OUT_OF_SCOPE_CATEGORIES`: `Sticker` and `|`
(LDraw's mark for a part nobody at LEGO made -- Circuit Cubes, Brickstuff,
Hubelino, BuWizz). 2,794 cells. Separately, `~Moved to` redirects are hidden
from the view rather than dropped from `parts`: a cell's sprite position is
its index over the whole corpus, so removing them would renumber every sheet.
Checkboxes in the filter bar bring both classes back.

**A `wontfix` defect has its own state** and its own count. It used to be
counted as open, so a fault someone decided to live with painted exactly like
a live one.

**Chrome.** The lightbox is a modal portaled over the shell header, showing
the part as every slot drew it, with links out to Rebrickable, BrickLink,
Brickset and the LDraw library, an `Open in lab` link (`index.html?part=<id>`)
and a form that files a defect against the slot being viewed. A drag or a
wheel drops the hover card. A slot change keeps the old drawings up until the
new slot's cells and sheets are both in hand. A pan stops a panel width plus
30px past the wall's edge. Numeric params carry units through a resolved
schema, since a legacy `ConfigField` cannot hold one.

**Bugs found and fixed along the way, worth not re-finding:** the vector rung
canceled every raster in flight on each camera frame, so a zoom threw the work
away and started over; the same cancellation was in the loose rung, where a
dropped image was never re-requested; `engine_for` took everything after
`census-`, so both white slots asked for measurements from an engine called
`white-naive` and joined to nothing; and two bakes running at once dropped
5,110 entries from two slots' `baked.json`, which the wall reads as "stale"
and draws as a blank cell (that was the 29111 report). The last one is why
`e60f811` writes sidecars atomically -- and why only one bake should run at a
time.

**The blur after a slot change is fixed** (`f9a3801`) -- the "SVG pop-in, or
possibly even mipmapping" report. A zoom is not what broke it; switching
slots is, and it is only visible if you switch while zoomed in. Two causes,
either enough on its own. `setLevel(32)` on a slot change threw away the rung
the camera asked for, and nothing recomputes the level but a camera move, so
the wall sat on the 32px sheet until the next wheel tick. And
`useVectorThumbs` cleared its raster cache through `setRaster`, which the ref
the work-splitter reads does not see until the next commit -- so the new
slot's cells were matched against the old slot's rasters, which a parked
camera makes look exactly the right size to keep, and they were neither drawn
nor redrawn. The second one *is* a regression from the slot hold (`1117576`):
the blank frame it removed used to give the cache clear a commit of its own.
**The level belongs to the camera, not to a slot** -- every slot lays out the
same 24,591 cells at the same size, so nothing about a slot change should
touch it.

**Still open.** Badges and captions are not toggleable, and Mike wants them
to be. The census draws the `~Moved` redirects, which are hidden on the wall
and can never be worth rendering -- skipping them in the batch lists would
give back whatever share of the run they are. A 512px baked level between the
128px PNG and the SVG was considered and deferred once the vector rung got
fast; it would cost roughly 600MB per slot.

**`~/src/pezlie`** (formerly castleblack, repo `orochi235/pezlie`) holds the
design for pulling the wall out into two domain-free packages, with this corpus
as the first host -- `docs/superpowers/specs/2026-09-07-abstract-wall-design.md`.
The earlier `wall/README.md` it superseded survives only at `a1fffd0`. The lab's
`/wall` page draws the corpus with its `WallView`, installed from npm as
`pezlie` (`PEZLIE=~/src/pezlie` swaps in a checkout's source); the spec it draws
from is `lab/src/wall/spec.ts`. `/corpus` still runs on this repo's copy.

**Grouping is on the wall.** `corpus-grouping-v2` merged, giving the sidebar
four groupings -- nothing, coverage, category, release year -- an order and a
color ramp, category and class facets with live counts, and band labels over
the blocks. Design and plan:
`docs/superpowers/specs/2026-09-05-corpus-grouping-design.md` and
`docs/superpowers/plans/2026-09-05-corpus-grouping.md`.

**`corpus-grouping` -- the older, 20-commit branch -- is not merging, and
that is a decision, not a backlog item.** It carries the same grouping core
(`grouped.ts` and `layout.ts` are byte-identical to v2's) on top of a second
Rebrickable pipeline of its own: `brick_icons/rebrickable.py`, a
`part_facts` and a `part_colors` table, `scripts/import-rebrickable.py`, and
a `cells.py` that sends `cat` as an index into a `categories[]` array plus
`year`/`uses`/`ncolors`. Main already answers all of that from `part_years`,
`tests/goldens/part-years.csv` and `tags.py`, offline and without a network
fetch of 1.5M inventory rows -- which matters, because the ingest cron
rebuilds every 15 minutes. Its `useCells` also predates the slot hold and
returns a bare body rather than the `{cells, source}` pair. **The one thing
it has that main does not is a color count per part**, which is why its tint
offers `colors` and v2's offers `year` and `sets`. That is being added to
main's own pipeline instead, as a `colors` column on `part_years`.

**Band labels overlap the top cell row when the whole wall is fit to width.**
`grouped.ts` reserves `headerRows * pitch` of world space above every block,
but `paint.ts` draws the label at a fixed 18px (outer) or 11px (inner), so
below roughly a 20px cell the text is taller than the gap it was given. There
is a width guard (`MIN_LABEL_PX`) and no height one. Zoomed in, labels sit
clean.

**windease cannot lay out this wall, and the caret already has what it offered.**
`gridStrategy.layout` is O(n^2): 6.4ms at 250 items, 18.7s at 16,000, 44.7s at
24,591 — measured, exponent 2.0 across the range. Its `focus/resolve.ts`
`directional()` is the same score function `lab/src/corpus/caret.ts` already
uses (nearest center along the axis, plus a cross-axis penalty), and taking it
from windease would mean a `Store` node per cell. Do not re-propose it for the
corpus wall. It stays the right tool for slopboard, which lays out tens of
panes and not tens of thousands.

## Lab decisions from 2026-09-04, none of them in the code

**The three layout buttons name windease's own strategies.** windease
(`~/src/windease`, its own repo, reaching the lab as a labkit dependency) ships
`grid`, `split`, `stack`, `strip` and `floating`. The lab reimplements three of
them as CSS classes in `lab/src/app.css`, which is how `grid` came to lay four
panes out in a row of four — windease's grid auto-balances. The `:has()` column
counting there now is a stopgap standing in for that; the panes should become a
windease zone.

**A key that temporarily arms a toggle gets its own half-pressed state**, not
the on state — `.pose.is-armed` against `.pose.is-on`. A clicked toggle stays
until clicked again; a key-armed one returns on release, and drawing them alike
makes the button look stuck. Alt on the loupe is the first case; write the next
one the same way.

**Two asks are blocked on the same missing seam.** labkit's `StringNode` offers
`placeholder`, `maxLength` and `debounce` and nothing else, and its node tree
has no read-only text leaf. So committing the part field on Enter, and showing
the selected part's name inside the settings panel, both need the lab's first
custom control (`f.custom` + `controls`). Worth building once. The part field
is throttled with `.debounce(400)` meanwhile, and the trial titlebar already
reads `3001 - Brick 2 x 4`.

**labkit is pinned to the released `@weasel-js/labkit@^1.4.0`.** One labkit
commit landed after that tag — `a2c5318c`, bundling declarations from built
types rather than source — so if a labkit type ever resolves oddly, that is
why and 1.4.1 is the fix.

## Read first: there are two threads now

**Branch state (2026-09-04):** `labkit/annotations-arc-5` is fast-forwarded
into `main` and the whole arc is on it. **`main` is 27 ahead of `origin/main`
and nothing is pushed.** The `BRICK_GOLDENS=full` run that gates the engine
files this arc touched — the colour-to-color rename across `hlr`, `occt`,
`shade`, `trace`, `unwrap` — finished green at 00:59 (751 passed, 4 skipped,
18m04s), before the two lab-only commits on top of it; a lab commit cannot
move a Python suite. Only the tail of that run's log survived, so the
`BRICK_GOLDENS=full` on its command line is inferred from the duration and
from three tests un-skipping, not read.

**labkit is pinned to the released `@weasel-js/labkit@^1.4.0`.** The `file:`
link to the weasel checkout is gone, and with it the requirement to rebuild
that checkout before the lab could see a kit change. `lab/vite.config.weasel-src.mts`
still exists for running against weasel source when a kit change needs to be
seen before release — it is opt-in with `--config`, never the default.

The **corpus lab** — a local web app for inspecting renders and tracking
defects — is the active one. The engine thread below it is unchanged and still
true; skip to it if you are here for `occt`.

### The lab, and what is in it

Design: `docs/superpowers/specs/2026-08-31-corpus-lab-design.md`. All five
plans in `docs/superpowers/plans/` are executed and their walkthroughs run.

Run it: `.venv/bin/python -m brick_icons.lab` and `cd lab && npm run dev`, then
open `http://localhost:5178`. Gates are `.venv/bin/python -m pytest -q` and, in `lab/`,
`npx vitest run && npm run typecheck` (351 frontend tests).

Two instruments. **Part inspector**: a pane per enabled source — `naive`,
`occt`, LDView, an orbitable 3D view, a printed part's decal, and a pixel diff
— sharing one 2D camera, with the pose bar's toggles writing `config.sources`.
**Contact sheet**: a corpus list rendered as one batch job, cells appearing as
they finish, clicking one opens it as a trial.

Also: drag on a pane with `mark` armed to file a defect against what is on
screen (`tests/goldens/defects.toml`, regenerated into this file's Open section
by `scripts/defects-to-handoff.py`); "check goldens" re-renders a part once per
combo and compares each sha256 against `tests/goldens/hashes.txt`.

**The loupe**: hold Alt over a pane for a magnifier that follows the cursor
without moving the shared camera; Alt+wheel sets how much. The pose bar's
`loupe` button makes it stick without the key and `all panes` mirrors it onto
every pane sharing the render fit — the engines and the diff, not LDView or the
decal, which are framed differently. Design:
`docs/superpowers/specs/2026-09-01-loupe-design.md`.

### Traps

- **`.venv/bin/pytest` in a worktree tests the MAIN checkout's library.** The
  venv is shared and its editable `brick_icons` is rooted at the main clone, so
  a console-script `pytest` imports that one -- including whatever is
  uncommitted in it -- and the worktree's own `brick_icons/` never loads. It
  fails loudly only where the branch has a feature main lacks (`test_occt.py`'s
  two full-turn tests); everywhere else it goes green against the wrong code.
  Run `.venv/bin/python -m pytest`, which puts cwd first on `sys.path`, or
  `PYTHONPATH=$PWD .venv/bin/pytest`. A `-m` invocation such as
  `python -m brick_icons.cli` was never affected, which is what hides it.
- **`seen` and `renderSignature` answer different questions — do not merge
  them.** Both ask "is what I am looking at still the run this belongs to", and
  merging them looks obviously right. It is not. `identity.ts`'s `SEEN_KEYS` is
  the three flags a mark's POSITION depends on (`angle`, `shading`,
  `shade_style`), and it excludes `--render-px` on purpose because a fractional
  mark does not move with resolution. `renderSignature` is the part plus every
  flag `renderConfig` passes — about thirty — because any of them makes a
  different drawing. Route `seenMatches` through it and bumping `line_width`
  dims every mark on the pane, none of which moved. "Is this the same drawing"
  and "is this mark's geometry still valid" are two questions.
- **`segments_to_svg`'s short-fragment cull: do not "fix" it by moving it after
  `_chain_line_ops`.** The cull drops a line shorter than 0.6 stroke widths as
  a cap dot, which erased every curve the cadquery engine draws (2463 ops in,
  21 line commands out) because a discretized curve is nothing but such
  fragments. The fix that landed keeps a fragment that is one link of a RUN of
  three or more joined end to end. Moving the cull after chaining is the
  obvious alternative and is wrong: measured, it closes two pinch notches on
  `32062` but reintroduces a 46px wart on a `6589` stroke — the exact thing the
  cull exists to remove — and drifts 18 of the 52 golden cases. A wart chains
  happily to the long strokes either side of it, so chaining cannot separate
  noise from curve; the run can. Landed in `466c8ac` by the cadquery session,
  not re-derived here.
- **The API server does not reload.** `python -m brick_icons.lab` serves the
  routes it started with, so a route added mid-session 404s until you restart
  it — which reads exactly like the frontend being wrong. Three separate
  bugs this session were this. Vite hot-reloads; the Python side does not.
- **labkit's design tokens are `--wzl-*`; only its DOM classes are `lk-*`.**
  Every `var(--lk-border, …)` in this repo silently took its fallback, so
  panels rendered dark-on-dark in the light theme. A `var()` fallback makes
  this fail silently by construction — there is no error to see. Fixed
  throughout; weasel now documents the split in labkit's `RECIPES.md`.
- **A `role="button"` span inside a `FloatingPanel` is dead to a real mouse.**
  The panel captures the pointer on pointerdown and exempts only
  `input, button, a, select, textarea, [data-no-drag]` by element NAME, so a
  span is captured, mouseup retargets to the panel, and no `click` is
  synthesized. A programmatic `.click()` still works, which is how it hides.
  `App.tsx` stops the drag on the panel body; delete that when labkit's
  movement-threshold fix ships. The same shape bit the mark layer over
  `.pane-body`, which captures to pan — `MarkLayer` stops it there too.
- **`jsdom` synthesizes a click whether or not the pointer was captured**, so a
  test asserting "the handler fired" passes against both the broken and the
  fixed code. Neither bug above is unit-testable that way; both were found by
  driving a real browser.
- **`--list` names a FILE of part ids.** The contact sheet's `list` config is
  the lab's own field and must stay in `LAB_ONLY`; leaking it renders every
  part with `--list manifest:spread` and fails the whole sheet.
- **Port 8792.** 8765 is taken by brainhouse and 8791 by an unrelated
  `http.server`; the default moved twice. `lab/vite.config.ts` proxies to
  whatever `brick_icons/lab/__main__.py` defaults to — change both together.
- **Never `sed -i` a file with non-ASCII in it.** macOS sed corrupts multibyte
  characters; it silently mangled a plan mid-session. Use Python or Edit.
- **`cli._config_from_args` still maps args to overrides by hand.** A new CLI
  flag needs a line there as well as its `add_argument`, and
  `tests/test_lab_schema.py` will not catch the omission — it derives from the
  parser, not from the override dict.
- **Two CSS rules reach into labkit internals**, both commented with what
  deletes them: `.lk-trial__title` is hidden so the part title can lead, and
  `.lk-trial__titlebar-actions` is stretched so a contribution can sit at its
  left. labkit has now moved Clone and Reset into that same span, so the
  ordering is worse until the leading-slot fix ships.
- **`LDrawLoader` searches `parts/`, `p/`, `models/` before trying a name as
  is**, so its 404s in the console are its normal search and not a failure. It
  also needs `setConditionalLineMaterial` since three 0.170, and rewrites an
  `s/…` reference to `parts/s/…` itself.

### Traps the cleanup pass left behind

The lab's cleanup list is finished. What is worth carrying forward is not
what was done but the three places where the obvious reading is wrong:

- **`caveat` is gone from the `Source` type** — a pane carries a bare label
  and an optional `note`, which is a measurement it made, not a standing
  remark about the source. Do not reintroduce it.
- **A `%2F` in a path never reaches a route handler.** Starlette leaves it
  encoded, so `/api/artifact/{key}/{name}` does not match and the caller gets
  a 404 from the router. A traversal test written against that URL passes
  whether or not the guard exists — `_artifact_path` is tested directly for
  that reason.
- **`[data-no-drag]` says "do not drag me", which is not the same as "this
  press is mine".** Marking `MarkLayer`'s marks stopped the pane panning under
  them, but a press on one still reached the armed layer beneath and started a
  fresh mark. A layer that both draws and holds targets has to start its draw
  on itself, not on whatever was pressed.

### What the walkthroughs actually established

Not re-derivable from a green suite, and each cost real time:

- `3001`'s studs point up in the 3D pane, and `top`/`left` agree across all
  four panes — the LDraw Y-flip and the longitude sign are both right.
- Orbiting fires exactly one LDView render per settle, not one per pointer move.
- The lab's `outline-flat3__3941` digest is `d53feb17…`, byte-identical to an
  independent `shasum` of a fresh CLI render and to `hashes.txt`. The lab's
  golden answer means what pytest's means.

### Upstream

Linked, not pinned — see the link paragraph above for how to advance it.
labkit ships `AnnotationsApi.selection()` and `setSelection()`, and the styling
contract is in its `docs/RECIPES.md`. The `FloatingPanel` capture is filed
upstream, not fixed, so `App.tsx`'s drag-stop stays. The `.pair()`-vs-`pack`
question and the leading titlebar slot are filed and open.

`usePanZoom` is exported standalone, for a lab that hosts its own renderer
through `surface` — which is what `lab/src/panes/camera.ts` is. Nobody has
checked whether its view shape matches what an annotation target wants.

The icon set is reachable as `import { Icon } from '@weasel-js/labkit/weasel-ui'`
— the bare barrel does not carry it. The pose bar's layout selector draws from
it. `weasel-ui` is the passthrough for every kit primitive, so importing
`@weasel-js/ui` directly is never the answer.

Sidebar sections can now be torn out into workspace tiles (`undockAs`), but a
section undocks WHOLE, as one panel: our six settings sections would become six
tear-out controls and six panels. Putting the render and color flags in one
tile means making them one `sidebar` contribution with both groups inside it,
not two contributions — so this is a restructure of the panel, not an
annotation on it.

**Sidebar drag-to-resize is in the linked tip** (`21b0582a`): the sidebar and
content well are a two-pane windease strip whose seam is a real
`role="separator"` — pointer drag, arrows, Home/End — with the width persisted
per trial as `TrialRecord.sidebarWidth`. Nothing here needed changing for it:
we use neither `--lk-trial-sidebar-w` (which stops meaning anything) nor
`<TrialBody>` (for chrome you compose yourself). Nobody has driven it here yet.

Do not wait on any of it; every item has a working local workaround.

### The annotations overlay owns pane input

`paneSpec().marks` now answers "does this pane take marks *right now*", and
`config.marking` is half of it, so a target — and the `.lk-annotate__input` box
that covers a pane and takes every pointer event it would otherwise pan with —
mounts only while marking is armed. **Filed defect marks are therefore hidden
while it is off**, which is what the toggle promises; the Defects panel still
lists them. The trial also starts on `rect`: an instrument declaring only
`annotations` opens on `select`, where a drag marquees rather than draws.

**Still open: whether the camera should stay live *under* an armed overlay.**
`usePanZoom` above is the likely answer. Nothing here is visible to jsdom —
all three were found driving a browser.

A projected mark could not go stale, because the projection passed the live
config to `marks.add` and re-ran on every config change. `buildDefect` fills
`seen` from `POSITION_DEPENDS_ON` again — the TOML store never stopped keeping
the field — and `projectDefects` dates each mark by that. A record filed
between `f1638fc` and `d6d9293` carries `seen = {}` and never goes stale, which
is what labkit's `isStale` does with an absent key by design.

## The engine thread: one checkout, no branches

`occt-port` is merged and both its branch and its worktree are deleted, so
this is a single-checkout repo again and the two-workstream protocol below is
history — kept because the lesson still applies if the repo is ever split
again. The port's task briefs, reports and review diffs survive under
`.superpowers/sdd/` (gitignored), moved out of the worktree before removal.

Landed: `50950`'s elliptical wall, arcs read off the projected conic rather
than HLR's BSpline approximation, and a silhouette contour for the OCCT
engine. The defect list below is rewritten against the merged corpus.

## Corpus review 2026-08-31 — the acute-angle family, diagnosed and fixed

One cause explained the boreholes, every gear centre, and the axle's notch
pockets: **`arcfit.fit_edge_arcs` MOVES a fitted chain out of `out["2"]`, and
`occt.authored_loci` built its loci from `out["2"]` alone.** Every chain arcfit
claimed was therefore structurally undrawable in `occt` — silently, because a
locus that matches nothing is not an error. It is the chains at acute junctions
that arcfit claims, which is why the symptom picked out axle holes, gear hubs
and notch pockets and left plain boxes alone. `3941` lost 40 of its 120 type-2
edges that way; `3649` lost 200.

Three fixes, all in `occt.py`:

- fitted chains reach `authored_loci` through `out["fit_arcs"]`, matched as the
  authored chords (the shape's own fragments ARE those chords and miss the arc
  by the sagitta);
- a matched chord fragment is re-read against the fitted circle, so `occt`
  stylizes the chain the way `naive` does instead of drawing two chords meeting
  at a point;
- collinear seg loci merge before matching. `ShapeUpgrade_UnifySameDomain`
  welds collinear edges across subparts, so one fragment can span several
  authored segments and lie inside none of them — `32062` authors its axial
  ridge in five pieces (three `axlehol8` sections plus the two notch spans) and
  gets back one edge running the whole axle.

**`3941`'s naive borehole was never wrong.** The disputed "red herring" call was
right, for a reason nobody had written down: what it draws IS the authored
axle-hole rim — verified edge by edge against the projected type-2 lines, and
against LDView at matched elevation. The near lip is hidden because the front
stud stands 4 LDU proud and, at 30 degrees, its shadow reaches past the lip
(clearing it needs 6.93 LDU of horizontal run against the 4.60 available). Only
`occt` was drawing it wrong, and it drew nothing at all. Re-deriving this costs
an hour; do not re-open it on the strength of the render looking odd.

Two `arcfit` changes, both on the NAIVE path, both re-frozen into the goldens
(12 of 52 cases moved; `A` rises and `L` falls in every one):

- **A neighbouring chord is not a tangent.** It lies half its own sweep off its
  circle's tangent, so on 16-gon tessellation (11.25 degrees against
  `ANCHOR_ANG`'s 15) it reads as a continuation of whatever chain it touches.
  On `3941`'s stud truncation that anchored the fit onto r=4.7 where the chain's
  own vertices sit at 6.8, the residual gate then rejected the chain, and the
  whole truncated quarter drew as a kinked polyline beside the smooth
  270-degree arc. `_fit_circle` now falls back to the unanchored fit when the
  anchored one fails its own residual — and reports zero anchors, so the
  lopsided-chain gate below still applies.
- **`SYM_RATIO` 1.25 -> 3.0.** A real round authored on a slanted plane
  projects to an ELLIPSE, so its sweeps are unequal however evenly it was
  faceted — `54200`'s inner corner is 1.57:1 and drew a 38-degree kink beside
  its own smooth outer ridge. Sited by measurement over the specimen list: real
  rounds run to 2.66, and the first fabricated fit is `32062`'s axle end at
  4.16, which balloons each end into a blob reaching r=6.59 on a part whose
  profile radius is 6.0. Both sides are pinned by tests.

### Still open from that review

- **`4019`'s hub rim.** naive draws a 278.8-degree sweep on a conic of
  semi-axes 13.79 x 10.67; `occt` has that locus, matches one of the eight, and
  draws a different conic (14.88 x 9.11) instead. **Not** `UnifySameDomain` —
  building the shape without it changes neither the sharp-fragment count (481)
  nor the match (1 of 8). Undiagnosed.
- **`4070` (occt): the base ledge's top edge is TRUNCATED, not gone** — it
  draws as two short stubs, one at each end, with the whole middle missing.
  `4070` has ZERO arcfit-claimed edges, so it is not the family above. Still
  the cleanest reproduction of a dropped edge on a simple, fast part. It used
  to read as a ragged dotted line because the fill seam underneath was a
  1.2px staircase; that seam is straight now, so what is left is purely the
  missing stroke. See the memory note for three disproofs and the one
  segment that measures as naive-only.
- **`4070` (occt): a dark unstroked wedge past the SNOT stud's outer rim**,
  at roughly 1:30 on the stud, lying on the front wall where naive draws
  plain wall. It is fill op 7 of 11 — a GRADIENT (so a curved wall span,
  not a plane), depth -0.59, bounded by 4 arcs and 0 lines. So a stud
  cylinder's span polygon is painting outside the stud's own silhouette,
  the class `_refine_order_clips` calls "a wall span polygon overhangs its
  own silhouette". Both spans measure span_deg 180, so it is NOT the
  full-turn/end-on-cylinder case. Undiagnosed; predates the fill work
  (0 pixels move across it).
- **`32062` (occt): both bottom notches carry two stray fill elements
  each**, and they are the SAME defect twice — the pairs sit at
  (66.3, 92.2)/(156.5, 137.3) and (67.3, 93.8)/(157.5, 138.9) in a 700px
  render, an offset of exactly (90.2, 45.1), which is the notch spacing.
  Each notch gets a 9.8 px^2 three-vertex `#5e5e5e` triangle with a 0.6 px^2
  black one inside it. Rank the emitted fills by area to find them again;
  they are the four smallest of 26 subpaths. Undiagnosed — spotted on the
  face sheet, never chased. Something is also off on the BACK EDGE of the
  frontmost bottom notch (naive-vs-occt diff component, 2028 px centred
  (438, 352)); not characterized at all.
- **`3673` (naive): only the front notch has its rounded end pocket.** Also
  zero arcfit-claimed edges. The earlier guess that this and `32062` were one
  bug is dead — `32062`'s was the locus gap, and `3673` has no chains at all.
- **`99781`: a vertical line right of the hollow SNOT studs is missing.**
- **`6589`'s misaligned halo on the naive path — diagnosed, unfixed.** It is
  the counterbore separator refit, and it does sit under the 10x cap: two
  refits, the authored r=16 ring onto r=12.80 (sweep 121.72 -> 220.79, 1.81x)
  and the authored r=12 onto r=11.33 (180.00 -> 344.69, 1.92x). `6589.dat`
  authors circles only at r=9, 10, 12 and 16, so both are fabricated.
  `SEP_REFIT_MAX_GROWTH` bounds the ANGULAR span only; the refit is free to
  land on a circumcircle of any radius, which is what needs a guard. `occt`
  draws the authored set and is right here.

## Read this before calling the port nearly done

**`occt` has fills now.** `occt.visible_segments` returns one face per planar
face of the sewn shape and one per limb-cut span of each cylinder, cone and
elliptical wall, ordered by `shade.order_faces` against each curved face's own
exact surface. `--engine occt --shade-style flat3` fills all 21 parts of the
`unprinted` corpus with 0 render failures:

    .venv/bin/python scripts/compare-engines.py --combo outline-flat3 \
      --parts unprinted --sheet /tmp/sheet.png

`OCCT-MIGRATION.md` is still the roadmap. Items 1 and 2 are done; 3, 4 and 5
are not, and `occt` is still not the default.

**Look at faces, not at drawings — `scripts/render-face-sheet.py`.** One flat
color per fill element, strokes dropped, over any part list:

    .venv/bin/python scripts/render-face-sheet.py --engine occt \
      --list specimens.txt

The ordinary sheet paints a 2px stroke over every seam, which is exactly
where a fill defect hides. `4070`'s ledge seam was a 1.2px staircase for the
life of the port and only ever showed because the stroke that covers it is
truncated. One pass over the 22 specimens turned up, unchased: `3941`
arrow-shaped artifacts on the top face, `6143` slivers, `3673` stripes,
`3040bp08` fragments, plus the `32062` notch elements listed below. None of
those are in the defects file yet. Note `--debug-colors` is NOT this — it
recolors strokes and leaves the fills grey.

### Where it still differs

Structure agrees across the corpus and the fills shade like naive's: faceted
curves union across their declared type-5 seams and share one gradient, and
face-boundary conics are arc-recovery candidates. `A` rises on the round parts
— which is what `OCCT-MIGRATION.md` predicts — and `L` lands at or below
naive's on 18 of 21 (`3649` 21889 -> 16000, `4019` 3733 -> 2421, `3942c`
1428 -> 402, `4740` 350 -> 16, `99781` 152 -> 75) — all measured BEFORE the
buffer fix below, which moved both engines, so re-measure before quoting.

**The three parts that drew far more line commands than naive were
inheriting a shapely `buffer()` boundary.** It was neither the HLR nor the
fills' own sampling: on strokes-only `outline` all three already agreed
(6 -> 12, 49 -> 49, 97 -> 95), and their fill faces reached `fill_ops` with
FEWER vertices than naive's (`4589` 854 against 1320). `fill_ops` added the
rest, in the two stages that hand a region between elements on a coverage or
order decision. Both bound that region with a `buffer()` whose round joins
tessellate at ~0.05 px, and the fragments cut against them keep every vertex
— on a boundary sitting half a stroke off the true arc, where no arc
candidate can absorb it. 1020 of `32062`'s 1290 fill segments were shorter
than a quarter pixel, in runs up to 104 long.

`_stroke_band` is FIXED: it simplifies itself now (`DECISION_SIMPLIFY`), and
cleaning the band rather than the pieces cut from it is load-bearing —
simplifying the donated piece instead moves the donation fixpoint and swaps a
31px tone sliver on `32062`'s axle end. `4589` 498 -> 88 and `32062`
1377 -> 424, gated by
`test_a_fill_boundary_carries_no_stroke_band_tessellation`. Naive fell too
(90 -> 73, 435 -> 377) since the band serves both engines.

**The render goldens are re-frozen for it, and the whole drift is measured.**
All 29 strokes-only `outline` and `wireframe` cases are byte-identical — the
band and the refine pass only bound fills. All 23 `outline-flat3` cases shed
vertices: `3649` `L` 21889 -> 12630, `4740p03` 5621 -> 5055, `4019`
3733 -> 3333, `3941` 1417 -> 1186, `3673` 1015 -> 654, `6143` 1059 -> 859,
`32062` 435 -> 393, `4589` 90 -> 53.

Almost nothing moves on screen, but "zero pixels" is no longer true now that
the refine rewrite is in the measurement. Counting pixels off by more than 8
grey levels: `32062` and `3941` 0, `3649` 5, `4019` 84 — one sliver in a gear
recess, the trade the rewrite's own note predicted — and the printed parts
carry decoration hairlines that shift, `3040bp08` 2, `3941p01` 41, `4740p03`
367 in 53 components, none bigger than 155 px. Peak grey deltas reach 135
(`4740p03`) and 106 (`3941p01`) on those hairlines. Rendered before/after
pairs were compared for all of these; nothing structural moved.

**`_refine_order_clips` sampled a straight answer.** Two planes' depths are
both affine in screen space, so "is `idx` in front of `j`" is one affine
inequality and the region it wins is an exact half-plane. The pass
grid-sampled it at 1.2 px anyway, which quantized `4070`'s ledge seam into a
staircase and spent 315 vertices per face on it — visible because the stroke
that should cover that seam is truncated to two stubs (a separate HLR bug,
see the memory note). It solves the all-planar case in closed form now and
runs the lattice only on the part of the region a CURVED coverer overlaps,
since only a curved surface can also MISS the ray. `4070` 719 -> 100 against
naive's 104, the ledge face 315 vertices -> 10, and `3673` — the part the
pass exists for — is pixel-identical.

Two traps in that closed form, both of which produce a plausible wrong
picture rather than an error. A coverer occludes only INSIDE ITS OWN
POLYGON, so the take is `region - (geoms[j] AND half-plane)`; clipping by the
unbounded half-plane instead let a face erase area it does not cover, and
4070's ledge top vanished. And the all-planar test has to be per-coverer:
gating on "every coverer is a plane" fell back to the grid for the whole
region because the ledge's lost area also grazed the stud walls.

Parts whose refine regions genuinely involve a curved coverer still run the
lattice and still carry its tessellation (`3941` 51 sub-quarter-pixel
segments in a row, `4019` 64). Simplifying THAT is a real trade — it moves
pixels (a `4019` gear-recess sliver, a NEW `4740p03` hairline) — and nobody
has called it. Gating on the unsimplified area does not avoid it; tried.

What separates the two engines after all that is the span boundary: 42 of the
200 edges on `4589`'s cone-wall ring lie on no arc candidate and emit as
chords where naive's counterpart emits 10. `geom2d._assign_edges` is where to
look; undiagnosed.

### occt-only defects

- **`4070`'s see-through right wall: FIXED**, and the cause was the back-face
  cull. Sewing does not orient faces consistently — 4070's near right wall
  comes back oriented away from the camera and its far twin toward it — so
  culling by orientation dropped a visible wall and the brick's hollow
  interior drew through the hole. There is no plane cull now; `order_faces`
  covers a hidden face by painting it early, and the tone normal is flipped
  toward the camera the way `primitives._flat_face` does. Do not reinstate a
  cull keyed on orientation, and do not orient the shell first: that assumes
  a closed solid, which LDraw parts are not.
- **bbox shifts**: `3941` 1.18, `6589` 5.11. Every other part is under 1.0.
- **`3649` costs 408s** for the naive+occt pair the comparison renders (the
  script does not split them). `order_faces` is O(faces^2) in witness tests
  and 3649 sews 846 faces; ordering 3960's 828 faces alone measured 5.3s, so
  the sort is not the whole of it. Not a blocker; it sets the corpus's pace.

Durable records, none of which this file repeats:

- `OCCT-MIGRATION.md` — what has to exist before `--engine occt` can be the
  default, and what is out of scope.
- `docs/superpowers/specs/2026-08-29-occt-adoption-design.md` — where the OCCT
  engine attaches and what gates it.
- `docs/superpowers/plans/2026-08-28-decal-unwrap.md` — decal extraction.
- `docs/superpowers/specs/2026-08-29-pathops-evaluation.md` — the 2D boolean
  question, settled.
- README, **Golden conformance corpus** — how to run the gates and what each
  artifact is for.
- `docs/occt-port-handoff.md` — the OCCT engine's own open defects, and which
  causes are already ruled out for each. It lived at `HANDOFF.md` on
  `occt-port`, which is this file's path on `main`: one path, two different
  documents, so every merge either conflicted or clobbered one of them. It
  keeps its own path now.

## If you ever split this repo across two sessions again

It cost real work twice, both times the same way: a tree that another session
has checked out will move under you mid-task. Uncommitted `occt.py` was
destroyed by a merge, and three separate measurements had to be thrown away
because HEAD changed between the render and the reading. Check `git log -1`
before trusting a tree you did not just commit to, and commit early in one you
share.

**Merge toward the shared branch, never into the other session's checkout.**
Merging `main` INTO the feature branch first turns the final step into a
fast-forward — a pointer move that touches no working tree, so the other
session's uncommitted files survive. That is how this one landed.

**There is no message channel between two sessions here, and the reason is
structural:** peer registries are per-config-dir, so a `~/.claude-pw` session
and a `~/.claude-msb` one never appear in each other's `ListAgents`. The
protocol is a commit to the handoff the other side reads — which works, but
only at commit latency. Give the two documents different paths up front; one
path holding two handoffs conflicted on every single merge.

## The OCCT engine, as merged

`--engine occt` runs OpenCASCADE's exact BRep kernel for hidden-line removal.
`naive` stays the default and its output is byte-unchanged. `brick_icons/occt.py`
is the only module importing OCP; it is an optional extra and raises rather
than falling back, so a part it cannot draw fails loudly instead of being
reported as a pass.

Faces reach `HLRBRep_Algo` as occluders only. The drawn candidates are the
edges LDraw states, which is what keeps a faceted part from exploding: an
unauthored tessellation boundary is never a candidate, rather than a candidate
filtered out.

Both defects this section used to list were the locus gap above, not what they
looked like. `32062` "losing every arc" was never a missing primitive — its
arcs are arcfit chains, and `occt` had no locus for them. `3941`/`6143`
"rendering their truncated studs whole" was the arcfit anchor bug: the
truncation chain was rejected, so the cut drew as chords. Both fixed; see the
corpus review above.

`50950` is fixed: its wall is a true ellipse, which `frame()` rejected as
shear, so no face was built and the slope had no occluder at all. It now draws
3 arcs against naive's 3 and matches naive's shape, closing the unprinted
corpus at 17 of 17.

**`4589` and `3942c` no longer reproduce the cone-base-ring loss** — the ring
is present in both engines and `4589` draws MORE arcs than naive (23 -> 27),
which is not the signature of losing one. Neither was measured the way `50950`
was, so treat this as a symptom that stopped rather than a cause that was
found; `3942c` sitting 4 arcs BELOW naive (32 -> 28) is the loose end.

The rest match naive's shape, and several are markedly cleaner — `3649`,
`4019`, `6589`, `3673` and `32062` each draw less ink for the same drawing.

**`L` counts now run above naive's on curved parts** (`99781` 109 against 29,
`3942c` 56 against 27). That is the silhouette contour, which the OCCT engine
gained this round and which re-fits arcs only where a DRAWN arc exists to snap
to; a curved surface's profile has none. It is SVG size, not ink — the contour
carries outline the per-edge strokes never had, cutting ink naive has and occt
misses from 537 to 378 on `99781` and 335 to 119 on `6143`. It should
evaporate when fills supplies real faces. Do not chase it with a coarser mesh:
the deflection is a quarter pixel because coarser chords poke out from behind
an exact arc stroke.

Evidence for the open two lives in `docs/occt-port-handoff.md`, which also
records, for the stud, which causes are already ruled out.

**The gate is unprinted parts only**, because a print is authored as ordinary
geometry and a strokes-only combo cannot tell it from the part; printed parts
gate `outline-flat3` instead. `tests/goldens/manifest.toml` has the reasoning
and the substitutions.

**Review renders at 0.65 stroke opacity**, not full — `scripts/compare-engines.py
--sheet OUT.png` emits the naive|occt pairs that way. Single strokes read gray
against doubled ink's black, which is how naive's 30–55% duplicate ink becomes
visible at all.

**`--debug-colors` gives every drawn element its own color** in emission
order. Bare, it is a 12-hue cycle (`trace.DEBUG_PALETTE`) — use it to ask which
element owns a vertex, which a black outline cannot say. `ramp` instead fades
light to dark across 6 elements then steps the hue, so position within a run
and which run both read at once; `ramp=N` sets the run length, and `ramp=100`
trades adjacent-step contrast for coarse structure. It already shows the outer
silhouette is not one contour but many fragments, with the color changing at
each tangent jog. Opt-in; the goldens do not pass it.

**`--part-label` stamps the whole render tag**, not just the part id:
`3941  naive  30,45  outline` (`cli.render_tag` — part, engine, angle,
shading/style, `opacity=` below 1). Engine and angle print even at their
defaults, because a sheet is read after its command has scrolled away. Pass it
on every render meant for human eyes; it is opt-in and the goldens do not pass
it, so it cannot move the byte-diff gate. `compare-engines.py --sheet` needs it
not — montage already labels tiles `{part}-{engine}`.

**Do not trust any per-part table you find written down, including that one.**
Every recorded table in this repo has gone stale within a day of being
measured — the design doc's, the task-7 report's, and three of mine.
`scripts/compare-engines.py` re-derives it in ~10 minutes and is the only
number worth quoting.

## The decision the merge creates

The stray-geometry defects under **Open** live in
`hlr._visible_segments_analytic`. The standing instruction was not to fix them
because the port would replace that code — but the port has landed *behind a
flag*, so the naive path is still what ships, and it still draws them.

Fix them on the naive path. `occt` has fills now, but it flat-tones every
facet group naive gradients (see above), so it is not a drop-in for anything
filled and cannot take the default on that basis alone.

## What shipped

**`brick-icons decal PARTS...`** — extracts printed decoration as a flat SVG
laid out on the face it came from. Dispatched on `argv[0]` alone, so every
existing invocation parses unchanged (pinned by a test). Documented in the
README under "Decal extraction"; flags are `--out`, `--list`, `--root`,
`--config`, `--texture-px`, `--svg-bg` (transparent by default).

Extraction was emitting **nothing** for every part checked before this. Four
causes, all now fixed and tested:

- Carriers were analytic primitives only, so flat prints bound to nothing.
  Body planes now join them (`planes_from`).
- Discs and rings were used as *curved* carriers. `to_uv` sends every
  non-`Plane` carrier through the cylindrical map, where a flat surface has one
  constant height — a round tile's print unwrapped to a zero-area line.
- A round tile's top face **is** a disc primitive, so it has no facets and
  contributed no plane. Flat primitives now contribute theirs.
- Decoration authored as colored *primitives* was ignored entirely.
  `3942bp01` is 16 cone sectors and zero colored facets.

Also: stacked wall sections merge into one spanning carrier (`span_carrier`),
carrier faces union **all** coplanar facets including the print, groups sort by
print area so `.0` is the real print, and `hlr.part_geometry()` skips the view
pipeline (99s → 0.04s on a high-poly torso, byte-identical output, pinned).

**Corpus: 600 parts, 11,855 SVGs, 0 errors.**

## Two deliberate behaviours

**The minifig neck mark is dropped from decals only.** LDraw authors a neck as
a 270-degree body cylinder plus a 90-degree one in black; the head covers it.
It is authored exactly as real print is — `3942bp01`'s stripes partition their
wall into colored and color-16 sectors summing to 360 the same way — so it is
caught by position *and* size together: protrudes past the body **and** covers
no more than a quarter of its ring. Either condition alone admits `29030p01`'s
head print and `53983p01`'s turbine case. Renders keep the band, by request.
`scripts/sweep-marker-prims.py` re-derives this over the corpus.

**Circle recovery is per-run, not per-ring.** `fit_circle` asks "is this whole
ring one circle", which a decal boundary usually is not — a union leaves the
coarser polygon's chord midpoints 0.345 LDU inside the rim. `circle_candidates`
clusters vertex radii, **refits each cluster and verifies it**, then `path_d`
converts only the runs that follow one.

## Open

Filed from the lab; regenerate with `python scripts/defects-to-handoff.py`.
A hand edit between the markers is overwritten — edit the store instead.

<!-- defects:begin -->

### Open

- **`6589`** (naive) at `iso` — spurious ring at r=11.33 (separator refit)
  naive draws a ring at r=11.33 LDU, unauthored the same way as 6589-naive-halo-r12.8. Refit of the authored r=12 ring: 0.944x radius, sweep 180.00 -> 344.69 deg (1.92x, under the same cap).
- **`6589`** (naive) at `iso` — spurious ring at r=12.80 (separator refit)
  naive draws a ring at r=12.80 LDU; 6589.dat authors circles only at r=9, 10, 12 and 16. The counterbore separator refit in hlr._snap_rim_crossings refits the authored r=16 ring onto this circumcircle (0.800x radius, sweep 121.72 -> 220.79 deg). SEP_REFIT_MAX_GROWTH caps angular growth at 10x, so 1.81x passes; nothing guards the radius. occt draws the authored set and is right.
- **`6589`** (occt) at `iso` — this is weird
  Unexamined; y re-anchored from the pane-box fractions the lab stored.

<!-- defects:end -->

- **A round part at any side elevation crashed the naive engine: FIXED** in
  `b5b1ce2`, which guards the snap-tolerance inversion for edge-on rims.
  `3941`, `4589` and `3960` all render at `front`, `back`, `left` and `right`.
  All four pose-bar elevations work on a round part now.

- **`14769p0a`'s `XI` and `XII` render thinner than `IIII` and `III`.**
  Confirmed present at baseline, cause NOT diagnosed. User's hypothesis: they
  sit farther from the camera. Note they read thinner rather than lighter,
  which foreshortening alone does not explain on a flat top face.
- **`14769px2` throws a stray arc outside its silhouette.** Pre-existing —
  verified identical before and after this work. Unrelated to circle recovery.
- **`4019`'s stray ellipse: FIXED, and it was not what this file said.** It
  was never an analytic rim candidate — it was `_snap_rim_crossings`'
  counterbore separator refit re-emitting a 7.2-degree arc as its 310.8-degree
  complement. `hlr.SEP_REFIT_MAX_GROWTH` bounds the growth; `KNOWN_STRAY` is
  now empty. **`14769px2` above is therefore not "the same class"** — nothing
  has been shown to connect them, so treat it as undiagnosed.
- **Sliver policy: settled.** `unwrap.significant_groups` now carries three
  part-level rules — the sliver ratio, the shatter share, and `MAX_DECALS = 4`,
  which returns nothing when a part still resolves to more than a few textures.
  Sited by eye over the corpus, not by the count alone: above the cap a part is
  always ONE decoration cut across faces, never several prints. `20460p09`'s
  five are panels of the same striped garment; `6580ac01`'s six are one band
  cut four ways. The cap counts SURVIVORS, not raw groups — counting raw would
  silence 52 parts whose single print is intact.
- **The extraction seam has a gate now.** `test_frozen_decal_hashes_still_reproduce`
  diffs `decal-hashes.txt` the way the render seam is diffed; a companion test
  fails if a corpus part has no frozen row. `BRICK_GOLDENS=1` re-extracts one
  part per decal-COUNT class (~8s), `=full` the whole 393-part corpus (~6 min).
  Sampling by count class, not alphabetically, is load-bearing: 310 parts yield
  one decal and 20 yield none, so an alphabetical sample misses both edges —
  which is where `MAX_DECALS` does its silencing.
- **`3941`'s notch "rim veer": NOT A DEFECT, and this file said otherwise.**
  The V at the tangent notch is the true projection of the skirt panel's
  bottom corner, the vertex `(11.36, 24, 16)` authored in `s/3941s01.dat`,
  which lands at exactly `(197.56, 134.36)`. Naive's silhouette contains the
  part's own polygons with ZERO missing pixels at `30,65`
  (`scripts/compare-silhouette-truth.py`). The `(198.0, 136.3)` recorded here
  was read out of the `sclip` clipPath, not the outline: it is
  `buffer_d(sil, 1.0)`'s mitre apex at that 60.1-degree corner, matching to
  both decimals. The "barb" is the same corner mitred — ink reaches 1.9px out
  against 1.0px along the rest of the outline, which is what miterlimit 5 on
  `contour_d` is FOR. occt does not emit the point at all today.
- **occt fills that notch in solid, and naive does not.** Same pose, same
  part: occt's silhouette runs 10.1px (99th pct) beyond the part where the
  skirt is cut flat, so the flat walls never reach the silhouette; naive
  holds 0.56px, which is antialias plus arc-over-chord bulge. `4589` also
  loses 686px in 2 components under occt and none under naive. One more
  reason the flag cannot flip — see "The decision the merge creates".
- **`3941`/`6143`'s `stud10` lateral cut: FIXED** — see the arcfit anchor
  fallback in the corpus review. The cut is a cylinder-cylinder intersection
  LDraw approximates with 4 tris and 4 quads; the chain now fits one arc
  through its authored vertices (r=6.8) rather than drawing the chords.
- `SNAP_TOL = 0.4` LDU is the loosest constant added, tuned to the 0.345 stray.
  Extraction only; the render path passes no snap tolerance.
- **`skia-pathops` for the 2D booleans: settled — adopt, but inside the OCCT
  port, not before it.** Conics survive its booleans exactly (8 conics out of
  a two-circle union, 4e-7 area error), so it does delete `geom2d`'s arc
  recovery — but only once true circles reach it, and today every polygon is
  pre-flattened by facet tessellation. It also does not replace shapely: no
  polygon offset, which `opened()`, `close_slivers()` and `buffer_d()` need.
  Robustness is not a differentiator. Measurements and the four binding traps:
  `docs/superpowers/specs/2026-08-29-pathops-evaluation.md`.

- **`naive` shades `4740`'s dish wrong, so it is not the oracle for that
  part.** LDView renders the dish top as a light ramp falling 175 to 143;
  `naive` paints it flat at 86, spread 1. `occt` disagreeing with `naive`
  there was the correct answer, and a parity score against `naive` marks it
  down for being right. Check a shading disagreement against
  `scripts/render-references.py` before assuming the port drifted; that script
  renders "ours" with the DEFAULT engine, so pass `--engine occt` or the sheet
  compares LDView against `naive` and tells you nothing about the port.

## Traps

- **`tests/test_lab_tally.py` reads git**, so it fails in any tree that is not
  a real repository: a `git archive` extraction scores 5 failures. Never gate
  on it from a materialized tree.
- **`tests/goldens/part-years.csv` is not reproducible**: a tie on the `design`
  route flipped row `6567` between runs of `scripts/fetch-part-years.py`
  (seen 2026-09-15, not rechecked since).
- **A dome's highlight comes from the light, not from a fit.** Two ways of
  placing it were measured against LDView on `4740` and are worse: the
  brightest SAMPLE's own position puts it at radius 0.37 against a true 1.18,
  and the sphere radius `hypot(Lx, Ly)` at 0.60. A dish's normals tilt only
  slightly from its axis, so the one nearest the light is at its outer edge —
  the rim, 0.95, lands at 1.14. The least-squares slope `_radial_focal_stops`
  fits for the faceted path sat 71 degrees off the light on the same part.
- **The cluster refit is load-bearing.** Without it, an arch-shaped boundary
  (`14769px2`) fits a meaningless whole-ring centre, invents circles, and
  throws a stray arc outside the silhouette.
- **Never give decal arc candidates a snap tolerance in the render path.**
  Pulling vertices onto the candidate destroyed `14769p0a`'s clock face —
  underside ribs showed through. `shade._decal_arc_candidates` emits the
  candidate only. This is the same hazard as the rim-candidate `NOTE` in
  `hlr._visible_segments_analytic`.
- **`30260p01`'s octagon is the guard for circle recovery** — its 8 vertices
  share a radius, so a circle fits them exactly. Only `ARC_STEP` (45 deg a step
  is too coarse) keeps it a sign. Test pins it.
- **Never `git add -A` in a worktree.** `vendor/` in `.gitignore` matches a
  directory, not the convenience symlink a fresh worktree needs, so `-A`
  commits the link; merging it then checks the symlink out over the real
  directory and a later `reset --hard` deletes the library. That is how the
  pinned 2026-06-27 LDraw snapshot was lost — `complete.zip` serves only the
  latest, so it is gone for good. `/vendor` is now in `.gitignore`; stage
  explicit paths regardless.
- **A long run survives if you DETACH it; chunking was treating the symptom.**
  What kills a run is the tool call's own timeout, not the environment: a
  foreground call dies at its limit no matter what the process is doing, which
  is why "every run short enough to finish inside a tool timeout completed"
  and four longer ones did not. Start it with `nohup … > log 2>&1 &`, then poll
  the log. `BRICK_GOLDENS=full` then finishes unchunked (16 passed, 1051s), and
  so does a 52-case freeze. A killed run leaves a truncated progress bar and no
  summary line, which looks exactly like a run still going — check for the exit
  line before believing either.
- **`BRICK_GOLDENS=1` or the gate does not run — and `=1` is still not the
  gate.** A plain suite reports "N passed, 3 skipped" and those 3 skips are the
  drift tests; two sessions independently mistook that for verification. But
  `=1` renders `3005` ALONE (`--only 3005` in
  `test_frozen_hashes_still_reproduce`), so it passes green through any change
  to any other part. Only `=full` re-renders the 52-case manifest, and it takes
  ~27 minutes. A naive-path change is unverified until `=full` is green.
  `test_drawings_stay_inside_their_own_viewbox` reads the FROZEN json, not a
  fresh render, so it cannot see a fix either until the goldens are re-frozen.

  **And the opposite misread, which cost two sessions an hour of duplicate
  rendering:** `=full` is not "the golden gate" that needs the rest of the
  suite run beside it. `BRICK_GOLDENS` gates `tests/test_goldens.py` and
  nothing else — one `skipif`, confirmed by `grep -rn BRICK_GOLDENS tests/
  scripts/ brick_icons/`. So `BRICK_GOLDENS=full pytest -q` IS the whole suite,
  the same collection a plain run makes, with the drift tests un-skipped rather
  than skipped. There is no "everything except the goldens" run to pair with
  it, and splitting the work that way is pure duplication on a shared machine.
  The variable's scope is one grep; both misreads happened because neither
  session ran it.
- **`goldens.summarize_svg`'s `bbox` is built from path ENDPOINTS** and never
  samples an arc's sweep, so re-splitting arcs moves it with no ink moving. A
  bbox delta is not on its own evidence that geometry moved;
  `scripts/compare-extents.py` reports reported-vs-swept. Correcting the
  measure would re-freeze every `tests/goldens/render/*.json`.
- **Golden rasters are calibrated against the pinned `resvg` 0.47.0.**
  Upgrading it moves every PNG with no engine change; re-freeze deliberately.
- **Arc parameters are DEGREES** across this codebase. OCCT reports radians; a
  missing `math.degrees` draws a full circle as a 6.28-degree sliver, which
  reads as "broken arcs" rather than as a units bug.
- **`occt_faces` catches every exception and returns `[]`.** Two separate
  defects lost whole surfaces for the life of the port with no error anywhere.
  When touching it, re-run with the `except` removed before believing a `[]`.
- **`cmd | tail` buffers everything until exit** and destroys a progress
  stream. Write results with `--out` and let progress go to the terminal.
- **`ls` is aliased to `ls -la` in this shell**, so `$(ls dir/*.svg | head -1)`
  yields a listing header, not a path. It fails silently in a loop — 46
  rasterizations in a row, each "unable to open". Use a glob.
- **Don't `cd` out of the repo in the same command as a `git stash pop`** — the
  pop fails and the work sits in the stash looking lost.
- **A gate that runs green is not evidence it observes what you think.** Three
  gate-shaped holes were found in one day: a wireframe combo that cannot test
  hidden-line removal because it sets `cull=False`, a cel combo that cannot
  move under an engine swap, and an extraction corpus whose candidate pool was
  an alphabetical prefix containing no classic brick, plate or tile. Ask what
  a gate would MISS before trusting it.
- LDView color is not evidence; a proof sheet is not the renderer.

## 2026-09-06 evening: the geometry phase, and what is still unmeasured

On branch `main`, unpushed with everyone else's evening — `git log --oneline @{u}..HEAD` for the current list:

- `9493b33` prefilters the two all-pairs scans in the geometry phase.
  `shade.order_faces` tested every face pair and recomputed each polygon's
  extent inside the test; `occt.select_authored` tested every HLR fragment
  against every locus; `_overlap_witness`'s erosion allocated four padded
  copies per pass. Gated BYTE-IDENTICAL over 120 occt parts and 25 naive parts.
- `454cd51` stops `census-render-diff.sh` running over a dirty `brick_icons/` —
  it swaps files with `git checkout` and had been overwriting whatever another
  session had uncommitted in this shared checkout.
- `2613aeb` adds `measurements.phases` (JSON, SCHEMA_VERSION 6) and a
  `brick_icons.timing` accumulator splitting a render into geometry /
  decoration / fill, exclusive of each other. The census's own `phase` dict was
  already in every JSONL row and being dropped at ingest, so a rebuild
  backfills render/rasterize/truth_mask/compare for both finished runs.

**The performance numbers are not settled, and I have published two that
moved.** What is load- and config-independent, and safe: the byte-identity
gates, and the call counts — 1,253,615 of 10039's 1,279,200 face pairs rejected
at 8.9us each, and 663,145 `_on_locus` calls on 32531b for 279 matches.

The ratios need care, and the trap caught me twice:

1. A *sequential* gate (new revision, then old) measures two revisions and two
   machine states. Mine read 0.90x on a change that alternating passes put
   above 4x. Alternate the sides, min of two.
2. `hlr.visible_segments`'s **default `render_px` is 900; the census renders at
   2048**. A harness that calls it directly measures a render nobody performs.
   Measure through `cli.process_one` with the census's own argv.

Measured through `process_one`, alternating, min of two, on 8 parts from the
census's slow bands (`docs/census-timings/geometry-ab-census-config.log`):
geometry 75.77s -> 15.28s (**4.96x**), whole render 191.63s -> 125.16s
(**1.53x**), geometry falling from 40% of a render to 12%.

**The 1.08x was never a base run.** `census-engine-bench.py`'s 14-part sample
gave that figure because `python scripts/x.py` puts `scripts/` on `sys.path`
and never the checkout root: the venv's editable install then serves
`/Users/mike/src/brick-icons/brick_icons` from inside a worktree, so both
sides of the A/B ran head. `--rev` said `d19f4e4` throughout, because git
resolves that from the cwd. The fingerprint is in the rows — base and head
agree to within noise on every part (0901 0.95 vs 0.79, 32172 1.57 vs 1.56,
44937 3.09 vs 3.04) — and the two 0901 figures were never in conflict: the
bench's 0.95s is a *head* number, next to ab2's head 0.74s. Only ab2 measured
base.
## Mesh refinement: tried, decided against -- 2026-09-26

The idea: a round the library authored as flat facets but declared smooth
(conditional lines across the facet seams) is rebuilt as a curved
point-normal (PN) triangle patch, so its outline and shading come out round
instead of as chords. Branch `smooth-subdivide`, tip `d656dc2`. **Mike ended
it: on the wall it made things worse.** Do not re-propose it without an answer
to the crack problem below.

Measured after rebasing onto `main` at `e658f41`:

| what | result |
|---|---|
| `parts.txt`, 48 parts | 45 byte-identical; 2654a one tone patch; 60474 1 px for 12x the time |
| 4592 | outline round; its dome split into two gradients until patches joined across coplanar facets, then clean |
| 28621 | outline round, but a 38 px break where the shoulder meets a crack |
| 300-part census sample (killed early) | 8 of the first 9 parts it touched gained outline breaks |

The crack problem: a declared-smooth edge with one facet (a crack) has to
stay on its chord, or bulging one lip widens the crack. The refined facets
beside it still bulge toward the camera, hide the library's straight outline
chord, and no new sub-edge declares an outline across that stretch. Two fixes
failed: evaluating shared edges canonically (refinement makes no rounding
tears; the near-miss edges are the library's own cracks), and keeping facets
with a straight edge flat inside (the break stays, and more appear).

The two `shade` speedups found along the way are on `main` (`e05c278`).

## 2026-09-25 overnight: the occt checkpoint round, and where the fill thread stops

**What is running.** Three independent `onto` jobs, one per node, refreshing the `occt`
slot: `occt-ckpt-studio`, `occt-ckpt-msb-uai`, `occt-ckpt-keiei`. Each has its own slice
in `out/ckpt3/<node>.txt`, its own `--store-root out/ckpt3/<node>`, its own
`--db out/ckpt3/<node>/store.db`, and a `onto fetch --stream` following it. Deadline is
10h from 05:36. `onto jobs` and `onto logs <id>` are the truth; counts here would be stale
before the sentence ended.

Independent jobs rather than one `--with` spread, deliberately: the spread job starved.
See onto's own HANDOFF for the three failures (a stale-schema node shredding the queue, a
helper unable to lease from a saturated host, memory throttling announced only at kill)
and two more (kill stranding renders, a job without progress markers looking wedged).

**Landing it.** The drawings arrive under `out/ckpt3/<node>/renders/occt/` and do NOT
reach the slot by themselves: `--no-watch` was passed because `ingest-watch.py` reads
census JSONL and this is the store path. The route is one command per tree:

    .venv/bin/python scripts/land-store-tree.py out/ckpt3/<node> --source occt

It runs every drawing through `db.store_render`, which keeps the displaced file under
`store-queue/before/` and logs the displacement for `/review`, and takes the tree's
`store.jsonl.occt` up as its `attempts` run. Resumable, so it can run over a tree the
fetch is still filling and again when the job ends. Do NOT copy the files into
`renders/occt/` and index with `index-slot-renders.py --force` -- that overwrites each
displaced drawing before anything keeps it, and the board shows no before. `out/ckpt2`
went in this way on 2026-09-25: 10,198 drawings, 6,847 displacements, 2,040 attempts.

**72 ckpt3 drawings never landed (found 2026-11-20).** Every other drawing in `out/ckpt2`
and `out/ckpt3` matches or predates the slot's current render, and those were deleted to
free disk. These 72 (mostly `t1…`/`t43…` parts, plus 4707c06–08, 4864, 4864p33/34, 45341,
54675, 55167) differ from a current `occt` render made 2026-09-17/18, so the round's newer
drawing for them never reached the slot. They are kept under `out/ckpt3/<node>/renders/occt/`;
landing them with `land-store-tree.py` puts the displacements on `/review`.

**A timed-out render left its grandchild running, fixed in `49b1ac1`.** Every
`TimeoutError` row left a process at a full core with parent 1: studio carried ten of
them 33 minutes into this round, five cores of ten, keiei four, msb-uai two -- all
killed by hand at 06:10. The lab runner's spawn worker sits in `waitpid` while the
grandchild it forked for `occt._unify_survives` does the work; the fork child's alarm
terminates the worker by pid and exits, and nothing is ever sent to the grandchild.
`Runner._isolated` now kills the child's process group once its row is in, whatever the
outcome. Reproduced and confirmed locally with a 15s cap on 2975 (`tests/test_batch.py::
test_isolate_reaps_a_grandchild_the_item_left_behind`). The three nodes' work trees were
running `e539274`; the fixed `batch.py` was written into them over ssh at 06:22 -- onto
refuses `run --dir` into a busy tree -- and every later item picks it up, since each is
a fresh `build-render-store.py` process. Orphans on a node after that would mean the
patch did not take: `ps -ax -o pid,ppid,command | grep spawn_main | awk '$2==1'`.

**What the round will owe when it ends.** Every `TimeoutError` row (21 on studio, 7 on
msb-uai, 2 on keiei by 06:20) and every `ProcessDied` "killed mid-render; not retried"
row (10 / 31 / 10, inflight markers from the rounds killed the night before) is a part
with no drawing. `attempts` holds them once the trees are landed; relaunch those parts
with `--retry-failed` on the same store roots, then land again.

**Do not launch this as a census job.** `census-batch.sh` runs
`compare-silhouette-truth.py`, which draws STROKELESS — the fills carry the silhouette —
and keeps its drawings on the node under `out/census/renders`. Those are measurement
artifacts, not store drawings; indexing them into a slot is what put 972 strokeless rows
in `occt` once already. A whole round was launched that way earlier this night and
thrown away. The store path is `build-render-store.py`.

**The fill thread, as far as it got.** `76382` spends 8.9s of a 16s render in fill, and
`_refine_order_clips` was 7.0s of that: it asked GEOS for a full intersection of each
face's lost region against every other geometry, 722k calls for one drawing. `e539274`
indexes that with an STRtree — 53k calls, 2.87s, 1.20x over eight parts and 1.62x on
76382, every one byte-identical. `shade.REFINE_PREFILTER` disarms it for an A/B.

`d77cbe4` then took `order_faces` down: same-colour planar pairs whose planes agree
over their bbox overlap skip the witness, pairs farther apart than two witness pixels
are rejected by one vectorised GEOS distance before rasterising, and the erosion loop
is a taxicab distance transform. 29,284 witness calls -> 15,798 on 76382, 1.28x there,
1.08x over the eight; byte-identical on all eight and on the 52 goldens with the three
switches (`ORDER_PLANE_SKIP`, `WITNESS_DT`, `WITNESS_DISTANCE_REJECT`) off and on.
`d6f23d6` then let the refine pass's STRtree query run `predicate="intersects"` itself
(`REFINE_TREE_PREDICATE`): 1.11x on 76382, 1.03x over the eight, same gates.

What is left, measured on 76382 under cProfile (12.0s wall, of which):

- `_overlap_witness` still 1.7s in PIL rasters for the 15.8k pairs that survive. The
  two 48x48 masks per pair are the cost and cannot shrink -- thin overlaps (3626cp7d's
  3.12 x 0.33 px band) must still be found.
- `_refine_order_clips` 3.0s: 33k `shapely.intersection` calls, 0.94s, through
  `geom2d.intersection`; the STRtree already prefilters them. `union_all` 1,350 calls
  for 0.75s and `difference` 8.8k for 0.41s are next, callers not yet attributed.
- `shapely.prepared.prep()` was proposed for the 102k `intersects` calls; they are now
  0.42s including the wrapper, so it is worth at most that.
- The corpus is 465.9 core-h over 73,852 measured rows. Concentration is mild: the
  slowest 2,000 rows are 24.3%. Fill dominates the slowest parts whether or not they are
  printed (4110c06 457.6s of 533.9s in fill, 30191 351.4 of 392.0).

**Decided against: sharing geometry between a part and its printed variants.** 8,272 of
the 20,051 parts in the slot are decorated variants of 1,209 bases, which looks like a
huge saving and is not. A variant's geometry is roughly four times its base's with
`import` flat, so the decoration is being worked rather than parsed, and the reusable base
geometry totals 5.3 of 126.7 core-h — **4.2%, as a ceiling, before any correctness work**.
Their fill alone is 30.6 core-h. Do not re-propose it; look at fill.

**Also open.** `hashes.txt` is blessed for the 16 goldens that moved no pixel (6b547ae);
11 that move pixels stay red and want a human. Two of those, `outline-flat3__3649` at
1393px and `__4019` at 662px, are the largest and no commit claims them — they predate
4bb451a. `3040bp08` at 134px contradicts 4bb451a's own message, which reported a max
delta of 1.
