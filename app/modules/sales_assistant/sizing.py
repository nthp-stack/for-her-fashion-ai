"""Interpret the explicit 'dưới ... cm' rules in the v2.10 PoC fixture."""

# These chart descriptions explicitly use strict upper bounds for body measures.
# Other charts include garment measurements or lack an unambiguous fit rule.
STRICT_MAX_CHARTS = {2, 4, 5, 6, 8, 9}
MAX_FIELDS = {"vòng 1 tối đa": "chest", "vòng 2 tối đa": "waist", "vòng 3 tối đa": "hip"}
MEASURE_LABELS = {"chest": "vòng ngực", "waist": "vòng eo", "hip": "vòng mông"}
SIZE_ORDER = ("XS", "S", "M", "L", "XL", "XXL")


def limits_by_size(rows):
    return {size: {MAX_FIELDS[key]: value for key, value in values.items() if key in MAX_FIELDS}
            for size, values in rows.items()}


def smallest_match(limits, measurements):
    return next((size for size in SIZE_ORDER if limits.get(size)
                 and all(measurements[key] < maximum for key, maximum in limits[size].items())), None)
