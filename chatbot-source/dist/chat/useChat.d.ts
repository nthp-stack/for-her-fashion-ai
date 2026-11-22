import type { ChatAdapter, ChatMessage, ChatRequest, UiError } from '../types/chat';
export declare function useChat(adapter: ChatAdapter): {
    messages: ChatMessage[];
    draft: string;
    setDraft: (value: string) => void;
    sending: boolean;
    error: UiError | null;
    pendingRequest: ChatRequest | null;
    send: () => void;
    retry: () => void;
    retryProducts: (message: ChatMessage) => void;
    retryAvailable: boolean;
    announcement: string;
};
