import type { ChatResponse, ProductSuggestion } from '@chatbot/types/chat'

export type Measure = 'chest' | 'waist' | 'hip'
export const measureLabels: Record<Measure, string> = { chest: 'Vòng ngực', waist: 'Vòng eo', hip: 'Vòng mông' }
export interface SampleProduct {
  code: string; name: string; price: number | null; currency: string
  material: string | null; descriptionExcerpt: string | null
  colors: string[]; sizes: string[]; chartId: number
  chartRows: { id: number; sizeCode: string; measurements: Record<string, number> }[]
  strictSizeLimits: boolean; requiredFields: string[]
  imageUrl: string | null; imageAlt: string; stockIsSample: boolean; inStock: boolean | null
}
export interface CustomerDraft {
  productCode: string; goal: 'product' | 'size'; note: string
  chest: string; waist: string; hip: string; referenceMeasure: Measure
}
export type FieldErrors = Partial<Record<keyof CustomerDraft, string>>
export type FaultMode = 'none' | 'network' | 'timeout' | 'invalid_response' | 'missing_chart' | 'partial_product' | 'loading'
export type ResultKind = 'size' | 'product' | 'need_info' | 'no_result' | 'out_of_range' | 'insufficient' | 'unrecorded'
export interface ConsultationResult {
  normalized: ChatResponse
  kind: ResultKind
  productCode: string
  size: string | null
  rule: string | null
  missingFields: string[]
  products: ProductSuggestion[]
  recordId: string
  message: string
}
export interface CompletedConsultation {
  result: ConsultationResult; draft: CustomerDraft; revision: number; turnId: string
}
export interface ConversationTurn {
  id: string; role: 'user' | 'assistant'; text: string
  delivery?: 'pending' | 'sent' | 'failed'
}
export interface DisplayError { code: 'network' | 'timeout' | 'invalid_response'; title: string; message: string }
export interface ResponseProvider {
  send(message: string, productCode: string, options: { signal: AbortSignal; fault: FaultMode; retry: boolean }): Promise<ConsultationResult>
}
export const emptyDraft: CustomerDraft = { productCode: '', goal: 'product', note: '', chest: '', waist: '', hip: '', referenceMeasure: 'chest' }
export const measureLimits: Record<Measure, [number, number]> = { chest: [60, 150], waist: [45, 150], hip: [60, 160] }
