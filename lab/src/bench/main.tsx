import { createRoot } from 'react-dom/client';
import '@weasel-js/labkit/styles.css';
import { Bench } from '@lab/bench/Bench';
import { KitIcons } from '@lab/shared/KitIcons';

createRoot(document.getElementById('root')!).render(<KitIcons><Bench /></KitIcons>);
