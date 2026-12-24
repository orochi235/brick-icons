## 2026-12-23: LDraw parts as CAD solids; the verdict is ldraw2solid

Merged to main from `worktree-buildable-parts`. The brief is finished. Results, reasons, and caveats are in `docs/cad-solids/README.md`, and the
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

## Open

Moved here from dated sections since removed; each line carries the date it was written or last
measured. A fault with a row in `tests/goldens/defects.toml` is not repeated here, and
`scripts/slot-coverage.py` says which drawings each slot is missing or has outdated.
`scripts/defects-to-handoff.py` fills the space between the markers below.

<!-- defects:begin -->
<!-- defects:end -->

### Waiting on a decision

- 2026-10-03: the per-part render cap is 150 s (`batch.RENDER_TIMEOUT_S`). Printed or large baseplates
  time out at it in every occt slot (2359p03, 2552p01–p06, 309p02, 3811p02, 3811p05, 4186p01,
  51542dq0, 6024p02, 6136p01); four of them drew under the old 300 s in 121–231 s. Raise the cap for
  these slots, or profile why instancing doesn't speed printed baseplates?
- 2026-09-29: should `cells.BORROWED_YEAR_ROUTES` hide design-route years only for printed parts? 137 of
  728 design matches are printed.
- 2026-09-27: which stroke values are best (`--stroke-ldu`, `--stroke-floor`, `--stud-stroke`,
  `--stud-floor`) is not settled; every knob is a CLI flag for that reason. Only the 1.4 px default
  width was decided later (2026-09-28).
- 2026-09-17: extent-keyed tail tolerances ("we also need to figure this out at some point").
  `490c87d` scales the tail's pixel-sized tolerances by `px`; the likely reading is whether they
  should key on the part's drawn extent instead. Not confirmed, nothing measured.
- 2026-09-17: whether 6589's axle dashes stay. The pinch guard in `490c87d` removed a K-shaped mark
  beside the axle hole and left short dashes on it (`out/sheets/6589-tail-guard.png`).
- 2026-09-12: a drawn part that later failed counts as failed, not drawn (`cells.coverage_of` is
  "worst news first"): 1,053 silhouette-occt and 128 white-occt parts then. Does the bar answer "how
  far did this slot get" or "what is the latest news"?
- 2026-09-07: `test_a_fill_boundary_carries_no_sampled_boundary` skips pure-black fills (the reason is in
  `OCCT-MIGRATION.md`). That amendment to the test was never signed off.

### Fleet, slots, and the corpus

- 2026-11-22: a plain `onto test` picks a pooled `brick-icons-wt*` tree, and none of those hold
  `vendor/ldraw`. `scripts/provision-node.sh` fills only the `brick-icons` tree, so the setup job
  fails on every node. `onto test --node studio --in brick-icons` works (msb-uai and keiei hold that
  tree too). The fix is for provisioning to fill the pooled trees, or for `.onto/tests` to pin the tree.
- 2026-11-22: the 2026-10-12 uncommitted defects-panel edits are on `wip/defects-2026-10-12` (`ea1526e`).
  They touch `projection.ts`, which the weasel 2.0 port changed, so applying them will conflict.
- 2026-11-20: 72 drawings from the 2026-09-25 occt checkpoint round never landed (mostly `t1…`/`t43…` parts,
  plus 4707c06–08, 4864, 4864p33/34, 45341, 54675, 55167). They differ from an occt render made
  2026-09-17/18, so the round's newer drawing never reached the slot. They are kept under
  `out/ckpt3/<node>/renders/occt/`; landing them with
  `scripts/land-store-tree.py out/ckpt3/<node> --source occt` puts the displacements on `/review`.
  Do not copy them into `renders/occt/` and index with `--force`: that keeps no `before`.
- 2026-10-07: `tests/test_pause.py::test_an_onto_pause_spends_none_of_an_isolated_parts_cap` failed twice on
  teitou and passes elsewhere. It times a 2 s sleep against a 3.5 s cap across a 2.5 s SIGSTOP, so the
  margin is thin under fleet load. `test_the_seam_veto_keeps_an_arc_the_part_declares` failed once in a
  batch run on 2026-09-25 and passed alone and in the next full run.
