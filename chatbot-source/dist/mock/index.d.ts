export { createTask8MockAdapter, createMockActions, TASK8_SCENARIOS } from './task8';
export type { Task8MockScenario } from './task8';
import { type ChatAdapter, type ProductSuggestion } from '../types/chat';
export type MockScenario = 'auto' | 'products' | 'single' | 'text_only' | 'empty' | 'product_error' | 'network_error' | 'timeout' | 'partial' | 'long_reply' | 'fallback' | 'slow';
export declare const SCENARIOS: {
    value: MockScenario;
    label: string;
}[];
/** Includes edge-case fixtures so local detail lookup can resolve every card ID. */
export declare const MOCK_PRODUCTS: ProductSuggestion[];
/**
 * No HTTP, external AI, secrets or browser persistence.
 * Each request ID keeps its original scenario/delay; successful replays are cached.
 */
export declare function createMockAdapter(getScenario: () => MockScenario, getDelay: () => number): ChatAdapter;
