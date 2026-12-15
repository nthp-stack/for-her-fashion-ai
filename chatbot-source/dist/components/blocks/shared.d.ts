import { type ReactNode } from 'react';
/** Only user-navigation links are accepted. Data never supplies an action endpoint. */
export declare function safeNavigationUrl(value: string | null | undefined): string | null;
export declare function money(value: number | null | undefined): string;
export declare function BlockError({ children }: {
    children: ReactNode;
}): import("react").JSX.Element;
export declare function BlockDialog({ title, open, onClose, children, testId }: {
    title: string;
    open: boolean;
    onClose: () => void;
    children: ReactNode;
    testId?: string;
}): import("react").JSX.Element;
