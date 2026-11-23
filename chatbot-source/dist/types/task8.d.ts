import type { ChatSendOptions, ChatRequest } from './chat';
/** Exact outer Task8 schema. data remains unknown until the runtime parser. */
export interface Task8Request {
    request_id: string;
    conversation_id: string;
    message: string;
    history: {
        role: 'user' | 'assistant';
        content: string;
    }[];
    context?: Record<string, unknown>;
}
export interface Task8Response {
    request_id?: string | null;
    reply_text: string;
    ui_components?: {
        type: string;
        data: unknown;
    }[];
    handoff?: boolean;
    status?: 'success' | 'need_more_info' | 'need_backend_data' | 'out_of_scope' | 'rejected' | 'fallback' | 'error';
    entities?: Record<string, unknown>;
    missing_fields?: string[];
    error?: {
        code: string;
        message: string;
        retryable?: boolean;
    } | null;
}
export interface Task8Transport {
    /** Must resolve a final response. Gateway may emit progress while it runs tools. */
    send(request: Task8Request, options: {
        signal: AbortSignal;
        onProgress?: (response: unknown) => void;
    }): Promise<unknown>;
}
export type Task8RequestMapper = (request: ChatRequest) => Task8Request;
export type ProgressOptions = ChatSendOptions;
