"""Read-only catalog for the Task 9 PoC."""

import json
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from app.nlu import normalize


FIXTURE = Path(__file__).resolve().parents[3] / "data" / "forher_dataset_v2.10.json"
CODE_PATTERN = re.compile(r"\b[A-Z]{1,5}\d{2,6}(?:C\d+[A-Z0-9]+)?\b", re.IGNORECASE | re.ASCII)
# Fixture chart IDs whose source explicitly confirms strict body-measurement limits.
STRICT_MAX_CHARTS = {2, 4, 5, 6, 8, 9}
# Row IDs flagged as estimates by the v2.10 quality report.
ESTIMATED_SIZE_ROWS = {15, 32, 33, 34}
MATERIAL_LINE = re.compile(r"^\s*[-–•]?\s*chất liệu\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
EXCHANGE_POLICY_BLOCK = re.compile(
    r"Chính sách đổi hàng For Her\s*:\s*(.*?)(?=\n\s*For Her cam kết|\Z)",
    re.IGNORECASE | re.DOTALL,
)


@dataclass(frozen=True)
class Variant:
    sku: str
    color: str | None
    size: str
    price: int
    stock: bool | None


def matching_variants(variants, color: str | None, size: str | None) -> list[Variant]:
    return [v for v in variants
            if (color is None or (v.color and re.search(
                rf"(?<!\w){re.escape(color)}(?!\w)", normalize(v.color))))
            and (size is None or v.size == size)]


@dataclass(frozen=True)
class Product:
    code: str
    name: str
    categories: tuple[str, ...]
    price: int
    material: str | None
    description: str
    variants: tuple[Variant, ...]
    chart: dict[str, dict[str, int | float]]
    strict_size_limits: bool
    # Task 10: nguồn gốc bảng size để AI giải thích căn cứ tư vấn.
    chart_id: int | None = None
    chart_name: str | None = None
    chart_source: str | None = None          # "product" | "category" | None
    estimated_chart: dict[str, dict[str, int | float]] | None = None  # dòng XL nội suy, không dùng để đề xuất
    category_ids: tuple[int, ...] = ()


class Catalog:
    def __init__(self, path: Path = FIXTURE):
        fixture = json.loads(path.read_text(encoding="utf-8-sig"))
        data = fixture["data"]
        categories = {row["id"]: row for row in data["categories"]}
        color_names = {row["id"]: row["name"] for row in data["colors"]}
        inventory = {row["variantId"]: row for row in data["inventories"]}
        charts = {row["id"]: row for row in data["sizeCharts"] if row["isActive"]}
        chart_rows = defaultdict(dict)
        estimated_rows = defaultdict(dict)
        for row in data["sizeChartRows"]:
            if row["chartId"] not in charts:
                continue
            target = estimated_rows if row["id"] in ESTIMATED_SIZE_ROWS else chart_rows
            target[row["chartId"]][row["sizeCode"]] = row["measurements"]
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
            # Ưu tiên bảng size gán cho sản phẩm, sau đó mới kế thừa bảng của danh mục (con → cha).
            chart_id, chart_source = row["sizeChartId"], "product"
            if chart_id is None:
                chart_id = category["sizeChartId"] or (parent["sizeChartId"] if parent else None)
                chart_source = "category" if chart_id is not None else None
            if chart_id not in charts:
                chart_id, chart_source = None, None
            material = MATERIAL_LINE.search(row["description"] or "") if row["baseCode"] != "DA0837" else None
            product = Product(row["baseCode"], row["name"], names, row["price"],
                              material[1].strip() if material else None,
                              row["description"] or "",
                              tuple(variants[row["id"]]), chart_rows.get(chart_id, {}),
                              chart_id in STRICT_MAX_CHARTS, chart_id,
                              charts[chart_id]["name"] if chart_id else None, chart_source,
                              estimated_rows.get(chart_id) or None,
                              tuple(i for i in (row["categoryId"], category["parentId"]) if i is not None))
            self.products[product.code.upper()] = product
            for variant in product.variants:
                self.skus[variant.sku.upper()] = product, variant
                self.exchange_policy = None
        for product in self.products.values():
            match = EXCHANGE_POLICY_BLOCK.search(product.description)
            if match:
                self.exchange_policy = match.group(1).strip()
                break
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
