import { useId, useRef, useState, type FormEvent } from 'react'
import { Check, Ruler } from 'lucide-react'
import type { MeasurementFormData, MeasurementValues } from '../../types/components'
import { formatMeasurementsMessage, validateMeasurementValues } from '../../lib/measurements'

const fields = [
  { key: 'height', label: 'Chiều cao', unit: 'cm', min: 130, max: 200 },
  { key: 'weight', label: 'Cân nặng', unit: 'kg', min: 30, max: 150 },
  { key: 'chest', label: 'Vòng ngực', unit: 'cm', min: 60, max: 150 },
  { key: 'waist', label: 'Vòng eo', unit: 'cm', min: 45, max: 150 },
  { key: 'hip', label: 'Vòng mông', unit: 'cm', min: 60, max: 160 },
] as const
const names: Record<string, string> = {
  product_code: 'mã sản phẩm', height: 'chiều cao', weight: 'cân nặng',
  chest: 'vòng ngực', waist: 'vòng eo', hip: 'vòng mông', body_measurement: 'ít nhất một số đo ngực, eo hoặc mông',
}
type Draft = Record<keyof MeasurementValues, string>
function initialDraft(values: MeasurementValues): Draft {
  return {
    product_code: values.product_code ?? '', height: values.height?.toString() ?? '',
    weight: values.weight?.toString() ?? '', chest: values.chest?.toString() ?? '',
    waist: values.waist?.toString() ?? '', hip: values.hip?.toString() ?? '',
  }
}

export function MeasurementForm({ data, disabled, onSend }: {
  data: MeasurementFormData; disabled: boolean; onSend: (text: string) => boolean
}) {
  const id = useId()
  const ref = useRef<HTMLFormElement>(null)
  const [draft, setDraft] = useState(() => initialDraft(data.prefill))
  const [errors, setErrors] = useState<ReturnType<typeof validateMeasurementValues>>({})
  const [submitted, setSubmitted] = useState(false)
  function submit(event: FormEvent) {
    event.preventDefault()
    if (disabled || submitted) return
    const values: MeasurementValues = { product_code: draft.product_code.trim().toUpperCase() }
    for (const { key } of fields) {
      if (draft[key].trim()) values[key] = Number(draft[key].replace(',', '.'))
    }
    const found = validateMeasurementValues(values)
    setErrors(found)
    if (Object.keys(found).length) {
      const key = Object.keys(found)[0] === 'body_measurement' ? 'chest' : Object.keys(found)[0]
      ref.current?.querySelector<HTMLInputElement>(`[name="${key}"]`)?.focus()
      return
    }
    if (onSend(formatMeasurementsMessage(values))) setSubmitted(true)
  }
  if (submitted) return <section className="chat-block block-submitted" data-component="measurement_form" data-block-type="measurement_form"><Check size={18} aria-hidden="true" /><p>Đã gửi số đo trong hội thoại.</p></section>
  return <form className="chat-block block-measurements" ref={ref} onSubmit={submit} noValidate
    aria-labelledby={`${id}-title`} data-component="measurement_form" data-block-type="measurement_form" data-testid="measurement-form">
    <h4 className="block-heading" id={`${id}-title`}><Ruler size={18} aria-hidden="true" />Bổ sung số đo</h4>
    <p className="block-secondary" id={`${id}-hint`}>Cần mã sản phẩm, chiều cao, cân nặng và ít nhất một số đo ngực, eo hoặc mông.</p>
    {data.missing_fields.length > 0 && <p className="block-secondary">Còn thiếu: {data.missing_fields.map(key => names[key] ?? key).join(', ')}.</p>}
    {data.invalid_fields.length > 0 && <p className="block-secondary">Vui lòng kiểm tra lại: {data.invalid_fields.map(key => names[key] ?? key).join(', ')}.</p>}
    <div className="measurement-grid">
      <div className="measurement-field measurement-product">
        <label htmlFor={`${id}-product`}>Mã sản phẩm <span aria-hidden="true">*</span></label>
        <input id={`${id}-product`} name="product_code" value={draft.product_code} maxLength={64} autoComplete="off" placeholder="Ví dụ: D01"
          disabled={disabled} required aria-invalid={Boolean(errors.product_code)} aria-describedby={errors.product_code ? `${id}-product-error` : `${id}-hint`}
          onChange={event => setDraft(current => ({ ...current, product_code: event.target.value }))} />
        {errors.product_code && <p className="measurement-error" id={`${id}-product-error`}>{errors.product_code}</p>}
      </div>
      {fields.map(({ key, label, unit, min, max }) => <div className="measurement-field" key={key}>
        <label htmlFor={`${id}-${key}`}>{label} ({unit}){(key === 'height' || key === 'weight') && <span aria-hidden="true"> *</span>}</label>
        <input id={`${id}-${key}`} name={key} type="text" inputMode="decimal" value={draft[key]} maxLength={7}
          placeholder={`${min}–${max}`} disabled={disabled} required={key === 'height' || key === 'weight'}
          aria-invalid={Boolean(errors[key] || (key === 'chest' && errors.body_measurement))}
          aria-describedby={[errors[key] ? `${id}-${key}-error` : `${id}-hint`, errors.body_measurement && ['chest', 'waist', 'hip'].includes(key) ? `${id}-body-error` : ''].filter(Boolean).join(' ')}
          onChange={event => setDraft(current => ({ ...current, [key]: event.target.value }))} />
        {errors[key] && <p className="measurement-error" id={`${id}-${key}-error`}>{errors[key]}</p>}
      </div>)}
    </div>
    {errors.body_measurement && <p className="measurement-error" id={`${id}-body-error`} role="alert">{errors.body_measurement}</p>}
    {Object.keys(errors).length > 0 && <span className="sr-only" role="alert">Số đo chưa hợp lệ. Vui lòng kiểm tra các trường được đánh dấu.</span>}
    <button type="submit" className="block-button block-button-primary" disabled={disabled}>Gửi số đo</button>
  </form>
}
