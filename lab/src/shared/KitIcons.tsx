import type { ReactNode } from 'react';
import { IconRegistryProvider } from '@weasel-js/icons/react';
import { icons as coreIcons } from '@weasel-js/core/icons';
import { icons as editingIcons } from '@weasel-js/editing/icons';
import { icons as kernel3dIcons } from '@weasel-js/kernel3d/icons';
import { icons as paintKindsIcons } from '@weasel-js/paint-kinds/icons';
import { icons as uiIcons } from '@weasel-js/ui/icons';

// Every namespace labkit and ui name, whole: labkit mounts no registry, and
// without one each kit button draws a placeholder.
const ICONS = [coreIcons, editingIcons, kernel3dIcons, paintKindsIcons, uiIcons];

export function KitIcons({ children }: { children: ReactNode }) {
  return <IconRegistryProvider icons={ICONS}>{children}</IconRegistryProvider>;
}
