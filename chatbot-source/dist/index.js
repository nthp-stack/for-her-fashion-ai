import { i as e, n as t, r as n, t as r } from "./task8Adapter-B-jd0gvB.js";
import { createContext as i, createElement as a, forwardRef as o, useCallback as s, useContext as c, useEffect as l, useId as u, useLayoutEffect as d, useRef as f, useState as p } from "react";
import { createPortal as m } from "react-dom";
import { Fragment as h, jsx as g, jsxs as _ } from "react/jsx-runtime";
// src/chat/useChat.ts
var v = (e) => {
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
function y(t) {
	let [n, r] = p([]), [i, a] = p(""), [o, c] = p(!1), [u, d] = p(null), [m, h] = p(null), [g, _] = p(""), y = f(crypto.randomUUID()), b = f(n), x = f(i), S = f(0), C = f(!1), w = f(!0), T = f(null), E = f(null), D = f(/* @__PURE__ */ new Map()), O = s((e) => {
		S.current++, x.current = e, a(e);
	}, []);
	l(() => {
		b.current = n;
	}, [n]), l(() => (w.current = !0, () => {
		w.current = !1, T.current?.abort();
	}), []);
	let k = s(async (e, n) => {
		let { request: i, target: a } = e;
		if (C.current) return;
		C.current = !0;
		let o = new AbortController(), s = !0;
		T.current = o, D.current.set(i.requestId, i), c(!0), d(null), h(i), _("Đang xử lý câu hỏi. Bạn vẫn có thể đọc hoặc soạn tin tiếp theo."), n ? r((e) => [...e, {
			id: `user-${i.requestId}`,
			role: "user",
			text: i.message,
			createdAt: (/* @__PURE__ */ new Date()).toISOString(),
			requestId: i.requestId,
			delivery: "pending"
		}]) : a || r((e) => e.map((e) => e.requestId === i.requestId && e.role === "user" ? {
			...e,
			delivery: "pending"
		} : e));
		try {
			let n = await t.send(i, {
				signal: o.signal,
				onProgress: (e) => {
					if (!s || !w.current || o.signal.aborted || T.current !== o || e.requestId !== i.requestId || e.status !== "need_backend_data" || !e.replyText?.trim()) return;
					let t = {
						id: a ?? `assistant-${i.requestId}`,
						role: "assistant",
						text: e.replyText,
						createdAt: (/* @__PURE__ */ new Date()).toISOString(),
						requestId: i.requestId,
						phase: "pending_backend"
					};
					r((e) => e.some((e) => e.id === t.id) ? e.map((e) => e.id === t.id ? t : e) : [...e, t]), _(e.replyText);
				}
			});
			if (s = !1, !w.current || o.signal.aborted) return;
			if (n.requestId !== i.requestId || !n.replyText.trim() && !n.components?.length || n.productResult === "found" && n.products.length === 0) throw {
				code: "INVALID_RESPONSE",
				message: "",
				retryable: !0
			};
			let c = {
				id: a ?? `assistant-${i.requestId}`,
				role: "assistant",
				text: n.replyText,
				createdAt: (/* @__PURE__ */ new Date()).toISOString(),
				requestId: i.requestId,
				products: n.products,
				productResult: n.productResult,
				status: n.status,
				components: n.components,
				handoff: n.handoff,
				phase: "complete"
			};
			r((e) => {
				let t = e.map((e) => e.requestId === i.requestId && e.role === "user" ? {
					...e,
					delivery: "sent"
				} : e);
				return t.some((e) => e.id === c.id) ? t.map((e) => e.id === c.id ? c : e) : [...t, c];
			}), E.current = null, h(null), a || e.source === "component" || x.current.trim() !== i.message || e.draftVersion !== void 0 && e.draftVersion !== S.current || O(""), _(`Trợ lý đã phản hồi. ${n.replyText.slice(0, 180)}`);
		} catch (t) {
			if (!w.current || o.signal.aborted) return;
			E.current = e, d(v(t)), r((e) => e.map((e) => e.requestId === i.requestId ? e.role === "user" && !a ? {
				...e,
				delivery: "failed"
			} : e.phase === "pending_backend" ? {
				...e,
				phase: "interrupted"
			} : e : e)), _("");
		} finally {
			s = !1, w.current && T.current === o && (C.current = !1, c(!1));
		}
	}, [t, O]), A = s((t, n = "component") => {
		let r = t.trim();
		if (!r || Array.from(t).length > 2e3 || C.current) return !1;
		if (E.current && !E.current.target && E.current.request.message === r) return k({
			...E.current,
			source: n,
			draftVersion: S.current
		}, !1), !0;
		let i = b.current.filter((e) => e.delivery !== "failed" && e.delivery !== "pending" && e.phase !== "pending_backend" && e.phase !== "interrupted" && e.text.trim()).slice(-6).map(({ role: t, text: n }) => ({
			role: t,
			content: Array.from(n).slice(0, e).join("")
		})), a = {
			requestId: crypto.randomUUID(),
			conversationId: y.current,
			message: r,
			history: i
		};
		return k({
			request: a,
			source: n,
			draftVersion: S.current
		}, !0), !0;
	}, [k]);
	return {
		messages: n,
		draft: i,
		setDraft: O,
		sending: o,
		error: u,
		pendingRequest: m,
		send: s(() => {
			A(x.current, "composer");
		}, [A]),
		sendText: A,
		retry: s(() => {
			E.current && k(E.current, !1);
		}, [k]),
		retryProducts: s((e) => {
			let t = e.requestId ? D.current.get(e.requestId) : void 0;
			t && k({
				request: t,
				target: e.id
			}, !1);
		}, [k]),
		retryAvailable: !o && u?.retryable === !0 && !!E.current && (!!E.current.target || E.current.source === "component" || i.trim() === E.current.request.message),
		announcement: g
	};
}
// src/components/MockDataContext.ts
var b = i(!0), x = (e) => (e.match(/\d+[xX]\d+|[A-Z]?[a-z]+|[A-Z]|\d+/g) ?? []).join("-").toLowerCase();
// node_modules/lucide-react/dist/esm/shared/src/utils/toLucideIconData.mjs
function S(e, t, n = []) {
	if (t == null) throw Error("[lucide]: iconNode is required when icon name is used");
	return {
		name: x(e),
		size: 24,
		node: t,
		...n.length > 0 ? { aliases: n } : {}
	};
}
// node_modules/lucide-react/dist/esm/shared/src/utils/toCamelCase.mjs
var C = (e) => {
	let t = "", n = !1;
	for (let r of e) r === "-" || r === "_" || r <= " " ? n = t.length > 0 : (t.length === 0 ? t += r.toLowerCase() : t += n ? r.toUpperCase() : r, n = !1);
	return t;
}, w = (e) => {
	let t = C(e);
	return t.charAt(0).toUpperCase() + t.slice(1);
}, T = (...e) => {
	let t = /* @__PURE__ */ new Set();
	for (let n of e) if (typeof n == "string") for (let e of n.split(/\s+/)) e && t.add(e);
	return [...t].join(" ");
}, E = {
	xmlns: "http://www.w3.org/2000/svg",
	width: 24,
	height: 24,
	viewBox: "0 0 24 24",
	fill: "none",
	stroke: "currentColor",
	"stroke-width": 2,
	"stroke-linecap": "round",
	"stroke-linejoin": "round"
};
// node_modules/lucide-react/dist/esm/shared/src/build/buildLucideIconNode.mjs
function D(e) {
	return e != null;
}
function O(e, t = {}) {
	let n = t.attributeNames ?? {}, r = (e) => n[e] ?? e, i = e.size ?? e.width ?? E.width, a = e.size ?? e.height ?? E.height, o = e.aliases?.filter((e) => typeof e == "string" && e.trim() !== "").map((e) => `lucide-${e}`) ?? [], s = [...e.name ? [`lucide-${e.name}`] : [], ...o], c = t.className?.split(" ").filter(Boolean) ?? [], l = t.includeDefaultClasses === !1 ? T(...c) : T("lucide", ...s, ...c), u = t.absoluteStrokeWidth ? Number(t.strokeWidth ?? E["stroke-width"]) * Number(e.size ?? e.width ?? E.width) / Number(t.size ?? t.width ?? E.width) : t.strokeWidth ?? E["stroke-width"];
	return [
		"svg",
		{
			...Object.entries(E).reduce((e, [t, n]) => (e[r(t)] = n, e), {}),
			..."color" in t && t.color && { [r("stroke")]: t.color },
			..."size" in t && D(t.size) && {
				[r("width")]: t.size,
				[r("height")]: t.size
			},
			..."width" in t && D(t.width) && { [r("width")]: t.width },
			..."height" in t && D(t.height) && { [r("height")]: t.height },
			[r("stroke-width")]: u,
			...l && { [r("class")]: l },
			[r("viewBox")]: `0 0 ${i} ${a}`,
			...t.hasA11yProp === !1 ? { [r("aria-hidden")]: "true" } : {},
			..."attributes" in t && t.attributes
		},
		e.node.map((e) => {
			let [n, i, a] = e, o = t.nonScalingStroke ? {
				[r("vector-effect")]: "non-scaling-stroke",
				...i
			} : i;
			return a ? [
				n,
				o,
				a
			] : [n, o];
		})
	];
}
// node_modules/lucide-react/dist/esm/shared/src/build/buildLucideIconForReact.mjs
function k(e, t = {}) {
	return O(e, {
		...t,
		attributeNames: {
			...t.attributeNames,
			class: "className",
			"stroke-width": "strokeWidth",
			"stroke-linecap": "strokeLinecap",
			"stroke-linejoin": "strokeLinejoin",
			"vector-effect": "vectorEffect"
		}
	});
}
// node_modules/lucide-react/dist/esm/shared/src/utils/hasA11yProp.mjs
var A = (e) => {
	if (typeof e != "object" || !e) return !1;
	for (let t in e) if (Object.prototype.hasOwnProperty.call(e, t) && (t.startsWith("aria-") || t === "role" || t === "title") && e[t] != null) return !0;
	return !1;
}, ee = i({}), te = () => c(ee), ne = o(({ color: e, size: t, width: n, height: r, strokeWidth: i, absoluteStrokeWidth: o, nonScalingStroke: s, className: c = "", children: l, iconNode: u = [], icon: d = {
	node: u,
	aliases: [],
	size: 24
}, ...f }, p) => {
	let { size: m = 24, strokeWidth: h = 2, absoluteStrokeWidth: g = !1, nonScalingStroke: _ = !1, color: v = "currentColor", className: y = "" } = te() ?? {}, b = !!l || A(f), [x, S, C = []] = k(d, {
		color: e ?? v,
		width: n ?? t ?? m,
		height: r ?? t ?? m,
		strokeWidth: i ?? h,
		absoluteStrokeWidth: o ?? g,
		nonScalingStroke: s ?? _,
		className: T(y, c),
		hasA11yProp: b,
		attributes: f
	});
	return a(x, {
		ref: p,
		...S
	}, [...C.map(([e, t]) => a(e, t)), ...Array.isArray(l) ? l : [l]]);
});
// node_modules/lucide-react/dist/esm/createLucideIcon.mjs
function j(e, t = [], n = []) {
	let r = typeof e == "string" ? S(e, t, n) : e, i = o(({ className: e, ...t }, n) => a(ne, {
		ref: n,
		icon: r,
		className: e,
		...t
	}));
	return r.name && (i.displayName = w(r.name)), i;
}
// node_modules/lucide-react/dist/esm/icons/arrow-up-right.mjs
var M = {
	name: "arrow-up-right",
	size: 24,
	node: [["path", {
		d: "M7 7h10v10",
		key: "1tivn9"
	}], ["path", {
		d: "M7 17 17 7",
		key: "1vkiza"
	}]]
};
M.node;
var re = j(M), ie = {
	name: "arrow-up",
	size: 24,
	node: [["path", {
		d: "m5 12 7-7 7 7",
		key: "hav0vg"
	}], ["path", {
		d: "M12 19V5",
		key: "x0mq9r"
	}]]
};
ie.node;
var ae = j(ie), oe = {
	name: "check",
	size: 24,
	node: [["path", {
		d: "M20 6 9 17l-5-5",
		key: "1gmf2c"
	}]]
};
oe.node;
var se = j(oe), ce = {
	name: "chevron-down",
	size: 24,
	node: [["path", {
		d: "m6 9 6 6 6-6",
		key: "qrunsl"
	}]]
};
ce.node;
var le = j(ce), ue = {
	name: "circle-check",
	size: 24,
	node: [["circle", {
		cx: "12",
		cy: "12",
		r: "10",
		key: "1mglay"
	}], ["path", {
		d: "m16 9-5.5 5.5L8 12",
		key: "xofnsj"
	}]],
	aliases: ["check-circle-2"]
};
ue.node;
var de = j(ue), fe = {
	name: "circle-exclamation-point",
	size: 24,
	node: [
		["circle", {
			cx: "12",
			cy: "12",
			r: "10",
			key: "1mglay"
		}],
		["line", {
			x1: "12",
			x2: "12",
			y1: "8",
			y2: "12",
			key: "1pkeuh"
		}],
		["line", {
			x1: "12",
			x2: "12.01",
			y1: "16",
			y2: "16",
			key: "4dfq90"
		}]
	],
	aliases: ["alert-circle", "circle-alert"]
};
fe.node;
var pe = j(fe), N = {
	name: "clock-3",
	size: 24,
	node: [["circle", {
		cx: "12",
		cy: "12",
		r: "10",
		key: "1mglay"
	}], ["path", {
		d: "M12 6v6h4",
		key: "135r8i"
	}]]
};
N.node;
var me = j(N), P = {
	name: "external-link",
	size: 24,
	node: [
		["path", {
			d: "M15 3h6v6",
			key: "1q9fwt"
		}],
		["path", {
			d: "M10 14 21 3",
			key: "gplh6r"
		}],
		["path", {
			d: "M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6",
			key: "a6xqqp"
		}]
	]
};
P.node;
var F = j(P), I = {
	name: "file-text",
	size: 24,
	node: [
		["path", {
			d: "M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z",
			key: "1oefj6"
		}],
		["path", {
			d: "M14 2v5a1 1 0 0 0 1 1h5",
			key: "wfsgrz"
		}],
		["path", {
			d: "M10 9H8",
			key: "b1mrlr"
		}],
		["path", {
			d: "M16 13H8",
			key: "t4e002"
		}],
		["path", {
			d: "M16 17H8",
			key: "z1uh3a"
		}]
	]
};
I.node;
var he = j(I), L = {
	name: "headset",
	size: 24,
	node: [["path", {
		d: "M3 11h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-5Zm0 0a9 9 0 1 1 18 0m0 0v5a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3Z",
		key: "12oyoe"
	}], ["path", {
		d: "M21 16v2a4 4 0 0 1-4 4h-5",
		key: "1x7m43"
	}]]
};
L.node;
var ge = j(L), R = {
	name: "image-off",
	size: 24,
	node: [
		["line", {
			x1: "2",
			x2: "22",
			y1: "2",
			y2: "22",
			key: "a6p6uj"
		}],
		["path", {
			d: "M10.41 10.41a2 2 0 1 1-2.83-2.83",
			key: "1bzlo9"
		}],
		["line", {
			x1: "13.5",
			x2: "6",
			y1: "13.5",
			y2: "21",
			key: "1q0aeu"
		}],
		["line", {
			x1: "18",
			x2: "21",
			y1: "12",
			y2: "15",
			key: "5mozeu"
		}],
		["path", {
			d: "M3.59 3.59A1.99 1.99 0 0 0 3 5v14a2 2 0 0 0 2 2h14c.55 0 1.052-.22 1.41-.59",
			key: "mmje98"
		}],
		["path", {
			d: "M21 15V5a2 2 0 0 0-2-2H9",
			key: "43el77"
		}]
	]
};
R.node;
var _e = j(R), z = {
	name: "message-circle",
	size: 24,
	node: [["path", {
		d: "M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719",
		key: "1sd12s"
	}]]
};
z.node;
var B = j(z), V = {
	name: "package-check",
	size: 24,
	node: [
		["path", {
			d: "M12 22V12",
			key: "d0xqtd"
		}],
		["path", {
			d: "m16 17 2 2 4-4",
			key: "uh5qu3"
		}],
		["path", {
			d: "M21 11.127V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.729l7 4a2 2 0 0 0 2 .001l1.32-.753",
			key: "kpkbpo"
		}],
		["path", {
			d: "M3.29 7 12 12l8.71-5",
			key: "19ckod"
		}],
		["path", {
			d: "m7.5 4.27 8.997 5.148",
			key: "9yrvtv"
		}]
	]
};
V.node;
var ve = j(V), H = {
	name: "phone",
	size: 24,
	node: [["path", {
		d: "M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384",
		key: "9njp5v"
	}]]
};
H.node;
var U = j(H), W = {
	name: "receipt-text",
	size: 24,
	node: [
		["path", {
			d: "M13 16H8",
			key: "wsln4y"
		}],
		["path", {
			d: "M14 8H8",
			key: "1l3xfs"
		}],
		["path", {
			d: "M16 12H8",
			key: "1fr5h0"
		}],
		["path", {
			d: "M4 3a1 1 0 0 1 1-1 1.3 1.3 0 0 1 .7.2l.933.6a1.3 1.3 0 0 0 1.4 0l.934-.6a1.3 1.3 0 0 1 1.4 0l.933.6a1.3 1.3 0 0 0 1.4 0l.933-.6a1.3 1.3 0 0 1 1.4 0l.934.6a1.3 1.3 0 0 0 1.4 0l.933-.6A1.3 1.3 0 0 1 19 2a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1 1.3 1.3 0 0 1-.7-.2l-.933-.6a1.3 1.3 0 0 0-1.4 0l-.934.6a1.3 1.3 0 0 1-1.4 0l-.933-.6a1.3 1.3 0 0 0-1.4 0l-.933.6a1.3 1.3 0 0 1-1.4 0l-.934-.6a1.3 1.3 0 0 0-1.4 0l-.933.6a1.3 1.3 0 0 1-.7.2 1 1 0 0 1-1-1z",
			key: "ycz6yz"
		}]
	]
};
W.node;
var ye = j(W), G = {
	name: "ruler",
	size: 24,
	node: [
		["path", {
			d: "M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z",
			key: "icamh8"
		}],
		["path", {
			d: "m14.5 12.5 2-2",
			key: "inckbg"
		}],
		["path", {
			d: "m11.5 9.5 2-2",
			key: "fmmyf7"
		}],
		["path", {
			d: "m8.5 6.5 2-2",
			key: "vc6u1g"
		}],
		["path", {
			d: "m17.5 15.5 2-2",
			key: "wo5hmg"
		}]
	]
};
G.node;
var K = j(G), q = {
	name: "shirt",
	size: 24,
	node: [["path", {
		d: "M20.38 3.46 16 2a4 4 0 0 1-8 0L3.62 3.46a2 2 0 0 0-1.34 2.23l.58 3.47a1 1 0 0 0 .99.84H6v10c0 1.1.9 2 2 2h8a2 2 0 0 0 2-2V10h2.15a1 1 0 0 0 .99-.84l.58-3.47a2 2 0 0 0-1.34-2.23z",
		key: "1wgbhj"
	}]]
};
q.node;
var be = j(q), xe = {
	name: "triangle-exclamation-point",
	size: 24,
	node: [
		["path", {
			d: "m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3",
			key: "wmoenq"
		}],
		["path", {
			d: "M12 9v4",
			key: "juzpu7"
		}],
		["path", {
			d: "M12 17h.01",
			key: "p32p05"
		}]
	],
	aliases: ["alert-triangle", "triangle-alert"]
};
xe.node;
var Se = j(xe), Ce = {
	name: "x",
	size: 24,
	node: [["path", {
		d: "M18 6 6 18",
		key: "1bl5f8"
	}], ["path", {
		d: "m6 6 12 12",
		key: "d8bk6v"
	}]]
};
Ce.node;
var we = j(Ce);
// src/components/blocks/shared.tsx
function J(e) {
	if (!e || /[\u0000-\u0020\u007f\\]/.test(e)) return null;
	if (e.startsWith("/") && !e.startsWith("//")) return e;
	try {
		let t = new URL(e);
		return (t.protocol === "https:" || t.protocol === "http:") && !t.username && !t.password ? t.href : null;
	} catch {
		return null;
	}
}
function Y(e) {
	return typeof e == "number" && Number.isFinite(e) && e >= 0 ? `${new Intl.NumberFormat("vi-VN").format(e)}đ` : "Chưa có giá";
}
function X({ children: e }) {
	return /* @__PURE__ */ _("p", {
		className: "block-error",
		role: "alert",
		children: [/* @__PURE__ */ g(pe, {
			size: 17,
			"aria-hidden": "true"
		}), /* @__PURE__ */ g("span", { children: e })]
	});
}
function Z({ title: e, open: t, onClose: n, children: r, testId: i }) {
	let a = u(), o = f(null);
	return l(() => {
		let e = o.current;
		if (!e || !t) return;
		let n = document.activeElement instanceof HTMLElement ? document.activeElement : null;
		return e.showModal(), () => {
			e.close(), n?.isConnected && !n.closest("[hidden]") && n.focus({ preventScroll: !0 });
		};
	}, [t]), /* @__PURE__ */ _("dialog", {
		className: "block-dialog",
		ref: o,
		"aria-labelledby": a,
		"data-testid": i,
		onCancel: (e) => {
			e.preventDefault(), n();
		},
		onKeyDown: (e) => {
			(e.key === "Escape" || e.key === "Tab") && e.stopPropagation();
		},
		children: [/* @__PURE__ */ _("div", {
			className: "block-dialog-header",
			children: [/* @__PURE__ */ g("h3", {
				id: a,
				children: e
			}), /* @__PURE__ */ g("button", {
				type: "button",
				className: "icon-button",
				"aria-label": `Đóng ${e.toLocaleLowerCase("vi")}`,
				onClick: n,
				children: /* @__PURE__ */ g(we, {
					size: 20,
					"aria-hidden": "true"
				})
			})]
		}), /* @__PURE__ */ g("div", {
			className: "block-dialog-body",
			children: r
		})]
	});
}
// src/components/blocks/HandoffButton.tsx
function Te({ label: e, services: t }) {
	let n = c(b), [r, i] = p(!1), [a, o] = p(!1), [s, u] = p(!1), [d, m] = p(null), v = f(!1), y = f(null), x = f(`handoff-${crypto.randomUUID()}`);
	l(() => () => y.current?.abort(), []);
	let S = t?.contacts?.hotline?.trim(), C = S?.replace(/[ ()-]/g, ""), w = S && /^\+?[\d ()-]{7,24}$/.test(S) && /^\+?\d{7,15}$/.test(C ?? "") ? `tel:${C}` : null, T = J(t?.contacts?.zaloUrl);
	async function E() {
		if (v.current || d || !t?.requestHandoff) return;
		v.current = !0;
		let e = new AbortController();
		y.current = e, o(!0), u(!1);
		try {
			let n = await t.requestHandoff({
				signal: e.signal,
				requestId: x.current
			});
			if (!n || !["accepted", "pending"].includes(n.status)) throw Error("INVALID_HANDOFF");
			e.signal.aborted || m(n);
		} catch {
			e.signal.aborted || u(!0);
		} finally {
			v.current = !1, e.signal.aborted || o(!1);
		}
	}
	return /* @__PURE__ */ _("section", {
		className: "chat-block block-handoff",
		"data-component": "handoff_button",
		"data-block-type": "handoff_button",
		children: [/* @__PURE__ */ _("button", {
			type: "button",
			className: "block-button block-button-primary",
			onClick: () => i(!0),
			children: [/* @__PURE__ */ g(ge, {
				size: 19,
				"aria-hidden": "true"
			}), e || "Liên hệ nhân viên"]
		}), /* @__PURE__ */ _(Z, {
			title: "Liên hệ nhân viên",
			open: r,
			onClose: () => i(!1),
			testId: "handoff-modal",
			children: [
				n && /* @__PURE__ */ g("p", {
					className: "block-sample",
					children: "Mẫu mô phỏng, chưa kết nối nhân viên thật."
				}),
				/* @__PURE__ */ g("p", {
					className: "block-secondary",
					children: "Bạn có thể liên hệ qua kênh chính thức khi shop bổ sung thông tin."
				}),
				/* @__PURE__ */ _("div", {
					className: "handoff-channels",
					children: [w ? /* @__PURE__ */ _("a", {
						className: "block-button block-button-secondary",
						href: w,
						children: [
							/* @__PURE__ */ g(U, {
								size: 18,
								"aria-hidden": "true"
							}),
							"Hotline: ",
							S
						]
					}) : /* @__PURE__ */ _("p", {
						className: "handoff-channel-pending",
						children: [/* @__PURE__ */ g(U, {
							size: 18,
							"aria-hidden": "true"
						}), /* @__PURE__ */ g("span", { children: "Hotline: chờ shop bổ sung" })]
					}), T ? /* @__PURE__ */ _("a", {
						className: "block-button block-button-secondary",
						href: T,
						target: "_blank",
						rel: "noopener noreferrer",
						children: [
							/* @__PURE__ */ g(B, {
								size: 18,
								"aria-hidden": "true"
							}),
							"Mở Zalo của shop",
							/* @__PURE__ */ g("span", {
								className: "sr-only",
								children: " (mở thẻ mới)"
							})
						]
					}) : /* @__PURE__ */ _("p", {
						className: "handoff-channel-pending",
						children: [/* @__PURE__ */ g(B, {
							size: 18,
							"aria-hidden": "true"
						}), /* @__PURE__ */ g("span", { children: "Zalo OA: chờ shop bổ sung" })]
					})]
				}),
				d ? /* @__PURE__ */ _("p", {
					role: "status",
					className: "block-secondary",
					children: [n ? "Mô phỏng: " : "", d.status === "accepted" ? "yêu cầu hỗ trợ đã được tiếp nhận. Vui lòng chờ nhân viên phản hồi." : "yêu cầu đang chờ xử lý; chưa có xác nhận từ nhân viên."]
				}) : t?.requestHandoff ? /* @__PURE__ */ _(h, { children: [
					s && /* @__PURE__ */ g(X, { children: "Chưa gửi được yêu cầu hỗ trợ. Bạn có thể thử lại." }),
					/* @__PURE__ */ g("button", {
						type: "button",
						className: "block-button block-button-primary",
						onClick: () => void E(),
						disabled: a,
						children: a ? "Đang gửi yêu cầu…" : s ? "Thử gửi yêu cầu lại" : n ? "Thử chuyển nhân viên (mô phỏng)" : "Yêu cầu nhân viên hỗ trợ"
					}),
					a && /* @__PURE__ */ g("p", {
						className: "block-secondary",
						role: "status",
						children: "Đang chờ tiếp nhận yêu cầu…"
					})
				] }) : /* @__PURE__ */ g("p", {
					className: "block-secondary",
					children: "Chưa cấu hình chuyển phiên chat sang nhân viên."
				})
			]
		})]
	});
}
// src/lib/measurements.ts
var Ee = {
	height: [130, 200],
	weight: [30, 150],
	chest: [60, 150],
	waist: [45, 150],
	hip: [60, 160]
}, De = {
	height: "Chiều cao",
	weight: "Cân nặng",
	chest: "Vòng ngực",
	waist: "Vòng eo",
	hip: "Vòng mông"
};
function Oe(e) {
	let t = {};
	e.product_code?.trim() ? /^[A-Za-z]{1,3}\d{2,4}$/.test(e.product_code.trim()) || (t.product_code = "Mã cần đúng định dạng hiện được hỗ trợ, ví dụ D01.") : t.product_code = "Vui lòng nhập mã sản phẩm cần tư vấn.";
	for (let n of [
		"height",
		"weight",
		"chest",
		"waist",
		"hip"
	]) {
		let r = e[n];
		if (r === void 0) {
			(n === "height" || n === "weight") && (t[n] = `Vui lòng nhập ${De[n].toLowerCase()}.`);
			continue;
		}
		let [i, a] = Ee[n];
		(!Number.isFinite(r) || r < i || r > a || !Number.isInteger(r)) && (t[n] = `${De[n]} cần là số nguyên từ ${i} đến ${a} ${n === "weight" ? "kg" : "cm"}.`);
	}
	return e.chest === void 0 && e.waist === void 0 && e.hip === void 0 && (t.body_measurement = "Vui lòng nhập ít nhất một số đo vòng ngực, vòng eo hoặc vòng mông."), t;
}
function ke(e) {
	let t = [`Tư vấn size mẫu ${e.product_code?.trim().toUpperCase() ?? ""}`];
	return e.height !== void 0 && t.push(`cao ${e.height} cm`), e.weight !== void 0 && t.push(`nặng ${e.weight} kg`), e.chest !== void 0 && t.push(`vòng ngực ${e.chest} cm`), e.waist !== void 0 && t.push(`vòng eo ${e.waist} cm`), e.hip !== void 0 && t.push(`vòng mông ${e.hip} cm`), `${t.join(", ")}.`;
}
// src/components/blocks/MeasurementForm.tsx
var Ae = [
	{
		key: "height",
		label: "Chiều cao",
		unit: "cm",
		min: 130,
		max: 200
	},
	{
		key: "weight",
		label: "Cân nặng",
		unit: "kg",
		min: 30,
		max: 150
	},
	{
		key: "chest",
		label: "Vòng ngực",
		unit: "cm",
		min: 60,
		max: 150
	},
	{
		key: "waist",
		label: "Vòng eo",
		unit: "cm",
		min: 45,
		max: 150
	},
	{
		key: "hip",
		label: "Vòng mông",
		unit: "cm",
		min: 60,
		max: 160
	}
], je = {
	product_code: "mã sản phẩm",
	height: "chiều cao",
	weight: "cân nặng",
	chest: "vòng ngực",
	waist: "vòng eo",
	hip: "vòng mông",
	body_measurement: "ít nhất một số đo ngực, eo hoặc mông"
};
function Me(e) {
	return {
		product_code: e.product_code ?? "",
		height: e.height?.toString() ?? "",
		weight: e.weight?.toString() ?? "",
		chest: e.chest?.toString() ?? "",
		waist: e.waist?.toString() ?? "",
		hip: e.hip?.toString() ?? ""
	};
}
function Ne({ data: e, disabled: t, onSend: n }) {
	let r = u(), i = f(null), [a, o] = p(() => Me(e.prefill)), [s, c] = p({}), [l, d] = p(!1);
	function m(e) {
		if (e.preventDefault(), t || l) return;
		let r = { product_code: a.product_code.trim().toUpperCase() };
		for (let { key: e } of Ae) a[e].trim() && (r[e] = Number(a[e].replace(",", ".")));
		let o = Oe(r);
		if (c(o), Object.keys(o).length) {
			let e = Object.keys(o)[0] === "body_measurement" ? "chest" : Object.keys(o)[0];
			i.current?.querySelector(`[name="${e}"]`)?.focus();
		} else n(ke(r)) && d(!0);
	}
	return l ? /* @__PURE__ */ _("section", {
		className: "chat-block block-submitted",
		"data-component": "measurement_form",
		"data-block-type": "measurement_form",
		children: [/* @__PURE__ */ g(se, {
			size: 18,
			"aria-hidden": "true"
		}), /* @__PURE__ */ g("p", { children: "Đã gửi số đo trong hội thoại." })]
	}) : /* @__PURE__ */ _("form", {
		className: "chat-block block-measurements",
		ref: i,
		onSubmit: m,
		noValidate: !0,
		"aria-labelledby": `${r}-title`,
		"data-component": "measurement_form",
		"data-block-type": "measurement_form",
		"data-testid": "measurement-form",
		children: [
			/* @__PURE__ */ _("h4", {
				className: "block-heading",
				id: `${r}-title`,
				children: [/* @__PURE__ */ g(K, {
					size: 18,
					"aria-hidden": "true"
				}), "Bổ sung số đo"]
			}),
			/* @__PURE__ */ g("p", {
				className: "block-secondary",
				id: `${r}-hint`,
				children: "Cần mã sản phẩm, chiều cao, cân nặng và ít nhất một số đo ngực, eo hoặc mông."
			}),
			e.missing_fields.length > 0 && /* @__PURE__ */ _("p", {
				className: "block-secondary",
				children: [
					"Còn thiếu: ",
					e.missing_fields.map((e) => je[e] ?? e).join(", "),
					"."
				]
			}),
			e.invalid_fields.length > 0 && /* @__PURE__ */ _("p", {
				className: "block-secondary",
				children: [
					"Vui lòng kiểm tra lại: ",
					e.invalid_fields.map((e) => je[e] ?? e).join(", "),
					"."
				]
			}),
			/* @__PURE__ */ _("div", {
				className: "measurement-grid",
				children: [/* @__PURE__ */ _("div", {
					className: "measurement-field measurement-product",
					children: [
						/* @__PURE__ */ _("label", {
							htmlFor: `${r}-product`,
							children: ["Mã sản phẩm ", /* @__PURE__ */ g("span", {
								"aria-hidden": "true",
								children: "*"
							})]
						}),
						/* @__PURE__ */ g("input", {
							id: `${r}-product`,
							name: "product_code",
							value: a.product_code,
							maxLength: 64,
							autoComplete: "off",
							placeholder: "Ví dụ: D01",
							disabled: t,
							required: !0,
							"aria-invalid": !!s.product_code,
							"aria-describedby": s.product_code ? `${r}-product-error` : `${r}-hint`,
							onChange: (e) => o((t) => ({
								...t,
								product_code: e.target.value
							}))
						}),
						s.product_code && /* @__PURE__ */ g("p", {
							className: "measurement-error",
							id: `${r}-product-error`,
							children: s.product_code
						})
					]
				}), Ae.map(({ key: e, label: n, unit: i, min: c, max: l }) => /* @__PURE__ */ _("div", {
					className: "measurement-field",
					children: [
						/* @__PURE__ */ _("label", {
							htmlFor: `${r}-${e}`,
							children: [
								n,
								" (",
								i,
								")",
								(e === "height" || e === "weight") && /* @__PURE__ */ g("span", {
									"aria-hidden": "true",
									children: " *"
								})
							]
						}),
						/* @__PURE__ */ g("input", {
							id: `${r}-${e}`,
							name: e,
							type: "text",
							inputMode: "decimal",
							value: a[e],
							maxLength: 7,
							placeholder: `${c}–${l}`,
							disabled: t,
							required: e === "height" || e === "weight",
							"aria-invalid": !!(s[e] || e === "chest" && s.body_measurement),
							"aria-describedby": [s[e] ? `${r}-${e}-error` : `${r}-hint`, s.body_measurement && [
								"chest",
								"waist",
								"hip"
							].includes(e) ? `${r}-body-error` : ""].filter(Boolean).join(" "),
							onChange: (t) => o((n) => ({
								...n,
								[e]: t.target.value
							}))
						}),
						s[e] && /* @__PURE__ */ g("p", {
							className: "measurement-error",
							id: `${r}-${e}-error`,
							children: s[e]
						})
					]
				}, e))]
			}),
			s.body_measurement && /* @__PURE__ */ g("p", {
				className: "measurement-error",
				id: `${r}-body-error`,
				role: "alert",
				children: s.body_measurement
			}),
			Object.keys(s).length > 0 && /* @__PURE__ */ g("span", {
				className: "sr-only",
				role: "alert",
				children: "Số đo chưa hợp lệ. Vui lòng kiểm tra các trường được đánh dấu."
			}),
			/* @__PURE__ */ g("button", {
				type: "submit",
				className: "block-button block-button-primary",
				disabled: t,
				children: "Gửi số đo"
			})
		]
	});
}
// src/components/blocks/OrderActionSession.tsx
var Pe = i(null);
function Fe({ children: e }) {
	let t = f(/* @__PURE__ */ new Map()), n = f(/* @__PURE__ */ new Map()), r = f(!0), [i, a] = p(/* @__PURE__ */ new Map());
	l(() => (r.current = !0, () => {
		r.current = !1, n.current.forEach((e) => e.abort());
	}), []);
	let o = s((e, n) => {
		t.current.set(e, n), r.current && a(new Map(t.current));
	}, []), c = s((e, r) => {
		let i = e.order_id;
		if (!i || e.status !== "DRAFT" || !e.expires_at || Date.parse(e.expires_at) <= Date.now() || !Number.isFinite(Date.parse(e.expires_at))) return;
		let a = t.current.get(i);
		if (a?.state === "pending" || a?.state === "confirmed") return;
		let s = a?.requestId ?? `confirm-${crypto.randomUUID()}`, c = new AbortController();
		n.current.set(i, c), o(i, {
			state: "pending",
			requestId: s
		}), (async () => {
			try {
				let t = await r(e, {
					signal: c.signal,
					requestId: s
				});
				if (t?.status !== "confirmed" || t.orderId !== i) throw Error("INVALID_CONFIRMATION");
				c.signal.aborted || o(i, {
					state: "confirmed",
					requestId: s
				});
			} catch {
				c.signal.aborted || o(i, {
					state: "failed",
					requestId: s
				});
			} finally {
				n.current.delete(i);
			}
		})();
	}, [o]);
	return /* @__PURE__ */ g(Pe.Provider, {
		value: {
			entries: i,
			confirm: c
		},
		children: e
	});
}
function Ie(e) {
	let t = c(Pe);
	return {
		state: (e ? t?.entries.get(e)?.state : void 0) ?? "idle",
		available: !!t,
		confirm: t?.confirm
	};
}
// src/components/blocks/OrderConfirmation.tsx
function Q(e) {
	return e !== null && Number.isSafeInteger(e) && e >= 0;
}
function Le({ data: e, services: t }) {
	let n = c(b), [r, i] = p(Date.now), a = Ie(e.order_id), o = a.state, s = e.expires_at ? Date.parse(e.expires_at) : NaN, u = Number.isFinite(s), d = u ? Math.max(0, Math.ceil((s - r) / 1e3)) : 0;
	l(() => {
		if (!Number.isFinite(s) || s <= Date.now() || o === "confirmed") return;
		let e = window.setInterval(() => i(Date.now()), 1e3);
		return () => window.clearInterval(e);
	}, [s, o]);
	let f = !!(e.order_id?.trim() && e.product_code?.trim() && e.color?.trim() && e.size?.trim() && Number.isSafeInteger(e.quantity) && e.quantity >= 1 && Q(e.subtotal) && Q(e.shipping_fee) && Q(e.total) && e.subtotal + e.shipping_fee === e.total), m = null;
	e.status === "DRAFT" ? f ? u ? d === 0 ? m = "Đã hết thời gian giữ hàng. Vui lòng yêu cầu kiểm tra lại sản phẩm." : t?.confirmOrder && a.available || (m = "Chưa cấu hình kết nối xác nhận đơn. Nhóm Web sẽ bổ sung sau.") : m = "Chưa có mốc hết hạn giữ hàng từ hệ thống. Chưa thể xác nhận đơn." : m = "Thông tin đơn hoặc chi phí chưa đầy đủ. Vui lòng bổ sung trước khi xác nhận." : m = "Đơn nháp chưa ở trạng thái có thể xác nhận.";
	function v() {
		o === "pending" || o === "confirmed" || m || !t?.confirmOrder || s <= Date.now() || a.confirm?.(e, t.confirmOrder);
	}
	return /* @__PURE__ */ _("section", {
		className: "chat-block block-order",
		"aria-label": "Tóm tắt đơn nháp",
		"data-component": "order_confirmation",
		"data-block-type": "order_confirmation",
		children: [
			/* @__PURE__ */ _("h4", {
				className: "block-heading",
				children: [/* @__PURE__ */ g(ve, {
					size: 18,
					"aria-hidden": "true"
				}), "Tóm tắt đơn nháp"]
			}),
			n && /* @__PURE__ */ g("p", {
				className: "block-sample",
				children: "Mô phỏng đơn và giữ hàng; không tạo đơn thật."
			}),
			/* @__PURE__ */ g("p", {
				className: "order-name",
				children: e.product_name || e.product_code
			}),
			/* @__PURE__ */ _("dl", {
				className: "order-details",
				children: [
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Mã SP" }), /* @__PURE__ */ g("dd", { children: e.product_code || "Chưa có" })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Màu / Size" }), /* @__PURE__ */ _("dd", { children: [
						e.color || "Chưa có",
						" / ",
						e.size || "Chưa có"
					] })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Số lượng" }), /* @__PURE__ */ g("dd", { children: Number.isSafeInteger(e.quantity) && e.quantity > 0 ? e.quantity : "Chưa có" })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Tiền hàng" }), /* @__PURE__ */ g("dd", { children: Y(e.subtotal) })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Phí vận chuyển" }), /* @__PURE__ */ g("dd", { children: e.shipping_fee === null ? "Chưa có phí" : Y(e.shipping_fee) })] }),
					/* @__PURE__ */ _("div", {
						className: "order-total",
						children: [/* @__PURE__ */ g("dt", { children: "Tổng thanh toán" }), /* @__PURE__ */ g("dd", { children: Y(e.total) })]
					})
				]
			}),
			o !== "confirmed" && u && d > 0 && /* @__PURE__ */ _("p", {
				className: "order-timer",
				"aria-live": "off",
				children: [
					/* @__PURE__ */ g(me, {
						size: 17,
						"aria-hidden": "true"
					}),
					n ? "Giữ hàng mô phỏng" : "Thời gian giữ hàng còn lại",
					": ",
					/* @__PURE__ */ g("strong", { children: `${Math.floor(d / 60).toString().padStart(2, "0")}:${(d % 60).toString().padStart(2, "0")}` })
				]
			}),
			!u && e.hold_minutes !== null && /* @__PURE__ */ _("p", {
				className: "block-secondary",
				children: [
					"Phản hồi đề cập giữ hàng ",
					e.hold_minutes,
					" phút; chưa có thời điểm hết hạn được xác nhận."
				]
			}),
			o === "confirmed" ? /* @__PURE__ */ _("p", {
				className: "block-success",
				role: "status",
				children: [/* @__PURE__ */ g(de, {
					size: 18,
					"aria-hidden": "true"
				}), n ? "Đã xác nhận đơn mô phỏng." : "Đã nhận xác nhận đơn từ hệ thống."]
			}) : /* @__PURE__ */ _(h, { children: [
				m && /* @__PURE__ */ g("p", {
					className: "block-secondary",
					role: u && d === 0 ? "status" : void 0,
					children: m
				}),
				o === "failed" && /* @__PURE__ */ g(X, { children: "Chưa xác nhận được đơn. Thông tin đơn được giữ nguyên để thử lại." }),
				/* @__PURE__ */ g("button", {
					type: "button",
					className: "block-button block-button-primary order-confirm-button",
					"data-testid": "order-confirm",
					disabled: !!m || o === "pending",
					onClick: () => void v(),
					children: o === "pending" ? "Đang xác nhận…" : o === "failed" ? "Thử xác nhận lại" : "XÁC NHẬN ĐẶT HÀNG"
				}),
				o === "pending" && /* @__PURE__ */ _("p", {
					role: "status",
					className: "block-secondary",
					children: [
						"Đang chờ kết quả xác nhận",
						n ? " mô phỏng" : "",
						"…"
					]
				})
			] })
		]
	});
}
// src/components/blocks/QuotationCard.tsx
function Re({ data: e, disabled: t, onSend: n }) {
	return /* @__PURE__ */ _("section", {
		className: "chat-block block-quotation",
		"aria-label": "Báo giá chờ xác nhận",
		"data-component": "quotation_card",
		"data-block-type": "quotation_card",
		children: [
			/* @__PURE__ */ _("h4", {
				className: "block-heading",
				children: [/* @__PURE__ */ g(ye, {
					size: 18,
					"aria-hidden": "true"
				}), "Báo giá chờ xác nhận"]
			}),
			e.is_sample_data && /* @__PURE__ */ g("p", {
				className: "block-sample",
				children: "Báo giá dùng dữ liệu mẫu, chưa phải giá bán chính thức."
			}),
			/* @__PURE__ */ _("p", {
				className: "order-name",
				children: [
					e.product_name,
					" (",
					e.product_code,
					")"
				]
			}),
			/* @__PURE__ */ _("dl", {
				className: "order-details",
				children: [
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Mã biến thể" }), /* @__PURE__ */ g("dd", { children: e.sku })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Màu / Size" }), /* @__PURE__ */ _("dd", { children: [
						e.color || "Không phân màu",
						" / ",
						e.size
					] })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Số lượng" }), /* @__PURE__ */ g("dd", { children: e.quantity })] }),
					/* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("dt", { children: "Đơn giá" }), /* @__PURE__ */ g("dd", { children: Y(e.unit_price) })] }),
					/* @__PURE__ */ _("div", {
						className: "order-total",
						children: [/* @__PURE__ */ g("dt", { children: "Tổng tiền hàng" }), /* @__PURE__ */ g("dd", { children: Y(e.total_price) })]
					})
				]
			}),
			e.in_stock === null && /* @__PURE__ */ g("p", {
				className: "block-secondary",
				children: "Tồn kho mẫu chưa được xác nhận."
			}),
			e.in_stock === !1 && /* @__PURE__ */ g("p", {
				className: "block-error",
				children: "Biến thể này đang hết hàng."
			}),
			/* @__PURE__ */ _("p", {
				className: "block-secondary",
				children: [
					"Mã báo giá: ",
					e.quote_id,
					" · Phiên bản ",
					e.quote_version
				]
			}),
			/* @__PURE__ */ _("button", {
				type: "button",
				className: "block-button block-button-primary quotation-confirm-button",
				disabled: t || !e.requires_confirmation || e.in_stock === !1,
				onClick: () => n(e.confirmation_message),
				children: [/* @__PURE__ */ g(de, {
					size: 17,
					"aria-hidden": "true"
				}), "XÁC NHẬN BÁO GIÁ NÀY"]
			})
		]
	});
}
// src/components/blocks/PolicySource.tsx
function ze({ data: e }) {
	let t = J(e.source);
	return /* @__PURE__ */ _("section", {
		className: "chat-block block-policy",
		"aria-label": e.title,
		"data-component": "policy_source",
		"data-block-type": "policy_source",
		children: [
			/* @__PURE__ */ _("h4", {
				className: "block-heading",
				children: [/* @__PURE__ */ g(he, {
					size: 18,
					"aria-hidden": "true"
				}), e.title]
			}),
			e.content && /* @__PURE__ */ g("blockquote", { children: e.content }),
			t ? /* @__PURE__ */ _("a", {
				className: "block-source",
				href: t,
				target: "_blank",
				rel: "noopener noreferrer",
				children: [
					"Xem nguồn chính sách ",
					/* @__PURE__ */ g(F, {
						size: 16,
						"aria-hidden": "true"
					}),
					/* @__PURE__ */ g("span", {
						className: "sr-only",
						children: " (mở thẻ mới)"
					})
				]
			}) : /* @__PURE__ */ g("p", {
				className: "block-secondary",
				children: "Chưa có đường dẫn nguồn chính sách."
			})
		]
	});
}
// src/components/blocks/ProductCardBlock.tsx
function Be({ product: e, onViewProduct: t }) {
	let [n, r] = p(null), i = !!(e.imageUrl && n !== e.imageUrl);
	return /* @__PURE__ */ _("article", {
		className: "block-product",
		"aria-label": e.name,
		"data-component": "product_card",
		"data-block-type": "product_card",
		children: [i ? /* @__PURE__ */ g("img", {
			className: "block-product-image",
			src: e.imageUrl,
			alt: e.imageAlt || e.name,
			loading: "lazy",
			onError: () => r(e.imageUrl)
		}) : /* @__PURE__ */ _("div", {
			className: "block-product-image block-image-fallback",
			role: "img",
			"aria-label": `Chưa có ảnh ${e.name}`,
			children: [/* @__PURE__ */ g(_e, {
				size: 24,
				"aria-hidden": "true"
			}), /* @__PURE__ */ g("span", { children: "Chưa có ảnh" })]
		}), /* @__PURE__ */ _("div", {
			className: "block-product-info",
			children: [
				/* @__PURE__ */ g("h4", { children: e.name }),
				e.code && /* @__PURE__ */ _("p", {
					className: "block-secondary",
					children: ["Mã SP: ", e.code]
				}),
				/* @__PURE__ */ g("p", {
					className: "block-price",
					children: Y(e.price)
				}),
				e.description && /* @__PURE__ */ g("p", {
					className: "block-secondary",
					children: e.description
				}),
				typeof e.inStock == "boolean" && /* @__PURE__ */ g("p", {
					className: "block-stock",
					children: e.inStock ? "Còn hàng" : "Hết hàng"
				}),
				!!e.colors?.length && /* @__PURE__ */ _("p", {
					className: "block-secondary",
					children: ["Màu: ", e.colors.join(", ")]
				}),
				!!e.sizes?.length && /* @__PURE__ */ _("p", {
					className: "block-secondary",
					children: ["Size: ", e.sizes.join(", ")]
				}),
				/* @__PURE__ */ _("button", {
					type: "button",
					className: "block-button block-button-secondary",
					onClick: () => t(e),
					children: ["Xem sản phẩm ", /* @__PURE__ */ g(re, {
						size: 16,
						"aria-hidden": "true"
					})]
				})
			]
		})]
	});
}
// src/components/blocks/SizeResult.tsx
var Ve = [
	["size", "Size"],
	["height", "Cao (cm)"],
	["weight", "Nặng (kg)"],
	["chest", "Ngực (cm)"],
	["waist", "Eo (cm)"],
	["hip", "Mông (cm)"]
];
function He(e) {
	return !!(e && typeof e.title == "string" && Array.isArray(e.rows) && e.rows.length > 0 && e.rows.every((e) => e && typeof e.size == "string" && Ve.every(([t]) => e[t] === void 0 || typeof e[t] == "string")));
}
function Ue({ data: e, services: t }) {
	let n = c(b), [r, i] = p(!1), [a, o] = p(e.chart && He(e.chart) ? e.chart : null), [s, u] = p(!1), [d, m] = p(!1), v = f(!1), y = f(null);
	l(() => () => y.current?.abort(), []);
	async function x() {
		if (!t?.loadSizeChart || v.current) return;
		v.current = !0;
		let n = new AbortController();
		y.current?.abort(), y.current = n, u(!0), m(!1);
		try {
			let r = await t.loadSizeChart(e.product_code, { signal: n.signal });
			if (!He(r)) throw Error("INVALID_CHART");
			n.signal.aborted || o(r);
		} catch {
			n.signal.aborted || m(!0);
		} finally {
			v.current = !1, n.signal.aborted || u(!1);
		}
	}
	function S() {
		i(!0), a || x();
	}
	let C = Ve.filter(([e]) => e === "size" || a?.rows.some((t) => t[e])), w = J(a?.sourceUrl);
	return /* @__PURE__ */ _("section", {
		className: "chat-block block-size",
		"aria-label": "Kết quả tư vấn size",
		"data-component": "size_result",
		"data-block-type": "size_result",
		children: [
			/* @__PURE__ */ _("h4", {
				className: "block-heading",
				children: [
					/* @__PURE__ */ g(K, {
						size: 18,
						"aria-hidden": "true"
					}),
					"Size cho mẫu ",
					e.product_code
				]
			}),
			/* @__PURE__ */ g("p", {
				className: "size-recommendation",
				children: e.recommended_size ? /* @__PURE__ */ _(h, { children: ["Size đề xuất: ", /* @__PURE__ */ g("strong", { children: e.recommended_size })] }) : "Chưa có size đề xuất."
			}),
			e.rule_applied && /* @__PURE__ */ _("p", {
				className: "block-secondary",
				children: ["Quy tắc áp dụng: ", e.rule_applied]
			}),
			typeof e.in_stock == "boolean" && /* @__PURE__ */ g("p", {
				className: "block-secondary",
				children: e.in_stock ? "Size này còn hàng theo dữ liệu phản hồi." : "Size này hiện hết hàng theo dữ liệu phản hồi."
			}),
			e.show_size_chart && /* @__PURE__ */ g("button", {
				type: "button",
				className: "block-button block-button-secondary",
				onClick: S,
				children: "Mở bảng số đo chuẩn"
			}),
			/* @__PURE__ */ _(Z, {
				title: "Bảng số đo chuẩn",
				open: r,
				onClose: () => i(!1),
				testId: "size-chart",
				children: [
					n && /* @__PURE__ */ g("p", {
						className: "block-sample",
						children: "Bảng size mô phỏng, chờ shop xác nhận."
					}),
					s && /* @__PURE__ */ g("p", {
						role: "status",
						className: "block-secondary",
						children: "Đang tải bảng số đo…"
					}),
					d && /* @__PURE__ */ _(h, { children: [/* @__PURE__ */ g(X, { children: "Chưa tải được bảng số đo. Bạn có thể thử lại." }), /* @__PURE__ */ g("button", {
						type: "button",
						className: "block-button block-button-secondary",
						onClick: () => void x(),
						disabled: s,
						children: "Thử tải lại"
					})] }),
					a && /* @__PURE__ */ _(h, { children: [
						/* @__PURE__ */ g("p", {
							className: "chart-title",
							children: a.title
						}),
						/* @__PURE__ */ g("div", {
							className: "chart-scroll",
							role: "region",
							"aria-label": "Bảng số đo, có thể cuộn ngang",
							tabIndex: 0,
							children: /* @__PURE__ */ _("table", { children: [
								/* @__PURE__ */ g("caption", {
									className: "sr-only",
									children: a.title
								}),
								/* @__PURE__ */ g("thead", { children: /* @__PURE__ */ g("tr", { children: C.map(([e, t]) => /* @__PURE__ */ g("th", {
									scope: "col",
									children: t
								}, e)) }) }),
								/* @__PURE__ */ g("tbody", { children: a.rows.map((e, t) => /* @__PURE__ */ g("tr", { children: C.map(([t]) => t === "size" ? /* @__PURE__ */ g("th", {
									scope: "row",
									children: e[t]
								}, t) : /* @__PURE__ */ g("td", { children: e[t] || "—" }, t)) }, `${e.size}-${t}`)) })
							] })
						}),
						w && /* @__PURE__ */ _("a", {
							className: "block-source",
							href: w,
							target: "_blank",
							rel: "noopener noreferrer",
							children: [
								"Nguồn bảng số đo ",
								/* @__PURE__ */ g(F, {
									size: 16,
									"aria-hidden": "true"
								}),
								/* @__PURE__ */ g("span", {
									className: "sr-only",
									children: " (mở thẻ mới)"
								})
							]
						})
					] }),
					!s && !d && !a && /* @__PURE__ */ _("p", {
						className: "block-secondary",
						children: [
							"Chưa có bảng số đo được xác nhận cho mẫu ",
							e.product_code,
							". Nhóm Web sẽ bổ sung nguồn dữ liệu."
						]
					})
				]
			})
		]
	});
}
// src/components/blocks/QuickReplies.tsx
function We({ options: e, disabled: t, onSend: n }) {
	let r = Array.from(new Set(e.map((e) => e.trim()).filter(Boolean)));
	return r.length ? /* @__PURE__ */ g("nav", {
		className: "block-quick-replies",
		"aria-label": "Câu trả lời nhanh",
		"data-component": "quick_replies",
		"data-block-type": "quick_replies",
		children: r.map((e) => /* @__PURE__ */ g("button", {
			type: "button",
			disabled: t,
			onClick: () => n(e),
			children: e
		}, e))
	}) : null;
}
// src/components/blocks/index.tsx
function Ge({ blocks: e, disabled: t, onSend: n, onViewProduct: r, services: i }) {
	return /* @__PURE__ */ g("div", {
		className: "chat-dynamic-blocks",
		children: e.map((e, a) => {
			let o = e.type === "order_confirmation" ? e.data.order_id : e.type === "quotation_card" ? e.data.quote_id : "", s = `${a}-${e.type}-${o}`;
			switch (e.type) {
				case "product_card": return /* @__PURE__ */ g(Be, {
					product: e.data,
					onViewProduct: r
				}, s);
				case "measurement_form": return /* @__PURE__ */ g(Ne, {
					data: e.data,
					disabled: t,
					onSend: n
				}, s);
				case "size_result": return /* @__PURE__ */ g(Ue, {
					data: e.data,
					services: i
				}, s);
				case "quotation_card": return /* @__PURE__ */ g(Re, {
					data: e.data,
					disabled: t,
					onSend: n
				}, s);
				case "order_confirmation": return /* @__PURE__ */ g(Le, {
					data: e.data,
					services: i
				}, s);
				case "policy_source": return /* @__PURE__ */ g(ze, { data: e.data }, s);
				case "handoff_button": return /* @__PURE__ */ g(Te, {
					label: e.data.label,
					services: i
				}, s);
				case "quick_replies": return null;
			}
		})
	});
}
// src/components/SalesAssistantWidget.tsx
function $({ name: e, size: t = 20 }) {
	let n = {
		chat: B,
		close: we,
		send: ae,
		shirt: be,
		check: se,
		alert: Se,
		down: le
	}[e];
	return /* @__PURE__ */ g(n, {
		size: t,
		strokeWidth: 1.65,
		"aria-hidden": "true"
	});
}
var Ke = (e) => e === null ? "Chưa có giá xác thực" : new Intl.NumberFormat("vi-VN", {
	style: "currency",
	currency: "VND",
	maximumFractionDigits: 0
}).format(e);
function qe({ product: e }) {
	let [t, n] = p(!1);
	return l(() => n(!1), [e.imageUrl]), e.imageUrl && !t ? /* @__PURE__ */ g("img", {
		className: "product-image",
		src: e.imageUrl,
		alt: e.imageAlt,
		width: "180",
		height: "225",
		loading: "lazy",
		onError: () => n(!0)
	}) : /* @__PURE__ */ _("div", {
		className: "product-image image-placeholder",
		role: "img",
		"aria-label": `${e.name} — chưa có hình ảnh`,
		children: [/* @__PURE__ */ g($, {
			name: "shirt",
			size: 28
		}), /* @__PURE__ */ g("span", { children: "Chưa có ảnh" })]
	});
}
function Je({ product: e, onViewProduct: t }) {
	let n = c(b);
	return /* @__PURE__ */ _("article", {
		className: "product-card",
		"aria-label": e.name,
		children: [/* @__PURE__ */ g(qe, { product: e }), /* @__PURE__ */ _("div", {
			className: "fh:min-w-0 fh:flex-1",
			children: [
				/* @__PURE__ */ g("h4", {
					className: "product-name",
					children: e.name
				}),
				/* @__PURE__ */ g("p", {
					className: "product-price",
					children: Ke(e.price)
				}),
				e.description && /* @__PURE__ */ g("p", {
					className: "product-description",
					children: e.description
				}),
				e.colors?.length || e.sizes?.length ? /* @__PURE__ */ _("p", {
					className: "product-attributes",
					children: [
						e.colors?.length ? `Màu: ${e.colors.join(", ")}` : "",
						e.colors?.length && e.sizes?.length ? " · " : "",
						e.sizes?.length ? `Size: ${e.sizes.join(", ")}` : ""
					]
				}) : null,
				typeof e.inStock == "boolean" && /* @__PURE__ */ g("p", {
					className: "product-attributes",
					children: e.inStock ? n ? "Còn hàng trong dữ liệu mô phỏng" : "Còn hàng" : n ? "Tạm hết hàng trong dữ liệu mô phỏng" : "Tạm hết hàng"
				}),
				/* @__PURE__ */ g("button", {
					className: "product-action",
					onClick: () => t(e),
					"aria-label": `Xem sản phẩm: ${e.name}`,
					children: "Xem sản phẩm"
				})
			]
		})]
	});
}
function Ye({ message: e, sending: t, onViewProduct: n, onRetryProducts: r }) {
	let i = c(b);
	return e.productResult === "empty" ? /* @__PURE__ */ _("div", {
		className: "result-notice",
		children: [/* @__PURE__ */ g($, { name: "shirt" }), /* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("strong", { children: "Chưa tìm thấy sản phẩm phù hợp" }), /* @__PURE__ */ g("p", { children: "Thử thay đổi kiểu dáng, màu sắc hoặc khoảng ngân sách nhé." })] })]
	}) : e.productResult === "error" ? /* @__PURE__ */ _("div", {
		className: "result-notice result-error",
		children: [/* @__PURE__ */ g($, { name: "alert" }), /* @__PURE__ */ _("div", { children: [
			/* @__PURE__ */ g("strong", { children: "Chưa tải được phần sản phẩm" }),
			/* @__PURE__ */ g("p", { children: "Phần tư vấn vẫn ở trên. Bạn có thể tải lại danh sách." }),
			/* @__PURE__ */ g("button", {
				className: "text-action",
				disabled: t,
				onClick: () => r(e),
				children: "Thử tải lại sản phẩm"
			})
		] })]
	}) : e.productResult === "found" ? /* @__PURE__ */ _("div", {
		className: "suggestion-list",
		"aria-label": "Sản phẩm được gợi ý",
		children: [/* @__PURE__ */ g("p", {
			className: "sample-label",
			children: i ? "Sản phẩm và giá minh họa" : "Sản phẩm được gợi ý"
		}), e.products?.map((e) => /* @__PURE__ */ g(Je, {
			product: e,
			onViewProduct: n
		}, e.id))]
	}) : null;
}
function Xe({ message: e, actions: t, onSend: n, ...r }) {
	let i = c(b);
	return /* @__PURE__ */ _("li", {
		className: `chat-message ${e.role}`,
		"data-role": e.role,
		"data-request-id": e.requestId,
		"data-message-id": e.id,
		children: [
			/* @__PURE__ */ g("p", {
				className: "message-author",
				children: e.role === "user" ? "Bạn" : "Trợ lý For Her"
			}),
			e.text && /* @__PURE__ */ g("div", {
				className: "message-text",
				children: e.text
			}),
			e.phase === "pending_backend" && /* @__PURE__ */ _("div", {
				className: "backend-wait",
				role: "status",
				children: [/* @__PURE__ */ _("span", {
					className: "backend-dots",
					"aria-hidden": "true",
					children: [
						/* @__PURE__ */ g("i", {}),
						/* @__PURE__ */ g("i", {}),
						/* @__PURE__ */ g("i", {})
					]
				}), "Đang đối chiếu dữ liệu…"]
			}),
			e.phase === "interrupted" && /* @__PURE__ */ g("p", {
				className: "fallback-notice",
				children: "Tra cứu bị gián đoạn. Bạn có thể thử lại bên dưới."
			}),
			e.role === "user" && e.delivery === "failed" && /* @__PURE__ */ g("span", {
				className: "delivery-label",
				children: "Chưa gửi thành công"
			}),
			e.role === "user" && e.delivery === "pending" && /* @__PURE__ */ g("span", {
				className: "delivery-label",
				children: "Đang gửi"
			}),
			e.role === "assistant" && /* @__PURE__ */ _(h, { children: [e.components?.length ? /* @__PURE__ */ g(Ge, {
				blocks: e.components,
				disabled: r.sending,
				onSend: n,
				onViewProduct: r.onViewProduct,
				services: t
			}) : /* @__PURE__ */ g(Ye, {
				message: e,
				...r
			}), e.status === "fallback" && /* @__PURE__ */ _("p", {
				className: "fallback-notice",
				children: ["Đang dùng câu trả lời dự phòng", i ? " · mô phỏng" : ""]
			})] })
		]
	});
}
var Ze = [
	"Gợi ý váy đi làm.",
	"Tìm sản phẩm trong ngân sách của tôi.",
	"Gợi ý cách phối đồ."
];
function Qe({ messages: e, sending: t, open: n, onChoose: r, onViewProduct: i, onRetryProducts: a, actions: o, onSend: s }) {
	let l = c(b), u = f(null), m = f(!0), [h, v] = p(!1), y = f(/* @__PURE__ */ new Map());
	return d(() => {
		let t = u.current;
		t && (n && m.current && e.length > 0 ? t.scrollTop = t.scrollHeight : e.some((e) => e.role === "assistant" && y.current.get(e.id) !== `${e.phase ?? "complete"}:${e.text}`) && v(!0), y.current = new Map(e.filter((e) => e.role === "assistant").map((e) => [e.id, `${e.phase ?? "complete"}:${e.text}`])));
	}, [
		e,
		t,
		n
	]), /* @__PURE__ */ _("div", {
		className: "transcript-shell",
		children: [/* @__PURE__ */ _("div", {
			className: "message-viewport",
			ref: u,
			tabIndex: 0,
			"aria-label": "Nội dung hội thoại",
			onScroll: () => {
				let e = u.current;
				e && (m.current = e.scrollHeight - e.scrollTop - e.clientHeight < 56, m.current && v(!1));
			},
			children: [
				!e.length && /* @__PURE__ */ _("div", {
					className: "welcome-state",
					children: [
						/* @__PURE__ */ g("div", {
							className: "welcome-mark",
							children: /* @__PURE__ */ g($, {
								name: "chat",
								size: 26
							})
						}),
						/* @__PURE__ */ _("h3", { children: [
							"Hôm nay, bạn muốn",
							/* @__PURE__ */ g("br", {}),
							"tìm điều gì?"
						] }),
						/* @__PURE__ */ g("p", { children: "Một chiếc váy đi làm hay một cách phối mới? Mình cùng bắt đầu từ nhu cầu của bạn." }),
						/* @__PURE__ */ g("div", {
							className: "quick-replies",
							"aria-label": "Câu hỏi gợi ý",
							children: Ze.map((e) => /* @__PURE__ */ g("button", {
								onClick: () => r(e),
								children: e
							}, e))
						}),
						l && /* @__PURE__ */ _("p", {
							className: "welcome-disclosure",
							children: [
								"Bản mẫu sử dụng dữ liệu giả lập.",
								/* @__PURE__ */ g("br", {}),
								"Không thực hiện đặt hàng hoặc thanh toán."
							]
						})
					]
				}),
				/* @__PURE__ */ g("ol", {
					className: "message-list",
					role: "log",
					"aria-label": "Tin nhắn",
					"aria-live": "off",
					children: e.map((e) => /* @__PURE__ */ g(Xe, {
						message: e,
						sending: t,
						onViewProduct: i,
						onRetryProducts: a,
						actions: o,
						onSend: s
					}, e.id))
				}),
				t && !e.some((e) => e.phase === "pending_backend") && /* @__PURE__ */ _("div", {
					className: "loading-row",
					"aria-hidden": "true",
					children: [/* @__PURE__ */ g("span", { className: "loading-pulse" }), /* @__PURE__ */ g("span", { children: "Đang xử lý câu hỏi…" })]
				})
			]
		}), h && /* @__PURE__ */ _("button", {
			className: "latest-button",
			onClick: () => {
				let e = u.current;
				e && (e.scrollTop = e.scrollHeight), m.current = !0, v(!1);
			},
			children: [/* @__PURE__ */ g($, {
				name: "down",
				size: 16
			}), "Xem phản hồi mới"]
		})]
	});
}
function $e({ error: e, sending: t, retryAvailable: n, onRetry: r }) {
	return e ? /* @__PURE__ */ _("div", {
		className: "chat-error",
		role: "alert",
		children: [/* @__PURE__ */ g($, { name: "alert" }), /* @__PURE__ */ _("div", { children: [/* @__PURE__ */ g("p", { children: e.message }), n ? /* @__PURE__ */ g("button", {
			className: "text-action",
			disabled: t,
			onClick: r,
			children: "Thử lại tin nhắn"
		}) : /* @__PURE__ */ g("p", {
			className: "error-hint",
			children: "Nội dung đã đổi hoặc chưa thể thử lại. Bạn có thể gửi câu hỏi mới."
		})] })]
	}) : null;
}
function et({ value: t, sending: n, onChange: r, onSubmit: i, inputRef: a }) {
	let o = u(), s = u(), c = u(), l = f(!1), p = Array.from(t).length, m = p > e;
	return d(() => {
		let e = a.current;
		e && (e.style.height = "auto", e.style.height = `${Math.min(e.scrollHeight, 120)}px`);
	}, [t, a]), /* @__PURE__ */ _("form", {
		className: "chat-composer",
		onSubmit: (e) => {
			e.preventDefault(), i();
		},
		children: [
			/* @__PURE__ */ g("label", {
				htmlFor: o,
				children: "Tin nhắn của bạn"
			}),
			/* @__PURE__ */ _("div", {
				className: `composer-field ${m ? "invalid" : ""}`,
				children: [/* @__PURE__ */ g("textarea", {
					id: o,
					ref: a,
					value: t,
					rows: 1,
					placeholder: "Bạn đang tìm gì hôm nay?",
					"aria-describedby": `${s} ${c}`,
					"aria-invalid": m || void 0,
					onChange: (e) => r(e.target.value),
					onKeyDown: (e) => {
						e.key !== "Enter" || e.shiftKey || e.nativeEvent.isComposing || l.current || e.keyCode === 229 || (e.preventDefault(), i());
					},
					onCompositionStart: () => {
						l.current = !0;
					},
					onCompositionEnd: () => {
						l.current = !1;
					}
				}), /* @__PURE__ */ g("button", {
					className: "send-button",
					type: "submit",
					disabled: n || !t.trim() || m,
					"aria-label": "Gửi tin nhắn",
					children: /* @__PURE__ */ g($, { name: "send" })
				})]
			}),
			/* @__PURE__ */ _("div", {
				className: "composer-help",
				children: [/* @__PURE__ */ g("p", {
					id: s,
					children: "Enter để gửi · Shift+Enter xuống dòng"
				}), /* @__PURE__ */ g("span", {
					"aria-label": `${p} trên ${e} ký tự`,
					children: p >= 1800 ? `${p}/2000` : ""
				})]
			}),
			/* @__PURE__ */ g("p", {
				id: c,
				className: "validation-copy",
				"aria-live": "polite",
				children: m ? "Tin nhắn vượt 2.000 ký tự. Bạn rút ngắn một chút nhé." : ""
			})
		]
	});
}
function tt({ adapter: e, actions: t, open: n, mobile: r, onOpenChange: i, onViewProduct: a, notice: o }) {
	let s = c(b), d = u(), m = u(), v = u(), x = y(e), S = f(null), C = f(null), w = f(null), T = f(null), [E, D] = p(0), O = f(/* @__PURE__ */ new Set()), k = [...x.messages].reverse().find((e) => e.role === "assistant" && e.phase !== "pending_backend" && e.phase !== "interrupted")?.components?.flatMap((e) => e.type === "quick_replies" ? e.data.options : []) ?? [];
	l(() => {
		let e = x.messages.filter((e) => e.role === "assistant" && e.phase !== "pending_backend" && e.phase !== "interrupted"), t = e.filter((e) => !O.current.has(e.id)).length;
		t && !n && D((e) => e + t), n && D(0), O.current = new Set(e.map((e) => e.id));
	}, [x.messages, n]), l(() => {
		if (!n) return;
		let e = requestAnimationFrame(() => (r ? w.current : C.current)?.focus({ preventScroll: !0 }));
		return () => cancelAnimationFrame(e);
	}, [n, r]), l(() => {
		if (!n || !r) return;
		let e = document.body.style.overflow;
		document.body.style.overflow = "hidden";
		let t = () => {
			let e = window.visualViewport;
			T.current?.style.setProperty("--visual-height", `${e?.height ?? innerHeight}px`), T.current?.style.setProperty("--visual-top", `${e?.offsetTop ?? 0}px`);
		};
		return t(), window.visualViewport?.addEventListener("resize", t), window.visualViewport?.addEventListener("scroll", t), () => {
			document.body.style.overflow = e, window.visualViewport?.removeEventListener("resize", t), window.visualViewport?.removeEventListener("scroll", t), T.current?.style.removeProperty("--visual-height"), T.current?.style.removeProperty("--visual-top");
		};
	}, [n, r]);
	let A = () => {
		i(!1), requestAnimationFrame(() => S.current?.focus({ preventScroll: !0 }));
	};
	return /* @__PURE__ */ _(h, { children: [
		/* @__PURE__ */ _("button", {
			className: `chat-launcher ${n && r ? "mobile-hidden" : ""}`,
			ref: S,
			"aria-label": n ? "Thu gọn trợ lý tư vấn" : "Mở trợ lý tư vấn",
			"aria-expanded": n,
			"aria-controls": d,
			onClick: () => n ? A() : i(!0),
			children: [
				/* @__PURE__ */ g($, { name: n ? "close" : "chat" }),
				/* @__PURE__ */ g("span", { children: n ? "Thu gọn" : "Tư vấn cùng AI" }),
				E > 0 && /* @__PURE__ */ g("span", {
					className: "unread-count",
					"aria-label": `${E} phản hồi mới`,
					children: E
				})
			]
		}),
		/* @__PURE__ */ _("section", {
			id: d,
			className: "chat-panel",
			ref: T,
			role: "dialog",
			"aria-labelledby": m,
			"aria-describedby": v,
			"aria-modal": r || void 0,
			hidden: !n,
			onKeyDown: (e) => {
				if (e.nativeEvent.isComposing || e.keyCode === 229 || e.target instanceof Element && e.target.closest("dialog[open]") || (e.key === "Escape" && (e.preventDefault(), A()), !r || e.key !== "Tab")) return;
				let t = Array.from(T.current?.querySelectorAll("button:not([disabled]),textarea,input:not([disabled]),select:not([disabled]),a[href],[tabindex=\"0\"]") ?? []).filter((e) => e.offsetParent !== null), n = t[0], i = t.at(-1);
				e.shiftKey && (document.activeElement === n || document.activeElement === w.current) ? (e.preventDefault(), i?.focus()) : !e.shiftKey && document.activeElement === i && (e.preventDefault(), n?.focus());
			},
			children: [
				/* @__PURE__ */ _("header", {
					className: "chat-header",
					children: [
						/* @__PURE__ */ g("div", {
							className: "assistant-symbol",
							children: /* @__PURE__ */ g($, {
								name: "chat",
								size: 24
							})
						}),
						/* @__PURE__ */ _("div", {
							className: "fh:min-w-0 fh:flex-1",
							children: [/* @__PURE__ */ g("h2", {
								id: m,
								ref: w,
								tabIndex: -1,
								children: "AI Sales Assistant"
							}), /* @__PURE__ */ g("p", {
								id: v,
								children: "Tư vấn sản phẩm & phong cách"
							})]
						}),
						/* @__PURE__ */ g("button", {
							className: "icon-button",
							onClick: A,
							"aria-label": "Đóng trò chuyện",
							children: /* @__PURE__ */ g($, { name: "close" })
						})
					]
				}),
				(o || s) && /* @__PURE__ */ g("div", {
					className: "demo-strip",
					children: o ?? "Bản mẫu Task 8.2 · dữ liệu giả lập"
				}),
				/* @__PURE__ */ g(Qe, {
					messages: x.messages,
					sending: x.sending,
					open: n,
					onChoose: (e) => {
						x.setDraft(e), C.current?.focus();
					},
					onViewProduct: a,
					onRetryProducts: x.retryProducts,
					actions: t,
					onSend: x.sendText
				}),
				/* @__PURE__ */ g(We, {
					options: k,
					disabled: x.sending,
					onSend: x.sendText
				}),
				/* @__PURE__ */ g($e, {
					error: x.error,
					sending: x.sending,
					retryAvailable: x.retryAvailable,
					onRetry: x.retry
				}),
				/* @__PURE__ */ g(et, {
					value: x.draft,
					sending: x.sending,
					onChange: x.setDraft,
					onSubmit: x.send,
					inputRef: C
				})
			]
		}),
		/* @__PURE__ */ g("div", {
			className: "sr-only",
			role: "status",
			"aria-live": "polite",
			"aria-atomic": "true",
			children: n ? x.announcement : E ? "Có phản hồi mới từ trợ lý." : ""
		})
	] });
}
// src/ForHerChatbot.tsx
function nt({ adapter: e, actions: t, onViewProduct: n, defaultOpen: r = !1, onOpenChange: i, notice: a, dataMode: o = "mock", launcherOffset: s, zIndex: c = 1e3 }) {
	let [u, d] = p(r), [f, h] = p(!1), [_, v] = p(null);
	l(() => {
		let e = document.createElement("div");
		return e.dataset.forHerChatbot = "", document.body.appendChild(e), v(e), () => {
			e.remove();
		};
	}, []), l(() => {
		let e = window.matchMedia("(max-width: 639px)"), t = () => h(e.matches);
		return t(), e.addEventListener("change", t), () => e.removeEventListener("change", t);
	}, []), l(() => {
		if (!_ || !u || !f) return;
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
		u,
		f
	]);
	let y = (e) => {
		d(e), i?.(e);
	}, x = {
		"--fh-launcher-bottom": `${s?.desktopBottom ?? 24}px`,
		"--fh-mobile-bottom": `${s?.mobileBottom ?? 88}px`,
		"--fh-z-index": c
	};
	return _ ? m(/* @__PURE__ */ g("div", {
		className: "fh-chatbot",
		style: x,
		children: /* @__PURE__ */ g(b.Provider, {
			value: o === "mock",
			children: /* @__PURE__ */ g(Fe, { children: /* @__PURE__ */ g(tt, {
				adapter: e,
				actions: t,
				open: u,
				mobile: f,
				onOpenChange: y,
				onViewProduct: n,
				notice: a
			}) })
		})
	}), _) : null;
}
export { nt as ForHerChatbot, n as MAX_HISTORY_TURNS, e as MAX_MESSAGE_CODE_POINTS, r as createTask8Adapter, t as normalizeTask8Response };
