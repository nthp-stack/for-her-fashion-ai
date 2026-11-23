import type { ChatActionServices, ChatBlock } from '../../types/components';
import type { ProductSuggestion } from '../../types/chat';
import '../blocks.css';
export { QuickReplies } from './QuickReplies';
export interface ChatBlockRendererProps {
    blocks: ChatBlock[];
    disabled: boolean;
    onSend: (text: string) => boolean;
    onViewProduct: (product: ProductSuggestion) => void;
    services?: ChatActionServices;
}
/** quick_replies is rendered once in the footer by the host widget. */
export declare function ChatBlockRenderer({ blocks, disabled, onSend, onViewProduct, services }: ChatBlockRendererProps): import("react").JSX.Element;
