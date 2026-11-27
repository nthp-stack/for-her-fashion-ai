import type { ChatAdapter, ChatResponse } from '../types/chat';
import type { Task8Transport } from '../types/task8';
/** Normalize the actual snake_case Task8 response without executing its tool calls. */
export declare function normalizeTask8Response(value: unknown, requestId: string): ChatResponse;
/** The host owns HTTP/auth and the NestJS tool loop. No AI key or fetch is embedded here. */
export declare function createTask8Adapter(transport: Task8Transport): ChatAdapter;
