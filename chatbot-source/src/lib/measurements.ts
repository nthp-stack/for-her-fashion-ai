import type { MeasurementField, MeasurementValues } from '../types/components'

/** Mirrors the Task8 NLU ranges; this does not calculate or recommend a size. */
const limits: Record<MeasurementField, readonly [number, number]> = {
  height: [130, 200], weight: [30, 150], chest: [60, 150], waist: [45, 150], hip: [60, 160],
}
const labels: Record<MeasurementField, string> = { height: 'Chiều cao', weight: 'Cân nặng', chest: 'Vòng ngực', waist: 'Vòng eo', hip: 'Vòng mông' }
export type MeasurementErrors = Partial<Record<keyof MeasurementValues | 'body_measurement', string>>

export function validateMeasurementValues(values: MeasurementValues): MeasurementErrors {
  const errors: MeasurementErrors = {}
  if (!values.product_code?.trim()) errors.product_code = 'Vui lòng nhập mã sản phẩm cần tư vấn.'
  else if (!/^[A-Za-z]{1,3}\d{2,4}$/.test(values.product_code.trim())) errors.product_code = 'Mã cần đúng định dạng hiện được hỗ trợ, ví dụ D01.'
  for (const key of ['height', 'weight', 'chest', 'waist', 'hip'] as const) {
    const value = values[key]
    if (value === undefined) {
      if (key === 'height' || key === 'weight') errors[key] = `Vui lòng nhập ${labels[key].toLowerCase()}.`
      continue
    }
    const [min, max] = limits[key]
    if (!Number.isFinite(value) || value < min || value > max || !Number.isInteger(value)) errors[key] = `${labels[key]} cần là số nguyên từ ${min} đến ${max} ${key === 'weight' ? 'kg' : 'cm'}.`
  }
  if (values.chest === undefined && values.waist === undefined && values.hip === undefined) errors.body_measurement = 'Vui lòng nhập ít nhất một số đo vòng ngực, vòng eo hoặc vòng mông.'
  return errors
}

/** Complete Vietnamese sentences match the existing Task8 rule-based entity parser. */
export function formatMeasurementsMessage(values: MeasurementValues): string {
  const parts = [`Tư vấn size mẫu ${values.product_code?.trim().toUpperCase() ?? ''}`]
  if (values.height !== undefined) parts.push(`cao ${values.height} cm`)
  if (values.weight !== undefined) parts.push(`nặng ${values.weight} kg`)
  if (values.chest !== undefined) parts.push(`vòng ngực ${values.chest} cm`)
  if (values.waist !== undefined) parts.push(`vòng eo ${values.waist} cm`)
  if (values.hip !== undefined) parts.push(`vòng mông ${values.hip} cm`)
  return `${parts.join(', ')}.`
}
