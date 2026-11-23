import type { ChatAdapter, ProductSuggestion } from '../types/chat';
import type { ChatActionServices } from '../types/components';
type IconName = 'chat' | 'close' | 'send' | 'shirt' | 'check' | 'alert' | 'down';
export declare function Icon({ name, size }: {
    name: IconName;
    size?: number;
}): import("react").JSX.Element;
export declare const formatPrice: (price: number | null) => string;
export declare function ProductImage({ product }: {
    product: ProductSuggestion;
}): import("react").JSX.Element;
export declare function SalesAssistantWidget({ adapter, actions, open, mobile, onOpenChange, onViewProduct, notice }: {
    adapter: ChatAdapter;
    actions?: ChatActionServices;
    open: boolean;
    mobile: boolean;
    onOpenChange: (open: boolean) => void;
    onViewProduct: (product: ProductSuggestion) => void;
    notice?: string;
}): import("react").JSX.Element;
export {};
