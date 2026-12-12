// src/types/chat.ts
var e = 2e3, t = 6, n = (e) => typeof e == "object" && e && !Array.isArray(e) ? e : null, r = (e) => typeof e == "string" && e.trim() ? e.trim() : null, i = (e) => Array.isArray(e) ? e.flatMap((e) => r(e) ? [r(e)] : []) : [], a = (e) => typeof e == "number" && Number.isSafeInteger(e) && e >= 0 ? e : null, o = (e) => typeof e == "boolean" ? e : null;
function s(e) {
	let t = r(e);
	if (!t || /[\u0000-\u001f\u007f\\]/.test(t) || !/^https?:\/\//i.test(t) && !/^\/(?!\/)/.test(t)) return null;
	try {
		let e = new URL(t, "https://for-her.invalid");
		return !["http:", "https:"].includes(e.protocol) || e.username || e.password ? null : t;
	} catch {
		return null;
	}
}
function c(e, t, n = !1) {
	return {
		code: e,
		message: {
			INVALID_MESSAGE: "Nội dung gửi chưa hợp lệ. Vui lòng kiểm tra và gửi lại.",
			NETWORK_ERROR: "Không thể kết nối. Vui lòng kiểm tra mạng rồi thử lại.",
			TIMEOUT: "Phản hồi mất nhiều thời gian hơn dự kiến. Bạn có thể thử lại.",
			SERVICE_UNAVAILABLE: "Trợ lý tạm thời chưa thể hoàn tất yêu cầu. Bạn có thể thử lại.",
			RATE_LIMITED: "Có nhiều yêu cầu cùng lúc. Vui lòng chờ một chút rồi thử lại.",
			UNAUTHORIZED: "Phiên kết nối chưa được xác thực. Vui lòng tải lại trang.",
			FORBIDDEN: "Không thể thực hiện yêu cầu này trong phiên hiện tại.",
			INVALID_RESPONSE: "Phản hồi chưa hợp lệ hoặc chưa hoàn tất. Bạn có thể thử lại.",
			CANCELLED: "Yêu cầu đã được hủy.",
			UNKNOWN_ERROR: "Chưa thể hoàn tất yêu cầu. Vui lòng thử lại."
		}[e],
		retryable: n,
		requestId: t
	};
}
function l(e, t) {
	if (e != null && e !== t) throw c("INVALID_RESPONSE", t, !0);
}
function u(e) {
	let t = n(e) ?? {}, i = {}, a = r(t.product_code);
	a && (i.product_code = a);
	for (let e of [
		"height",
		"weight",
		"chest",
		"waist",
		"hip"
	]) {
		let n = t[e];
		typeof n == "number" && Number.isFinite(n) && (i[e] = n);
	}
	return i;
}
function d(e) {
	let t = n(e);
	if (!t || !r(t.title) || !Array.isArray(t.rows)) return;
	let i = t.rows.flatMap((e) => {
		let t = n(e);
		if (!t || !r(t.size)) return [];
		let i = { size: r(t.size) };
		for (let e of [
			"height",
			"weight",
			"chest",
			"waist",
			"hip"
		]) {
			let n = r(t[e]);
			n && (i[e] = n);
		}
		return [i];
	});
	if (!i.length) return;
	let a = s(t.sourceUrl ?? t.source_url);
	return {
		title: r(t.title),
		rows: i,
		...a ? { sourceUrl: a } : {}
	};
}
function f(t, c, l) {
	let f = n(t), p = n(f?.data);
	if (!f || !p) return null;
	switch (f.type) {
		case "product_card": {
			let e = r(p.code);
			if (!e) return null;
			let t = r(p.name) ?? `Mẫu ${e}`, n = s(p.url);
			return {
				type: "product_card",
				data: {
					id: r(p.id) ?? e,
					code: e,
					name: t,
					imageUrl: s(p.image_url ?? p.imageUrl),
					imageAlt: r(p.image_alt ?? p.imageAlt) ?? t,
					currency: "VND",
					price: a(p.price),
					description: r(p.description),
					colors: i(p.colors),
					sizes: i(p.sizes),
					inStock: o(p.in_stock),
					...n ? { url: n } : {}
				}
			};
		}
		case "size_result": {
			let e = r(p.product_code);
			if (!e || p.recommended_size !== void 0 && p.recommended_size !== null && typeof p.recommended_size != "string") return null;
			let t = d(p.chart ?? p.size_chart);
			return {
				type: "size_result",
				data: {
					product_code: e,
					recommended_size: r(p.recommended_size),
					rule_applied: r(p.rule_applied),
					in_stock: o(p.in_stock),
					show_size_chart: p.show_size_chart === !0,
					...t ? { chart: t } : {}
				}
			};
		}
		case "measurement_form": return {
			type: "measurement_form",
			data: {
				missing_fields: i(p.missing_fields ?? l),
				invalid_fields: i(p.invalid_fields),
				prefill: {
					...u(c),
					...u(p.prefill)
				}
			}
		};
		case "quotation_card": {
			let e = r(p.quote_id), t = p.quote_version, n = r(p.product_code), i = r(p.product_name), s = r(p.sku), c = r(p.size), l = p.quantity, u = a(p.unit_price), d = a(p.total_price), f = r(p.confirmation_message);
			return !e || !/^BG-[A-F0-9]{16}$/i.test(e) || typeof t != "number" || !Number.isSafeInteger(t) || t < 1 || !n || !i || !s || !c || typeof l != "number" || !Number.isSafeInteger(l) || l < 1 || u === null || d === null || !Number.isSafeInteger(u * l) || u * l !== d || p.quote_status !== "PENDING_CONFIRMATION" || p.currency !== "VND" || typeof p.is_sample_data != "boolean" || p.requires_confirmation !== !0 || f !== `Xác nhận báo giá ${e}` ? null : {
				type: "quotation_card",
				data: {
					quote_id: e,
					quote_version: t,
					quote_status: "PENDING_CONFIRMATION",
					product_code: n,
					product_name: i,
					sku: s,
					color: r(p.color),
					size: c,
					quantity: l,
					unit_price: u,
					total_price: d,
					currency: "VND",
					in_stock: o(p.in_stock),
					is_sample_data: p.is_sample_data,
					requires_confirmation: !0,
					confirmation_message: f
				}
			};
		}
		case "order_confirmation": {
			let e = r(p.product_code), t = p.quantity === void 0 ? 1 : a(p.quantity), n = p.status === void 0 ? "DRAFT" : p.status;
			if (!e || t === null || t < 1 || ![
				"DRAFT",
				"OUT_OF_STOCK",
				"FAILED"
			].includes(String(n))) return null;
			let i = r(p.expires_at), o = i && /^\d{4}-\d\d-\d\dT.+(?:Z|[+-]\d\d:\d\d)$/.test(i) && Number.isFinite(Date.parse(i)) ? i : null, s = a(p.hold_minutes), c = r(p.product_name);
			return {
				type: "order_confirmation",
				data: {
					order_id: r(p.order_id),
					status: n,
					product_code: e,
					...c ? { product_name: c } : {},
					color: r(p.color),
					size: r(p.size),
					quantity: t,
					subtotal: a(p.subtotal),
					shipping_fee: a(p.shipping_fee),
					total: a(p.total),
					hold_minutes: s,
					expires_at: o,
					confirm_action: p.confirm_action === "/api/orders/confirm" ? "/api/orders/confirm" : null
				}
			};
		}
		case "policy_source": {
			let e = r(p.title);
			return e ? {
				type: "policy_source",
				data: {
					title: e,
					content: r(p.content ?? p.excerpt),
					source: s(p.source)
				}
			} : null;
		}
		case "handoff_button": return {
			type: "handoff_button",
			data: { label: r(p.label) ?? "Liên hệ nhân viên" }
		};
		case "quick_replies": {
			let t = [...new Set(i(p.options))].filter((t) => Array.from(t).length <= e);
			return t.length ? {
				type: "quick_replies",
				data: { options: t }
			} : null;
		}
		default: return null;
	}
}
function p(e, t) {
	let r = n(e);
	if (!r) throw c("INVALID_RESPONSE", t, !0);
	if (l(r.request_id, t), r.status === "error") {
		let e = n(r.error), i = e?.code === "INVALID_SERVICE_KEY" ? "UNAUTHORIZED" : e?.code === "INVALID_REQUEST" || e?.code === "REQUEST_ID_MISMATCH" ? "INVALID_MESSAGE" : "SERVICE_UNAVAILABLE";
		throw c(i, t, i === "SERVICE_UNAVAILABLE" && e?.retryable === !0);
	}
	if (r.status === "need_backend_data") throw c("INVALID_RESPONSE", t, !0);
	let i = r.status ?? "success";
	if (![
		"success",
		"need_more_info",
		"out_of_scope",
		"rejected",
		"fallback"
	].includes(String(i)) || typeof r.reply_text != "string") throw c("INVALID_RESPONSE", t, !0);
	let a = (Array.isArray(r.ui_components) ? r.ui_components : []).flatMap((e) => {
		let t = f(e, r.entities, r.missing_fields);
		return t ? [t] : [];
	}), o = r.handoff === !0;
	o && !a.some((e) => e.type === "handoff_button") && a.push({
		type: "handoff_button",
		data: { label: "Liên hệ nhân viên" }
	});
	let s = r.reply_text.trim();
	if (!s && !a.length) throw c("INVALID_RESPONSE", t, !0);
	let u = a.flatMap((e) => e.type === "product_card" ? [e.data] : []), d = [...new Set(a.flatMap((e) => e.type === "quick_replies" ? e.data.options : []))];
	return {
		requestId: t,
		replyText: s,
		components: a,
		products: u,
		productResult: u.length ? "found" : "not_requested",
		status: i,
		handoff: o,
		...d.length ? { quickReplies: d } : {},
		...i === "fallback" && n(r.error) ? { error: c("SERVICE_UNAVAILABLE", t, !1) } : {}
	};
}
function m(e) {
	let t = e.message.trim();
	if (!/^[A-Za-z0-9._-]{1,128}$/.test(e.requestId) || !e.conversationId.trim() || Array.from(e.conversationId.trim()).length > 128 || !t || Array.from(t).length > 2e3 || e.history.length > 6) throw c("INVALID_MESSAGE", e.requestId);
	let n = e.history.map((t) => {
		let n = t.content.trim();
		if (!["user", "assistant"].includes(t.role) || !n || Array.from(n).length > 2e3) throw c("INVALID_MESSAGE", e.requestId);
		return {
			role: t.role,
			content: n
		};
	});
	return {
		request_id: e.requestId,
		conversation_id: e.conversationId.trim(),
		message: t,
		history: n,
		...e.context ? { context: e.context } : {}
	};
}
function h(e) {
	return { async send(t, r) {
		if (r.signal.aborted) throw c("CANCELLED", t.requestId);
		let i = m(t), a = !0, o = null;
		try {
			let s = await e.send(i, {
				signal: r.signal,
				onProgress(e) {
					if (!a || r.signal.aborted || o) return;
					let i = n(e);
					if (i && i.status === "need_backend_data" && typeof i.reply_text == "string" && i.reply_text.trim()) {
						try {
							l(i.request_id, t.requestId);
						} catch {
							o = c("INVALID_RESPONSE", t.requestId, !0);
							return;
						}
						r.onProgress?.({
							requestId: t.requestId,
							status: "need_backend_data",
							replyText: i.reply_text.trim()
						});
					}
				}
			});
			if (r.signal.aborted) throw c("CANCELLED", t.requestId);
			if (o) throw o;
			return p(s, t.requestId);
		} catch (e) {
			if (r.signal.aborted || n(e)?.name === "AbortError") throw c("CANCELLED", t.requestId);
			let i = n(e)?.code;
			throw typeof i == "string" && [
				"INVALID_MESSAGE",
				"NETWORK_ERROR",
				"TIMEOUT",
				"SERVICE_UNAVAILABLE",
				"RATE_LIMITED",
				"UNAUTHORIZED",
				"FORBIDDEN",
				"INVALID_RESPONSE",
				"CANCELLED",
				"UNKNOWN_ERROR"
			].includes(i) ? c(i, t.requestId, n(e)?.retryable === !0) : c("NETWORK_ERROR", t.requestId, !0);
		} finally {
			a = !1;
		}
	} };
}
export { e as i, p as n, t as r, h as t };
