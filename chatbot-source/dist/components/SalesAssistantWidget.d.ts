import type { ChatAdapter, ProductSuggestion } from '../types/chat';
type IconName = 'chat' | 'close' | 'send' | 'shirt' | 'check' | 'alert' | 'down';
export declare function Icon({ name, size }: {
    name: IconName;
    size?: number;
}): import("react").JSX.Element;
export declare const formatPrice: (price: number | null) => string;
export declare function ProductImage({ product }: {
    product: ProductSuggestion;
}): import("react").JSX.Element;
export declare function SalesAssistantWidget({ adapter, open, mobile, onOpenChange, onViewProduct, notice }: {
    adapter: ChatAdapter;
    open: boolean;
    mobile: boolean;
    onOpenChange: (open: boolean) => void;
    onViewProduct: (product: ProductSuggestion) => void;
    notice?: string;
}): import("react").JSX.Element;
export {};
