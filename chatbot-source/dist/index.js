import { n as e, t } from "./chat-JMP4WvKi.js";
import { createContext as n, useCallback as r, useContext as i, useEffect as a, useId as o, useLayoutEffect as s, useRef as c, useState as l } from "react";
import { createPortal as u } from "react-dom";
import { Fragment as d, jsx as f, jsxs as p } from "react/jsx-runtime";
// src/chat/useChat.ts
var m = (e) => {
	if (e && typeof e == "object" && "code" in e && "message" in e && "retryable" in e) {
		let t = e;
		return {
			code: t.code,
			message: {
				NETWORK_ERROR: "Chưa gửi được tin nhắn. Bạn kiểm tra kết nối rồi thử lại nhé.",
				TIMEOUT: "Phản hồi mất nhiều thời gian hơn dự kiến. Bạn có thể thử lại tin này.",
				SERVICE_UNAVAILABLE: "Trợ lý đang gián đoạn. Bạn có thể thử lại sau.",
				INVALID_RESPONSE: "Chưa đọc được phản hồi. Bạn có thể thử lại tin này.",
				CANCELLED: "Đã dừng chờ phản hồi."
			}[t.code] ?? "Chưa xử lý được yêu cầu. Bạn thử lại sau nhé.",
			retryable: t.retryable === !0
		};
	}
	return {
		code: "UNKNOWN_ERROR",
		message: "Chưa gửi được tin nhắn. Bạn thử lại nhé.",
		retryable: !0
	};
};
function h(e) {
	let [t, n] = l([]), [i, o] = l(""), [s, u] = l(!1), [d, f] = l(null), [p, h] = l(null), [g, _] = l(""), v = c(crypto.randomUUID()), y = c(t), b = c(i), x = c(!1), S = c(!0), C = c(null), w = c(null), T = c(/* @__PURE__ */ new Map()), E = r((e) => {
		b.current = e, o(e);
	}, []);
	a(() => {
		y.current = t;
	}, [t]), a(() => (S.current = !0, () => {
		S.current = !1, C.current?.abort();
	}), []);
	let D = r(async ({ request: t, target: r }, i) => {
		if (x.current) return;
		x.current = !0;
		let a = new AbortController();
		C.current = a, T.current.set(t.requestId, t), u(!0), f(null), h(t), _("Đang xử lý câu hỏi. Bạn vẫn có thể đọc hoặc soạn tin tiếp theo."), i ? n((e) => [...e, {
			id: `user-${t.requestId}`,
			role: "user",
			text: t.message,
			createdAt: (/* @__PURE__ */ new Date()).toISOString(),
			requestId: t.requestId,
			delivery: "pending"
		}]) : r || n((e) => e.map((e) => e.requestId === t.requestId && e.role === "user" ? {
			...e,
			delivery: "pending"
		} : e));
		try {
			let i = await e.send(t, { signal: a.signal });
			if (!S.current || a.signal.aborted) return;
			if (i.requestId !== t.requestId || !i.replyText.trim() || i.productResult === "found" && i.products.length === 0) throw {
				code: "INVALID_RESPONSE",
				message: "",
				retryable: !0
			};
			let o = {
				id: r ?? `assistant-${t.requestId}`,
				role: "assistant",
				text: i.replyText,
				createdAt: (/* @__PURE__ */ new Date()).toISOString(),
				requestId: t.requestId,
				products: i.products,
				productResult: i.productResult,
				status: i.status
			};
			n((e) => {
				let n = e.map((e) => e.requestId === t.requestId && e.role === "user" ? {
					...e,
					delivery: "sent"
				} : e);
				return r ? n.map((e) => e.id === r ? o : e) : [...n, o];
			}), w.current = null, h(null), !r && b.current.trim() === t.message && E(""), _(`Trợ lý đã phản hồi. ${i.replyText.slice(0, 180)}`);
		} catch (e) {
			if (!S.current || a.signal.aborted) return;
			w.current = {
				request: t,
				target: r
			}, f(m(e)), r || n((e) => e.map((e) => e.requestId === t.requestId && e.role === "user" ? {
				...e,
				delivery: "failed"
			} : e)), _("");
		} finally {
			S.current && C.current === a && (x.current = !1, u(!1));
		}
	}, [e, E]);
	return {
		messages: t,
		draft: i,
		setDraft: E,
		sending: s,
		error: d,
		pendingRequest: p,
		send: r(() => {
			let e = b.current.trim();
			if (!e || Array.from(b.current).length > 2e3 || x.current) return;
			if (w.current && !w.current.target && w.current.request.message === e) {
				D(w.current, !1);
				return;
			}
			let t = y.current.filter((e) => e.delivery !== "failed" && e.delivery !== "pending").slice(-6).map(({ role: e, text: t }) => ({
				role: e,
				content: t
			})), n = {
				requestId: crypto.randomUUID(),
				conversationId: v.current,
				message: e,
				history: t
			};
			D({ request: n }, !0);
		}, [D]),
		retry: r(() => {
			w.current && D(w.current, !1);
		}, [D]),
		retryProducts: r((e) => {
			let t = e.requestId ? T.current.get(e.requestId) : void 0;
			t && D({
				request: t,
				target: e.id
			}, !1);
		}, [D]),
		retryAvailable: !s && d?.retryable === !0 && !!w.current && (!!w.current.target || i.trim() === w.current.request.message),
		announcement: g
	};
}
// src/components/MockDataContext.ts
var g = n(!0);
// src/components/SalesAssistantWidget.tsx
function _({ name: e, size: t = 20 }) {
	return /* @__PURE__ */ f("svg", {
		width: t,
		height: t,
		viewBox: "0 0 24 24",
		fill: "none",
		stroke: "currentColor",
		strokeWidth: "1.65",
		strokeLinecap: "round",
		strokeLinejoin: "round",
		"aria-hidden": "true",
		children: {
			chat: /* @__PURE__ */ f("path", { d: "M5 4h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-6 3V6a2 2 0 0 1 2-2Z" }),
			close: /* @__PURE__ */ f("path", { d: "m6 6 12 12M18 6 6 18" }),
			send: /* @__PURE__ */ f(d, { children: /* @__PURE__ */ f("path", { d: "m12 4 7 8M12 4l-7 8M12 4v17" }) }),
			shirt: /* @__PURE__ */ f("path", { d: "m8 4-5 3 3 5 2-1v10h8V11l2 1 3-5-5-3c-1 4-7 4-8 0Z" }),
			check: /* @__PURE__ */ f("path", { d: "m5 12 4 4L19 6" }),
			alert: /* @__PURE__ */ p(d, { children: [/* @__PURE__ */ f("path", { d: "m12 3 10 18H2L12 3Z" }), /* @__PURE__ */ f("path", { d: "M12 9v5m0 3v.1" })] }),
			down: /* @__PURE__ */ f("path", { d: "m5 9 7 7 7-7" })
		}[e]
	});
}
var v = (e) => e === null ? "Chưa có giá xác thực" : new Intl.NumberFormat("vi-VN", {
	style: "currency",
	currency: "VND",
	maximumFractionDigits: 0
}).format(e);
function y({ product: e }) {
	let [t, n] = l(!1);
	return a(() => n(!1), [e.imageUrl]), e.imageUrl && !t ? /* @__PURE__ */ f("img", {
		className: "product-image",
		src: e.imageUrl,
		alt: e.imageAlt,
		width: "180",
		height: "225",
		loading: "lazy",
		onError: () => n(!0)
	}) : /* @__PURE__ */ p("div", {
		className: "product-image image-placeholder",
		role: "img",
		"aria-label": `${e.name} — chưa có hình ảnh`,
		children: [/* @__PURE__ */ f(_, {
			name: "shirt",
			size: 28
		}), /* @__PURE__ */ f("span", { children: "Chưa có ảnh" })]
	});
}
function b({ product: e, onViewProduct: t }) {
	let n = i(g);
	return /* @__PURE__ */ p("article", {
		className: "product-card",
		"aria-label": e.name,
		children: [/* @__PURE__ */ f(y, { product: e }), /* @__PURE__ */ p("div", {
			className: "min-w-0 flex-1",
			children: [
				/* @__PURE__ */ f("h4", {
					className: "product-name",
					children: e.name
				}),
				/* @__PURE__ */ f("p", {
					className: "product-price",
					children: v(e.price)
				}),
				e.description && /* @__PURE__ */ f("p", {
					className: "product-description",
					children: e.description
				}),
				e.colors?.length || e.sizes?.length ? /* @__PURE__ */ p("p", {
					className: "product-attributes",
					children: [
						e.colors?.length ? `Màu: ${e.colors.join(", ")}` : "",
						e.colors?.length && e.sizes?.length ? " · " : "",
						e.sizes?.length ? `Size: ${e.sizes.join(", ")}` : ""
					]
				}) : null,
				typeof e.inStock == "boolean" && /* @__PURE__ */ f("p", {
					className: "product-attributes",
					children: e.inStock ? n ? "Còn hàng trong dữ liệu mô phỏng" : "Còn hàng" : n ? "Tạm hết hàng trong dữ liệu mô phỏng" : "Tạm hết hàng"
				}),
				/* @__PURE__ */ f("button", {
					className: "product-action",
					onClick: () => t(e),
					"aria-label": `Xem sản phẩm: ${e.name}`,
					children: "Xem sản phẩm"
				})
			]
		})]
	});
}
function x({ message: e, sending: t, onViewProduct: n, onRetryProducts: r }) {
	let a = i(g);
	return e.productResult === "empty" ? /* @__PURE__ */ p("div", {
		className: "result-notice",
		children: [/* @__PURE__ */ f(_, { name: "shirt" }), /* @__PURE__ */ p("div", { children: [/* @__PURE__ */ f("strong", { children: "Chưa tìm thấy sản phẩm phù hợp" }), /* @__PURE__ */ f("p", { children: "Thử thay đổi kiểu dáng, màu sắc hoặc khoảng ngân sách nhé." })] })]
	}) : e.productResult === "error" ? /* @__PURE__ */ p("div", {
		className: "result-notice result-error",
		children: [/* @__PURE__ */ f(_, { name: "alert" }), /* @__PURE__ */ p("div", { children: [
			/* @__PURE__ */ f("strong", { children: "Chưa tải được phần sản phẩm" }),
			/* @__PURE__ */ f("p", { children: "Phần tư vấn vẫn ở trên. Bạn có thể tải lại danh sách." }),
			/* @__PURE__ */ f("button", {
				className: "text-action",
				disabled: t,
				onClick: () => r(e),
				children: "Thử tải lại sản phẩm"
			})
		] })]
	}) : e.productResult === "found" ? /* @__PURE__ */ p("div", {
		className: "suggestion-list",
		"aria-label": "Sản phẩm được gợi ý",
		children: [/* @__PURE__ */ f("p", {
			className: "sample-label",
			children: a ? "Sản phẩm và giá minh họa" : "Sản phẩm được gợi ý"
		}), e.products?.map((e) => /* @__PURE__ */ f(b, {
			product: e,
			onViewProduct: n
		}, e.id))]
	}) : null;
}
function S({ message: e, ...t }) {
	let n = i(g);
	return /* @__PURE__ */ p("li", {
		className: `chat-message ${e.role}`,
		"data-role": e.role,
		"data-request-id": e.requestId,
		"data-message-id": e.id,
		children: [
			/* @__PURE__ */ f("p", {
				className: "message-author",
				children: e.role === "user" ? "Bạn" : "Trợ lý For Her"
			}),
			/* @__PURE__ */ f("div", {
				className: "message-text",
				children: e.text
			}),
			e.role === "user" && e.delivery === "failed" && /* @__PURE__ */ f("span", {
				className: "delivery-label",
				children: "Chưa gửi thành công"
			}),
			e.role === "user" && e.delivery === "pending" && /* @__PURE__ */ f("span", {
				className: "delivery-label",
				children: "Đang gửi"
			}),
			e.role === "assistant" && /* @__PURE__ */ p(d, { children: [/* @__PURE__ */ f(x, {
				message: e,
				...t
			}), e.status === "fallback" && /* @__PURE__ */ p("p", {
				className: "fallback-notice",
				children: ["Đang dùng câu trả lời dự phòng", n ? " · mô phỏng" : ""]
			})] })
		]
	});
}
var C = [
	"Gợi ý váy đi làm.",
	"Tìm sản phẩm trong ngân sách của tôi.",
	"Gợi ý cách phối đồ."
];
function w({ messages: e, sending: t, open: n, onChoose: r, onViewProduct: a, onRetryProducts: o }) {
	let u = i(g), d = c(null), m = c(!0), [h, v] = l(!1), y = c(0);
	return s(() => {
		let t = d.current;
		t && (n && m.current && e.length > 0 ? t.scrollTop = t.scrollHeight : e.length > y.current && e.at(-1)?.role === "assistant" && v(!0), y.current = e.length);
	}, [
		e,
		t,
		n
	]), /* @__PURE__ */ p("div", {
		className: "transcript-shell",
		children: [/* @__PURE__ */ p("div", {
			className: "message-viewport",
			ref: d,
			tabIndex: 0,
			"aria-label": "Nội dung hội thoại",
			onScroll: () => {
				let e = d.current;
				e && (m.current = e.scrollHeight - e.scrollTop - e.clientHeight < 56, m.current && v(!1));
			},
			children: [
				!e.length && /* @__PURE__ */ p("div", {
					className: "welcome-state",
					children: [
						/* @__PURE__ */ f("div", {
							className: "welcome-mark",
							children: /* @__PURE__ */ f(_, {
								name: "chat",
								size: 26
							})
						}),
						/* @__PURE__ */ p("h3", { children: [
							"Hôm nay, bạn muốn",
							/* @__PURE__ */ f("br", {}),
							"tìm điều gì?"
						] }),
						/* @__PURE__ */ f("p", { children: "Một chiếc váy đi làm hay một cách phối mới? Mình cùng bắt đầu từ nhu cầu của bạn." }),
						/* @__PURE__ */ f("div", {
							className: "quick-replies",
							"aria-label": "Câu hỏi gợi ý",
							children: C.map((e) => /* @__PURE__ */ f("button", {
								onClick: () => r(e),
								children: e
							}, e))
						}),
						u && /* @__PURE__ */ p("p", {
							className: "welcome-disclosure",
							children: [
								"Bản mẫu sử dụng dữ liệu giả lập.",
								/* @__PURE__ */ f("br", {}),
								"Không thực hiện đặt hàng hoặc thanh toán."
							]
						})
					]
				}),
				/* @__PURE__ */ f("ol", {
					className: "message-list",
					role: "log",
					"aria-label": "Tin nhắn",
					"aria-live": "off",
					children: e.map((e) => /* @__PURE__ */ f(S, {
						message: e,
						sending: t,
						onViewProduct: a,
						onRetryProducts: o
					}, e.id))
				}),
				t && /* @__PURE__ */ p("div", {
					className: "loading-row",
					"aria-hidden": "true",
					children: [/* @__PURE__ */ f("span", { className: "loading-pulse" }), /* @__PURE__ */ f("span", { children: "Đang xử lý câu hỏi…" })]
				})
			]
		}), h && /* @__PURE__ */ p("button", {
			className: "latest-button",
			onClick: () => {
				let e = d.current;
				e && (e.scrollTop = e.scrollHeight), m.current = !0, v(!1);
			},
			children: [/* @__PURE__ */ f(_, {
				name: "down",
				size: 16
			}), "Xem phản hồi mới"]
		})]
	});
}
function T({ error: e, sending: t, retryAvailable: n, onRetry: r }) {
	return e ? /* @__PURE__ */ p("div", {
		className: "chat-error",
		role: "alert",
		children: [/* @__PURE__ */ f(_, { name: "alert" }), /* @__PURE__ */ p("div", { children: [/* @__PURE__ */ f("p", { children: e.message }), n ? /* @__PURE__ */ f("button", {
			className: "text-action",
			disabled: t,
			onClick: r,
			children: "Thử lại tin nhắn"
		}) : /* @__PURE__ */ f("p", {
			className: "error-hint",
			children: "Nội dung đã đổi hoặc chưa thể thử lại. Bạn có thể gửi câu hỏi mới."
		})] })]
	}) : null;
}
function E({ value: t, sending: n, onChange: r, onSubmit: i, inputRef: a }) {
	let l = o(), u = o(), d = o(), m = c(!1), h = Array.from(t).length, g = h > e;
	return s(() => {
		let e = a.current;
		e && (e.style.height = "auto", e.style.height = `${Math.min(e.scrollHeight, 120)}px`);
	}, [t, a]), /* @__PURE__ */ p("form", {
		className: "chat-composer",
		onSubmit: (e) => {
			e.preventDefault(), i();
		},
		children: [
			/* @__PURE__ */ f("label", {
				htmlFor: l,
				children: "Tin nhắn của bạn"
			}),
			/* @__PURE__ */ p("div", {
				className: `composer-field ${g ? "invalid" : ""}`,
				children: [/* @__PURE__ */ f("textarea", {
					id: l,
					ref: a,
					value: t,
					rows: 1,
					placeholder: "Bạn đang tìm gì hôm nay?",
					"aria-describedby": `${u} ${d}`,
					"aria-invalid": g || void 0,
					onChange: (e) => r(e.target.value),
					onKeyDown: (e) => {
						e.key !== "Enter" || e.shiftKey || e.nativeEvent.isComposing || m.current || e.keyCode === 229 || (e.preventDefault(), i());
					},
					onCompositionStart: () => {
						m.current = !0;
					},
					onCompositionEnd: () => {
						m.current = !1;
					}
				}), /* @__PURE__ */ f("button", {
					className: "send-button",
					type: "submit",
					disabled: n || !t.trim() || g,
					"aria-label": "Gửi tin nhắn",
					children: /* @__PURE__ */ f(_, { name: "send" })
				})]
			}),
			/* @__PURE__ */ p("div", {
				className: "composer-help",
				children: [/* @__PURE__ */ f("p", {
					id: u,
					children: "Enter để gửi · Shift+Enter xuống dòng"
				}), /* @__PURE__ */ f("span", {
					"aria-label": `${h} trên ${e} ký tự`,
					children: h >= 1800 ? `${h}/2000` : ""
				})]
			}),
			/* @__PURE__ */ f("p", {
				id: d,
				className: "validation-copy",
				"aria-live": "polite",
				children: g ? "Tin nhắn vượt 2.000 ký tự. Bạn rút ngắn một chút nhé." : ""
			})
		]
	});
}
function D({ adapter: e, open: t, mobile: n, onOpenChange: r, onViewProduct: s, notice: u }) {
	let m = i(g), v = o(), y = o(), b = o(), x = h(e), S = c(null), C = c(null), D = c(null), O = c(null), [k, A] = l(0), j = c(0);
	a(() => {
		x.messages.length > j.current && x.messages.at(-1)?.role === "assistant" && !t && A((e) => e + 1), t && A(0), j.current = x.messages.length;
	}, [x.messages, t]), a(() => {
		if (!t) return;
		let e = requestAnimationFrame(() => (n ? D.current : C.current)?.focus({ preventScroll: !0 }));
		return () => cancelAnimationFrame(e);
	}, [t, n]), a(() => {
		if (!t || !n) return;
		let e = document.body.style.overflow;
		document.body.style.overflow = "hidden";
		let r = () => {
			let e = window.visualViewport;
			O.current?.style.setProperty("--visual-height", `${e?.height ?? innerHeight}px`), O.current?.style.setProperty("--visual-top", `${e?.offsetTop ?? 0}px`);
		};
		return r(), window.visualViewport?.addEventListener("resize", r), window.visualViewport?.addEventListener("scroll", r), () => {
			document.body.style.overflow = e, window.visualViewport?.removeEventListener("resize", r), window.visualViewport?.removeEventListener("scroll", r), O.current?.style.removeProperty("--visual-height"), O.current?.style.removeProperty("--visual-top");
		};
	}, [t, n]);
	let M = () => {
		r(!1), requestAnimationFrame(() => S.current?.focus({ preventScroll: !0 }));
	};
	return /* @__PURE__ */ p(d, { children: [
		/* @__PURE__ */ p("button", {
			className: `chat-launcher ${t && n ? "mobile-hidden" : ""}`,
			ref: S,
			"aria-label": t ? "Thu gọn trợ lý tư vấn" : "Mở trợ lý tư vấn",
			"aria-expanded": t,
			"aria-controls": v,
			onClick: () => t ? M() : r(!0),
			children: [
				/* @__PURE__ */ f(_, { name: t ? "close" : "chat" }),
				/* @__PURE__ */ f("span", { children: t ? "Thu gọn" : "Tư vấn cùng AI" }),
				k > 0 && /* @__PURE__ */ f("span", {
					className: "unread-count",
					"aria-label": `${k} phản hồi mới`,
					children: k
				})
			]
		}),
		/* @__PURE__ */ p("section", {
			id: v,
			className: "chat-panel",
			ref: O,
			role: "dialog",
			"aria-labelledby": y,
			"aria-describedby": b,
			"aria-modal": n || void 0,
			hidden: !t,
			onKeyDown: (e) => {
				if (e.nativeEvent.isComposing || e.keyCode === 229 || (e.key === "Escape" && (e.preventDefault(), M()), !n || e.key !== "Tab")) return;
				let t = Array.from(O.current?.querySelectorAll("button:not([disabled]),textarea,[tabindex=\"0\"]") ?? []).filter((e) => e.offsetParent !== null), r = t[0], i = t.at(-1);
				e.shiftKey && (document.activeElement === r || document.activeElement === D.current) ? (e.preventDefault(), i?.focus()) : !e.shiftKey && document.activeElement === i && (e.preventDefault(), r?.focus());
			},
			children: [
				/* @__PURE__ */ p("header", {
					className: "chat-header",
					children: [
						/* @__PURE__ */ f("div", {
							className: "assistant-symbol",
							children: /* @__PURE__ */ f(_, {
								name: "chat",
								size: 24
							})
						}),
						/* @__PURE__ */ p("div", {
							className: "min-w-0 flex-1",
							children: [/* @__PURE__ */ f("h2", {
								id: y,
								ref: D,
								tabIndex: -1,
								children: "AI Sales Assistant"
							}), /* @__PURE__ */ f("p", {
								id: b,
								children: "Tư vấn sản phẩm & phong cách"
							})]
						}),
						/* @__PURE__ */ f("button", {
							className: "icon-button",
							onClick: M,
							"aria-label": "Đóng trò chuyện",
							children: /* @__PURE__ */ f(_, { name: "close" })
						})
					]
				}),
				(u || m) && /* @__PURE__ */ f("div", {
					className: "demo-strip",
					children: u ?? "Bản mẫu Task 8.2 · dữ liệu giả lập"
				}),
				/* @__PURE__ */ f(w, {
					messages: x.messages,
					sending: x.sending,
					open: t,
					onChoose: (e) => {
						x.setDraft(e), C.current?.focus();
					},
					onViewProduct: s,
					onRetryProducts: x.retryProducts
				}),
				/* @__PURE__ */ f(T, {
					error: x.error,
					sending: x.sending,
					retryAvailable: x.retryAvailable,
					onRetry: x.retry
				}),
				/* @__PURE__ */ f(E, {
					value: x.draft,
					sending: x.sending,
					onChange: x.setDraft,
					onSubmit: x.send,
					inputRef: C
				})
			]
		}),
		/* @__PURE__ */ f("div", {
			className: "sr-only",
			role: "status",
			"aria-live": "polite",
			"aria-atomic": "true",
			children: t ? x.announcement : k ? "Có phản hồi mới từ trợ lý." : ""
		})
	] });
}
// src/ForHerChatbot.tsx
function O({ adapter: e, onViewProduct: t, defaultOpen: n = !1, onOpenChange: r, notice: i, dataMode: o = "mock", launcherOffset: s, zIndex: c = 1e3 }) {
	let [d, p] = l(n), [m, h] = l(!1), [_, v] = l(null);
	a(() => {
		let e = document.createElement("div");
		return e.dataset.forHerChatbot = "", document.body.appendChild(e), v(e), () => {
			e.remove();
		};
	}, []), a(() => {
		let e = window.matchMedia("(max-width: 639px)"), t = () => h(e.matches);
		return t(), e.addEventListener("change", t), () => e.removeEventListener("change", t);
	}, []), a(() => {
		if (!_ || !d || !m) return;
		let e = /* @__PURE__ */ new Map(), t = () => {
			for (let t of Array.from(document.body.children)) t instanceof HTMLElement && t !== _ && !/^(SCRIPT|STYLE|LINK)$/.test(t.tagName) && (e.has(t) || e.set(t, t.inert), t.inert = !0);
		};
		t();
		let n = new MutationObserver(t);
		return n.observe(document.body, { childList: !0 }), () => {
			n.disconnect(), e.forEach((e, t) => {
				t.inert = e;
			});
		};
	}, [
		_,
		d,
		m
	]);
	let y = (e) => {
		p(e), r?.(e);
	}, b = {
		"--fh-launcher-bottom": `${s?.desktopBottom ?? 24}px`,
		"--fh-mobile-bottom": `${s?.mobileBottom ?? 88}px`,
		"--fh-z-index": c
	};
	return _ ? u(/* @__PURE__ */ f("div", {
		className: "fh-chatbot",
		style: b,
		children: /* @__PURE__ */ f(g.Provider, {
			value: o === "mock",
			children: /* @__PURE__ */ f(D, {
				adapter: e,
				open: d,
				mobile: m,
				onOpenChange: y,
				onViewProduct: t,
				notice: i
			})
		})
	}), _) : null;
}
export { O as ForHerChatbot, t as MAX_HISTORY_TURNS, e as MAX_MESSAGE_CODE_POINTS };
