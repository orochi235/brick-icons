import { useEffect, useMemo, useRef, useState } from 'react';
import { Lab, PersistedFloatingPanel } from '@weasel-js/labkit';
import type { Instrument, TrialContribution } from '@weasel-js/labkit';
import type { LabClient } from '@lab/api/client';
import { PartSearch } from '@lab/shared/PartSearch';
import { rowsFor } from '@lab/config/rows';
import { DefectList } from '@lab/defects/DefectList';
import type { Defect, DefectStatus } from '@lab/defects/useDefects';
import { setPendingPart, useOpenPart } from '@lab/config/pending';
import { LAB_PATH, PAGES } from '@lab/nav/pages';
import '@lab/app.css';

// `PersistedFloatingPanel` is a positioned box and nothing else -- it carries neither a
// title nor a dismissal, so both are written here as its first child.
function AllDefects({ client }: { client: LabClient }) {
  const openPart = useOpenPart();
  const [defects, setDefects] = useState<Defect[]>([]);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (open) void client.defects().then((rows) => setDefects(rows as Defect[]));
  }, [open, client]);

  if (!open) {
    return (
      <button type="button" className="defects-open" onClick={() => setOpen(true)}>
        Defects
      </button>
    );
  }

  return (
    <PersistedFloatingPanel anchor="bottom-right" persist="defects"
      className="defects-panel">
      <div className="defects-panel-head">
        <strong>Defects</strong>
        <button type="button" aria-label="Close defects" onClick={() => setOpen(false)}>
          x
        </button>
      </div>
      <DefectList
        defects={defects}
        onOpen={(part) => openPart(part)}
        onStatus={async (id: string, status: DefectStatus) => {
          await client.patchDefect(id, { status });
          setDefects((await client.defects()) as Defect[]);
        }}
      />
    </PersistedFloatingPanel>
  );
}

// `<Lab>` renders the shell, the workspace and a `<Trial>` per record itself,
// and puts its children in the shell's header beside the built-in controls.
// Nesting a `<LabShell>` here would lay the whole app out as one header item.
function TitleBar({ client }: { client: LabClient }) {
  const openPart = useOpenPart();
  // `?part=3001` opens that part on load -- the corpus wall is its own page,
  // so a link is the only way it can hand one over. Once, and the query is
  // dropped afterwards so a reload does not reopen it.
  const opened = useRef(false);
  useEffect(() => {
    if (opened.current) return;
    const asked = new URLSearchParams(window.location.search).get('part');
    if (!asked) return;
    opened.current = true;
    setPendingPart(asked);
    openPart(asked);
    const url = new URL(window.location.href);
    url.searchParams.delete('part');
    window.history.replaceState(null, '', url);
  }, [openPart]);

  return (
    <>
      <PartSearch client={client} onOpen={(part) => { setPendingPart(part); openPart(part); }} />
      <AllDefects client={client} />
    </>
  );
}

function CameraIcon({ size = 16 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 16 16" aria-hidden="true">
      <path fill="currentColor"
        d="M6 2h4l1 2h3v9H2V4h3zm2 3.5A3.5 3.5 0 1 0 8 12a3.5 3.5 0 0 0 0-7zm0 1.5a2 2 0 1 1 0 4 2 2 0 0 1 0-4z" />
    </svg>
  );
}

// labkit's own `snapshot` sits in the `history` group at the left; `clone` and
// `reset` already declare `end`. Re-declaring it with `end` puts all three
// together on the right. Delete this once labkit moves them itself.
const TRIAL_CHROME: TrialContribution[] = [
  {
    id: 'snapshot-right',
    region: 'toolbar',
    group: 'trial',
    end: true,
    // `render`, not `item`: an item's `onActivate` is a bare callback with no
    // access to the trial, and saving a snapshot needs `ctx.saveSnapshot`.
    render: (ctx) => (
      <button
        type="button"
        className="toolbar-icon"
        title="Save snapshot"
        aria-label="Save snapshot"
        onClick={() => ctx.saveSnapshot()}
      >
        <CameraIcon />
      </button>
    ),
  },
];

export function App({ instruments, client }:
                    { instruments: Instrument<any, any, any>[]; client: LabClient }) {
  const controls = useMemo(() => rowsFor(client), [client]);
  return (
    <Lab
      instruments={instruments}
      opening={['part-inspector']}
      storageKey="brick-icons-lab"
      title="brick-icons lab"
      pages={PAGES}
      path={LAB_PATH}
      chrome={TRIAL_CHROME}
      renderers={controls}
      suppress={['snapshot']}
    >
      <TitleBar client={client} />
    </Lab>
  );
}
