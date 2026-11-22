import { createRoot } from 'react-dom/client';
import '@weasel-js/labkit/styles.css';
import { createClient } from '@lab/api/client';
import { IngestPage } from '@lab/ingest/IngestPage';
import { KitIcons } from '@lab/shared/KitIcons';

createRoot(document.getElementById('root')!).render(
  <KitIcons><IngestPage client={createClient()} /></KitIcons>,
);
