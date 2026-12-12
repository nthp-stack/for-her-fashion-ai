import type { ProductSuggestion } from './chat';
export type MeasurementField = 'height' | 'weight' | 'chest' | 'waist' | 'hip';
export interface MeasurementValues {
    product_code?: string;
    height?: number;
    weight?: number;
    chest?: number;
    waist?: number;
    hip?: number;
}
export interface MeasurementFormData {
    missing_fields: string[];
    invalid_fields: string[];
    prefill: MeasurementValues;
}
/** Host-supplied verified chart, or explicitly labelled mock data. */
export interface SizeChart {
    title: string;
    rows: {
        size: string;
        height?: string;
        weight?: string;
        chest?: string;
        waist?: string;
        hip?: string;
    }[];
    sourceUrl?: string;
}
export interface SizeResultData {
    product_code: string;
    recommended_size: string | null;
    rule_applied: string | null;
    in_stock: boolean | null;
    show_size_chart: boolean;
    chart?: SizeChart;
}
export interface DraftOrderData {
    order_id: string | null;
    status: 'DRAFT' | 'OUT_OF_STOCK' | 'FAILED';
    product_code: string;
    product_name?: string;
    color: string | null;
    size: string | null;
    quantity: number;
    subtotal: number | null;
    shipping_fee: number | null;
    total: number | null;
    hold_minutes: number | null;
    /** PROPOSED extension. No true hold countdown is inferred from hold_minutes alone. */
    expires_at: string | null;
    /** Informational only; never used as an arbitrary fetch destination. */
    confirm_action: string | null;
}
export interface QuotationData {
    quote_id: string;
    quote_version: number;
    quote_status: 'PENDING_CONFIRMATION';
    product_code: string;
    product_name: string;
    sku: string;
    color: string | null;
    size: string;
    quantity: number;
    unit_price: number;
    total_price: number;
    currency: 'VND';
    in_stock: boolean | null;
    is_sample_data: boolean;
    requires_confirmation: boolean;
    confirmation_message: string;
}
export type ChatBlock = {
    type: 'product_card';
    data: ProductSuggestion;
} | {
    type: 'size_result';
    data: SizeResultData;
} | {
    type: 'measurement_form';
    data: MeasurementFormData;
} | {
    type: 'quotation_card';
    data: QuotationData;
} | {
    type: 'order_confirmation';
    data: DraftOrderData;
} | {
    type: 'policy_source';
    data: {
        title: string;
        content: string | null;
        source: string | null;
    };
} | {
    type: 'handoff_button';
    data: {
        label: string;
    };
} | {
    type: 'quick_replies';
    data: {
        options: string[];
    };
};
export interface OrderConfirmationResult {
    status: 'confirmed';
    orderId: string;
}
export interface HandoffResult {
    status: 'accepted' | 'pending';
    referenceId?: string;
}
export interface ChatActionOptions {
    signal: AbortSignal;
    requestId: string;
}
export interface ChatActionServices {
    loadSizeChart?: (productCode: string, options: {
        signal: AbortSignal;
    }) => Promise<SizeChart>;
    confirmOrder?: (order: DraftOrderData, options: ChatActionOptions) => Promise<OrderConfirmationResult>;
    requestHandoff?: (options: ChatActionOptions) => Promise<HandoffResult>;
    contacts?: {
        hotline?: string;
        zaloUrl?: string;
    };
}