- 2026-10-03: silhouette-occt 105162 has no drawing. Its only copy was node-side and is gone; it times
  out at 150 s. Parts that drew before r1729 and failed at it keep their older drawing and are listed in
  `out/regressions-slot-{silhouette,white}-occt-r1729.tsv` (225 and 171, nearly all timeouts).
- 2026-09-13: `renders/decal` was drawn 2026-09-08, before that day's six decal fixes (`f9ca84e`, `f3ca333`)
  and the mirroring fix (`908f80b`), and only never-tried parts were filled since (2026-09-25). It wants
  a redraw. The slot has no measurements, so slot-coverage cannot call it outdated.
  `scripts/decal-redo-list.py` names the parts that drew nothing then and would draw now (1,761 of 2,480
  on 2026-09-12, after `985fe4d`).
- 2026-09-12: 31 silhouette-occt parts were measured clean and had no drawing in any tree. Re-rendering
  recovered 29; why the drawings were lost is not known. The sign is the `answered` column of
  `scripts/coverage-gap.py`; re-render such parts rather than reclassify them.
- 2026-09-12: `measurements` is keyed `(run_id, part_id, engine)` and not by `source`, so a run that wrote
  two facets of one engine would overwrite row for row in silence. None does today.
- 2026-09-12: `geom2d.drop_thin` was checked on 18 parts only; a wider random sample
  (`scripts/thin-contour-drift.py --n 300`) never ran.
- 2026-09-12: the dashboard's cost panel compares slots over different part sets, each over the parts it
  shares with the base. Standardizing each slot to the base's weight distribution is the fix; the binned
  estimator in `scripts/cost-revision-drift.py` is not good enough (it reads occt at 0.68x where the
  paired test says 1.00x).
- 2026-09-11: 577 `c0X` composites were missing from silhouette-occt. They need a longer cap, another
  approach, or a decision that occt will not draw them; the `ProcessDied` ones are OCCT's
  `IntUnifyFaces` segfault, which a longer cap never fixes.
- 2026-09-09: LDraw 2026-08 is not ingested; `vendor/ldraw` is the 2026-08-30 fetch, complete to 2026-07. It
  adds 144 parts and revises 33 we hold. Use the `ingest-ldraw` skill.
- 2026-09-09: `runs.kind` and `parts.touched_at` are designed in `docs/runs-are-just-runs.md` and unbuilt.
- 2026-09-09: six parts titled "without Pattern" (92241, 47545, the Friends torsos) are flagged `printed`,
  because `lab/partindex.py` matches the substring "pattern".

### Engine

- 2026-09-28: `caption.py` stamps review renders, but these one-off A/B and probe scripts still post bare
  panels: `engine-overlay`, `overlay-reference`, `dome-projection-options`, `proof-decals`, `head-ab`,
  `snap-render-ab`, `refit-ink-ab`, `thin-contour-pair`, `thin-contour-drift`, `show-decal-shards`,
  `demo-sphere-unwrap`, `unwrap-decal-mesh`, `probe-drawn-classes`, `probe-position-sensitivity`. Each needs
  its renders timed and its panels passed through `caption.pad`, or moved onto `_sheet.sheet`.
- 2026-09-27: the PNG outputs keep small cap nubs at stud edges with instancing on or off, because PIL
  cannot clip part of a stroke's width. Unfiled.
- 2026-09-27: not started, each its own design: one engine result per part shared by all the occt slots, and
  printed parts reusing their base part's drawing.
- 2026-09-27: what is left on slow parts is `shade.fill_ops`, not studs or geometry (91405 116 s of 128,
  76543b 99 of 124, 30072 31 of 49, 3703 20 of 24). On 76382 the remaining cost is
  `_overlap_witness`'s two 48x48 PIL masks per pair, which cannot shrink because thin overlaps must
  still be found, and `_refine_order_clips`' `intersection`, `union_all`, and `difference` calls. 10a's
  profile points at `hlr.cull_orphan_runs` (`nearest` is linear per call), `geom2d.arc_regions`, and
  `shade.order_faces` (2026-09-26).
