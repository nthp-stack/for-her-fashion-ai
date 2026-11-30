import type { MeasurementValues } from '../types/components';
export type MeasurementErrors = Partial<Record<keyof MeasurementValues | 'body_measurement', string>>;
export declare function validateMeasurementValues(values: MeasurementValues): MeasurementErrors;
/** Complete Vietnamese sentences match the existing Task8 rule-based entity parser. */
export declare function formatMeasurementsMessage(values: MeasurementValues): string;
