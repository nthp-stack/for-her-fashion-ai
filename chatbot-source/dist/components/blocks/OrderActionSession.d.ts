import { type ReactNode } from 'react';
import type { ChatActionServices, DraftOrderData } from '../../types/components';
type OrderState = 'idle' | 'pending' | 'failed' | 'confirmed';
type Confirm = NonNullable<ChatActionServices['confirmOrder']>;
/** Shared only by this mounted widget; never persisted or shared across users. */
export declare function OrderActionSessionProvider({ children }: {
    children: ReactNode;
}): import("react").JSX.Element;
export declare function useOrderActionSession(orderId: string | null): {
    state: OrderState;
    available: boolean;
    confirm: ((order: DraftOrderData, callback: Confirm) => void) | undefined;
};
export {};