- 2026-09-26: slow classes named and not started: ribbed hoses and tire treads (one segment repeated: draw
  it once and stamp it?), and 4510086c, a sticker on a large tile, whose cost is probably the decal.
- 2026-09-25: swept tubes (`sweep.py`). Tapered hooks (3127a/b) need a canal surface, a circle swept along
  the spine with a radius law (`BRepOffsetAPI_MakePipeShell`). 30031 and 51723 are built from `1-8cyli`
  pieces, not ring quads, so neither sweep path reaches them. 15439 is a triangulated tube, so its
  triangles would have to be paired back into quads first; 53119's rings are not circles.
- 2026-09-25: 28925c01's hull shades in pieces: 396 planes in 174 groups, 152 of them singletons, so its
  condlines are not grouping it. A third mode, not started. Counted before `a4ea684` fitted quadrics to
  declared-smooth regions.
- 2026-09-25: the sweep may double 519o's render (about 3 min off, 6 on; one run, not interleaved).
- 2026-09-10: `occt._axis_key` returns None for a BSpline, so a dome authored as stacked oblique cones would
  not share one gradient. No part is known to need it.
- 2026-09-07: `_refine_order_clips` hands back area a face wrongly lost; nothing takes away area a face wrongly
  kept, so another dropped ordering constraint would still leave ink. No part shows it.
- 2026-09-07: `cull_orphan_runs`' floating-island threshold (1.2% of drawn extent) is bounded on 22 specimens,
  not on the library. Small features on big parts are the shape that would fall through.
- 2026-09-07: 11090 is worth adding to `specimens.txt`: no specimen carries a sheared cross-section, which
  reaches roughly 1,600 parts.
- 2026-09-07: the browser reference was meant to drive gradient-fill sampling too. It shares the engine's fit
  now, but its light in `lab/src/shot/shot.ts` is still a guess at LDView's `-LightVector`, and
  `LDrawLoader.smoothNormals` smooths a faceted cylinder that `flat3` tones per facet group.
- 2026-08-30: show face coverage by translucent overlap as strokes are shown, on its own color channel, so
  both read off one image.

### Per-part faults with no row in the defects file

Not re-checked against today's engine; file or drop each one when next looked at.

- 2026-09-09: 14769ptk's K is sheared by the iso camera and declares no turn; `120,45` makes it legible.
  Nothing decides which parts should get that.
- 2026-09-07: 004490h's bottom line of small text draws as dots and dashes. `shade.RESIDUE_CRUMB` at 0
  recovers some glyph pieces and not the start of the line, so something upstream fragments it too.
- 2026-09-07: 4263304ec01's near flap reads flatter than LDView's, and the arrow loses part of its fill.
- 2026-08-31 to 2026-09-03, occt unless said: 4019's hub rim is drawn on the wrong conic (14.88 x 9.11,
  where naive has 13.79 x 10.67; not `UnifySameDomain`). 4070 has a dark unstroked wedge past the SNOT
  stud's outer rim, at about 1:30. 32062's two bottom notches each carry two stray fill elements, and the back edge of its
  front bottom notch differs from naive. 99781 misses a vertical line right of the hollow SNOT studs.
  3673 rounds only the front notch's end pocket (naive). At `30,65` occt fills 3941's notch in solid.
  The face sheet also showed arrow shapes on 3941's top face, slivers on 6143, stripes on 3673, and
  fragments on 3040bp08.
- 2026-08-29: 14769p0a's `XI` and `XII` render thinner than `IIII` and `III`; cause not diagnosed.
  14769px2 throws a stray arc outside its silhouette, unrelated to circle recovery.

### Decals and prints

- 2026-09-13: 49588p04 (under half bound, 0.35) and 27062p01 (its pieces do not flatten) still land a crossing
  piece apart from the print beside it. A cone print unwraps as a rectangle, so a flat dish's stripes
  come out as a thin band (43898p02); the fix is the cone's development, but Skirt carriers have no
  single apex.
