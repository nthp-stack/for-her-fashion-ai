import type { MeasurementFormData } from '../../types/components';
export declare function MeasurementForm({ data, disabled, onSend }: {
    data: MeasurementFormData;
    disabled: boolean;
    onSend: (text: string) => boolean;
}): import("react").JSX.Element;
