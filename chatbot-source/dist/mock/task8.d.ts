import type { ChatAdapter } from '../types/chat';
import type { ChatActionServices } from '../types/components';
export type Task8MockScenario = 'auto' | 'all_components' | 'measurement' | 'backend_size' | 'order' | 'order_expired' | 'order_no_expiry' | 'policy' | 'handoff' | 'fallback' | 'network_error' | 'partial';
export declare const TASK8_SCENARIOS: {
    value: Task8MockScenario;
    label: string;
}[];
/** Uses genuine Task8 snake_case envelopes; all data and actions are synthetic. */
export declare function createTask8MockAdapter(getScenario?: () => Task8MockScenario, getDelay?: () => number): ChatAdapter;
/** Replace these callbacks with project Backend services after its contract is agreed. */
export declare function createMockActions({ failOrderOnce, failHandoffOnce, delayMs }?: {
    failOrderOnce?: boolean;
    failHandoffOnce?: boolean;
    delayMs?: number;
}): ChatActionServices;