- 2026-09-13: every `c01` composite leaves `UnifySameDomain` almost unmerged (6155286wc01: 290 triangles to 265
  faces, where it should be about 4), against 12x to 40x for printed parts. The spiderweb it drew is
  gone (`7311033`), the cause is not known, and the split by part form is the thread to pull.
- 2026-09-11: heads 3626bp32 through 3626bp34 and three more author every primitive in color 14, and
  `decal_groups` filters body primitives to 16, so they have no curved carrier. `985fe4d` flattens a print's
  own mesh where no carrier takes it; whether that covers these was not checked.
- 2026-09-11: `unwrap.AXIS_UP_TOL = 0.05` is a threshold nobody measured.

### Lab

- 2026-09-27: not built: a lab page for designing and running render commands. It composes flags from the
  schema the lab derives from `cli.build_parser()` and launches through the existing render path, never a
  second parameter table.
- 2026-09-15: `minifig` joins `printed` and `sticker` as a top-left corner badge (it is still in
  `STRIP_BADGES`). The ruling: fit three discs at larger cells and drop to two only at small sizes, so
  raise the clamp rather than write a precedence rule. When the row must trim, `popular` survives; ask
  about `minifig` against `printed`. The row clamp also stacks discs on one center
  (`Math.min(index, last)`) and the hit test takes the first match where paint puts the last on top.
  The wall draws and hit-tests in pezlie now, and both lines are there too.
- 2026-09-15: owed: one consolidated review of that day's dashboard, lightbox header, outline toggle, zoom
  viewer, and cell corners.
- 2026-09-13: the third-party `t` parts (category `|`) are out of scope and can be filtered on the wall, but
  no badge marks them.
- 2026-09-10: a batch map, "a really compact way of depicting which icons on a stable map were rendered as
  part of a batch". `scripts/batch-map.py` is the prototype and its docstring has the measurements. Still to
  build: the file of frozen block bases, newcomers appended to the end of their own block, a spill block for
  overflow. One panel per run in one ink; overlaying slots as mixed color was tried and rejected. Where
  it lives (dashboard panel, wall mode, or a PNG script) was asked and not answered.
- 2026-09-06: the wall wants a third border color for a part that renders correctly but slowly. The render-time
  tint (`0d7216d`) came later; it shades for this but is not a state.
- 2026-09-04: the inspector's panes should become a windease zone; `.panes-grid:has(...)` in
  `lab/src/app.css` stands in for its grid. Committing the part field on Enter and showing the part's name in
  the settings panel both need the lab's first custom control (`f.custom`).
- 2026-09-04: whether the camera should stay live under an armed annotations overlay.

### Leftovers to clear

Files and trees on the maintainer's machines; none can be checked from a clone.

- 2026-09-27: keiei holds a `brick-icons-studs` tree from the stud instancing work, which is on `main`.
- 2026-09-26: `out/slot-occt-0926b` and its ten `died on signal 15` rows in `corpus.db`: delete both, asked.
- 2026-09-25: the `.claude/worktrees/clean-launch` worktree and branch, and
  `out/node-rescue/msb-uai/corpus.db.stale-schema-20260925` (18 MB), once nobody wants them.
- 2026-09-09: `out/rescued-from-studio/` and `out/rescued-from-uai/` want an owner or a delete.
- 2026-09-07: `out/ellip-before/` is the only copy of the SVGs from before the elliptical-disc fix (`73af254`).

## Decisions

- 2026-10-03: the logs in `out/node-leftovers/*-logs-2026-10-02.tgz` are deliberately not imported; an old run
  imported now could outrank a newer one.
- 2026-09-29: freeform tone bands are parked on branch `sphere-tone-bands` (`7f73eae`): an improvement, but
  too hacky to merge. Do not merge it as is.
- 2026-09-28: subagents' verification runs go to the fleet too; a brief must name the node.
- 2026-09-27: where strokes of different widths share an edge, align them by the side facing the surface they
  bound; extra width goes outward.
- 2026-09-27: never draw with stud instancing off just to have a baseline ("the baseline is infinity"). Vet
  against renders that exist or the reference.
