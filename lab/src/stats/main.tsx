import { createRoot } from 'react-dom/client';
import '@weasel-js/labkit/styles.css';
import { createClient } from '@lab/api/client';
import { StatsPage } from '@lab/stats/StatsPage';
import { KitIcons } from '@lab/shared/KitIcons';

createRoot(document.getElementById('root')!).render(
  <KitIcons><StatsPage client={createClient()} /></KitIcons>,
);
