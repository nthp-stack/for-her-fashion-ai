"""Read-only catalog for the Task 9 PoC."""

import json
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from app.nlu import normalize
from app.modules.sales_assistant.sizing import STRICT_MAX_CHARTS


FIXTURE = Path(__file__).resolve().parents[3] / "data" / "forher_dataset_v2.10.json"
CODE_PATTERN = re.compile(r"\b[A-Z]{1,5}\d{2,6}(?:C\d+[A-Z0-9]+)?\b", re.IGNORECASE | re.ASCII)
# Row IDs flagged as estimates by the v2.10 quality report.
ESTIMATED_SIZE_ROWS = {15, 32, 33, 34}
MATERIAL_LINE = re.compile(r"^\s*[-–•]?\s*chất liệu\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)


@dataclass(frozen=True)
class Variant:
    sku: str
    color: str | None
    size: str
    price: int
    stock: bool | None


@dataclass(frozen=True)
class Product:
    code: str
    name: str
    categories: tuple[str, ...]
    price: int
    material: str | None
    variants: tuple[Variant, ...]
    chart: dict[str, dict[str, int | float]]
    strict_size_limits: bool


class Catalog:
    def __init__(self, path: Path = FIXTURE):
        fixture = json.loads(path.read_text(encoding="utf-8-sig"))
        data = fixture["data"]
        categories = {row["id"]: row for row in data["categories"]}
        color_names = {row["id"]: row["name"] for row in data["colors"]}
        inventory = {row["variantId"]: row for row in data["inventories"]}
        charts = {row["id"] for row in data["sizeCharts"] if row["isActive"]}
        chart_rows = defaultdict(dict)
        for row in data["sizeChartRows"]:
            if row["chartId"] in charts and row["id"] not in ESTIMATED_SIZE_ROWS:
                chart_rows[row["chartId"]][row["sizeCode"]] = row["measurements"]
        variants = defaultdict(list)
        prices = {row["id"]: row["price"] for row in data["products"]}
        for row in data["productVariants"]:
            if not row["isActive"]:
                continue
            stock = inventory.get(row["id"], {})
            confirmed = stock.get("syncStatus") == "CONFIRMED" and stock.get("sourceQuantity") is not None
            color = color_names[row["colorId"]]
            price = row["price"] if row["price"] is not None else prices[row["productId"]]
            variants[row["productId"]].append(Variant(
                row["sku"], None if normalize(color) == "mac dinh" else color,
                row["sizeCode"], price, stock["quantity"] > 0 if confirmed else None,
            ))
        self.products: dict[str, Product] = {}
        self.skus: dict[str, tuple[Product, Variant]] = {}
        for row in data["products"]:
            if row["status"] != "ACTIVE":
                continue
            category = categories[row["categoryId"]]
            parent = categories.get(category["parentId"])
            names = (category["name"], parent["name"]) if parent else (category["name"],)
            chart_id = row["sizeChartId"] if row["sizeChartId"] is not None else category["sizeChartId"]
            material = MATERIAL_LINE.search(row["description"] or "") if row["baseCode"] != "DA0837" else None
            product = Product(row["baseCode"], row["name"], names, row["price"],
                              material[1].strip() if material else None,
                              tuple(variants[row["id"]]), chart_rows.get(chart_id, {}),
                              chart_id in STRICT_MAX_CHARTS)
            self.products[product.code.upper()] = product
            for variant in product.variants:
                self.skus[variant.sku.upper()] = product, variant
        self.colors = sorted({normalize(color) for color in color_names.values()
                              if normalize(color) != "mac dinh"}, key=lambda name: (-len(name), name))

    def named_codes(self, message: str) -> list[str]:
        found = []
        for product in self.products.values():
            name = normalize(CODE_PATTERN.sub("", product.name)).strip(" -")
            if name and re.search(rf"(?<!\w){re.escape(name)}(?!\w)", message):
                found.append(product.code)
        return found

    def codes(self, message: str) -> list[str]:
        candidates = (m.group().upper() for m in CODE_PATTERN.finditer(message))
        return list(dict.fromkeys(code for code in candidates if code in self.products or code in self.skus
                                  or re.fullmatch(r"(?:AO|AD|DA|QUA|SM|Q|D)[0-9]{2,6}", code)))

    def resolve(self, code: str) -> tuple[Product | None, Variant | None]:
        return self.skus.get(code, (self.products.get(code), None))