- 2026-09-26: mesh refinement (rebuilding declared-smooth facets as curved point-normal triangles, branch
  `smooth-subdivide`, `d656dc2`) was tried and ended: it made the wall worse. 8 of the first 9 census
  parts it touched gained outline breaks. A declared-smooth edge with one facet (a crack) must stay on
  its chord, the refined facets beside it bulge toward the camera and hide the library's outline chord, and
  no new edge declares one there. Do not re-propose it without an answer to that.
- 2026-09-25, 2026-09-27: naive is retired. Nothing is rendered under it, and it is never an oracle: it carries
  its own versions of several defects (it drew 9258, a 2x2 plate, with no studs). `edge_truth.py` still takes
  visibility from its z-buffer. Do not fill `translucent-naive` (2026-09-13).
- 2026-09-25: no sharing of geometry between a part and its printed variants. The reusable base geometry is 4.2%
  of the slot's core-hours as a ceiling, before any correctness work. Look at fill.
- 2026-09-15: the stats line charts keep their own `--slot-*` palette and take no material chips. A timed-out
  bar is a dashed outline, because a faded one reads as a translucent material. A low `extra_d99` is not
  shaded, and the Measurements table's corner `<th />` is empty on purpose.
- 2026-09-13: painting decal regions largest first, each extended under its later neighbors, cleared the
  cracks but lost 4620856dc01's dots and moved 6148328ac's stripes. Rejected.
- 2026-09-11: size a redraw to the parts a change moved and state the number. A blanket `--force` rewrites
  every sha and stales every `checked` stamp. Large batches are fine when the set really is large.
- 2026-09-10: a named-color palette for `--debug-colors` was built and reverted: named pools cap around 32
  colors, and 2947bc01 draws 49 elements.
- 2026-09-10: 5846's three curved faces stay separate elements. One element carries one gradient, and
  barrel/corner/barrel is not one gradient; both a pooled linear and a pooled radial ramp looked worse.
- 2026-09-10: a wall's shading sign is not keyed on `BFC INVERTNEXT`. 4740 has both senses on 3 of its 4 (axis,
  radius) keys, because LDraw draws a thin shell as one primitive referenced twice, once inverted.
- 2026-09-06: `year_from` is the first year Rebrickable inventories this exact mould number. Unioning a part's
  mould family fixes about three parts (3001, 3002, 3003) and silently backdates hundreds (50665, a 2019
  mould, would read 1979); if those few matter, use a hand-curated exception list. `!KEYWORDS` set numbers
  serve only parts absent from every inventory: on common parts they are a median 10 years off. Brick
  Architect has no export and prohibits reuse, Brickset's API has no parts methods, and BrickLink's API
  gives one year and no end.
- 2026-09-06: the sticker badge reads POLICE in outlines, never a webfont, with `flames` kept as the
  alternative (`lab/sticker-candidates.html`). Trace badge artwork from the library with
  `brick-icons decal <part>`; marks drawn from memory were wrong.
- 2026-09-05: threading one render's booleans is byte-safe and worth nothing (0.99-1.02x on six parts):
  224 of 227 maps on 0901 carry one item. Threading the per-face sweep that builds `near` changed the
  SVG bytes. Do not re-propose either without a plan for that.
- 2026-09-05: windease does not lay out the wall. Its grid is O(n^2): 44.7 s at 24,591 cells.
- 2026-09-04: the store holds one pose, iso, so nothing here says anything about other poses. A second one costs
  about 110 core-hours per engine; the version worth proposing is a side elevation of the round parts and
  anything the census flagged. The pose would have to go in the file path, not only in `config_key`.
- 2026-08-31, 2026-09-27: not defects, however odd they look. 3941's borehole at iso is the authored axle-hole
  rim, and the front stud's shadow hides its near lip. The wedge on 3001's back stud is the brick's back
  corner, 1.5 px above the stud top.
- 2026-08-30: cracked shells are left cracked. HLR needs solidity to hide things and a crack could leak a
  sight-line; measured on 3941 (319 of 478 edges unpaired) it does not. A future occlusion bug is the one
  place to reconsider sewing.

## Traps

- 2026-10-07: an `onto run --pausable` pool needs an onto agent from 2026-10-07 or later. An older one stops the
  batch and leaves the isolated render running.
