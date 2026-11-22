import { createRoot } from 'react-dom/client';
import '@weasel-js/labkit/styles.css';
import { createClient } from '@lab/api/client';
import { ReviewPage } from '@lab/review/ReviewPage';
import { KitIcons } from '@lab/shared/KitIcons';

createRoot(document.getElementById('root')!).render(
  <KitIcons><ReviewPage client={createClient()} /></KitIcons>,
);
