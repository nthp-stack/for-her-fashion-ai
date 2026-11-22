import type { ChatAdapter, ProductSuggestion } from './types/chat';
export interface ForHerChatbotProps {
    /** Keep the adapter instance stable, for example with useMemo. */
    adapter: ChatAdapter;
    /** The website owns product navigation. Receives this card's exact data. */
    onViewProduct: (product: ProductSuggestion) => void;
    defaultOpen?: boolean;
    onOpenChange?: (open: boolean) => void;
    notice?: string;
    /** Keep mock labels unless a real, verified Backend adapter is supplied. */
    dataMode?: 'mock' | 'connected';
    launcherOffset?: {
        desktopBottom?: number;
        mobileBottom?: number;
    };
    zIndex?: number;
}
/** Mount once. Closing keeps the React session in memory; unmounting clears it. */
export declare function ForHerChatbot({ adapter, onViewProduct, defaultOpen, onOpenChange, notice, dataMode, launcherOffset, zIndex }: ForHerChatbotProps): import("react").ReactPortal | null;