- 2026-10-07: naive's golden hashes differ between nodes (3942c on teitou against msb-uai), so re-freeze
  `hashes.txt` on one node.
- 2026-09-28: `tests/test_lab_tally.py` reads git, so it fails in a `git archive` extraction.
  `tests/goldens/part-years.csv` is not reproducible: a tie on the `design` route flipped row 6567 between
  runs (seen 2026-09-15).
- 2026-09-17: headless captures of the lab need CDP with a wait selector (`debug/shots/shoot3.mjs`,
  gitignored); `--screenshot` with `--virtual-time-budget` photographs the "page did not start" trap. Close
  the browser after: 21 leaked ones wedged the lab server.
- 2026-09-16: judge "extra ink" at full size, never in a contact sheet. A 300 px panel hid the seam round
  11833's side wall, and three `missing` rows looked clean at that size while the edge oracle found a gap.
- 2026-09-10: onto unions a job's finished items by task name, not by output directory. A relaunch under an old
  task name skips every item it recognizes and exits 0; give a re-run a new name.
- 2026-09-10: several sessions share this checkout, and a commit can take hunks that are not yours.
  `git commit --only <path>` takes the whole working-tree state of that path; `git apply --cached` scopes
  by hunk. Stage explicit paths, never `git add -A`, and edit `defects.toml` in place: `lab.defects.save()`
  reformats the hand edits around yours.
- 2026-09-10: judge a defect against the reference, not by comparing engines, which can agree on the defect.
  Both once drew the same stray chord across an arch.
- 2026-09-10: a run is not a revision. One run landed rows from six builds, and a rebuild restamps every
  `runs.started`. `tally.history` replays in run order and `tally.by_build` keeps the date axis; do not
  merge them.
- 2026-09-09: `onto run --in <tree>` and `onto warm` do not sync, so a hand launch runs whatever the node last
  got. `run-slot.sh` checks this. `onto sync` ships this checkout's uncommitted edits, other sessions'
  included, and `--force` deletes node files the sync is not sending, renders you have not fetched among
  them. `onto fetch <node>:<path> .` flattens the tree into the repo root: name the matching directory.
- 2026-09-09: `tsc -b --noEmit` reuses a cached build state and can report clean on a tree `npm run build`
  rejects, and vitest does not typecheck at all. Run the build as its own step in `lab/`.
- 2026-09-07: LDView disagrees with the library three ways: it renders perspective, it redraws primitives at its
  own curve quality (4070's "hexagonal recess" is a circle), and its color table overrides LDConfig.
- 2026-09-07: the silhouette census reads alpha only, so it cannot see paint order, tone, or a gradient. Use
  `scripts/render-hash.py`. Composite onto white before diffing: a transparent render's hidden RGB is
  zero, and the diff comes back empty.
- 2026-09-07: `--shading outline --format png` draws no fills and no print on any engine
  (`process.draw_segments` takes none). Read a shaded or printed part's SVG, never its `.gray.png`.
- 2026-09-06: never quote a speedup from sequential runs. Alternate the sides and take the min of two, and
  measure through `cli.process_one` with the slot's own argv: `hlr.visible_segments` defaults to
  `render_px=900` where renders use 2048.
- 2026-08-31: a new CLI flag needs a line in `cli._config_from_args` as well as its `add_argument`;
  `tests/test_lab_schema.py` does not catch the omission.
- 2026-08-31: jsdom synthesizes a click whether or not the pointer was captured, and does no layout, so
  drag, capture, and zoom-level bugs show only in a real browser.
- 2026-08-31: on macOS, `sed -i` corrupts multibyte characters; use Python or an editor.
- 2026-08-30: a gate that runs green is not evidence it observes what you think. A wireframe combo sets
  `cull=False` and cannot test hidden-line removal. `BRICK_GOLDENS=1` renders 3005 alone, and
  `BRICK_GOLDENS=full pytest -q` is the whole suite, not something to run beside it.
- 2026-08-30: `trace.py` hard-codes `id="sclip"`, so several icons inlined in one HTML page clip to the first
  one's silhouette. Namespace the ids per icon.
