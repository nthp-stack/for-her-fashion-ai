# Placement supplement — internal design preflight

Review date: 26/11/2026. Reviewer: independent agent design preflight. This review covers the new placement supplement only; it is not approval by Quốc/Phúc, confirmation by Anh Đức, or acceptance of all Task 9.

## 1. Capture validity and scope

Directly opened and visually inspected `../../ui_mockup/desktop-placement.png` (1440×1000) and `../../ui_mockup/mobile-placement.png` (822×1000, containing two 375×812 frames). Both are valid, readable exports with the expected content; no visible clipping, missing glyphs, or broken image areas were observed. Read both editable SVGs, the gallery source, `../../04_ui_design.md`, and `../UI_SPEC.md`.

The boards explicitly identify the Website background as a schematic, placement as a proposal, and conversation/product data as samples. They show where the launcher and panel would sit without claiming actual Website integration. This matches the clarified design-only task: no Frontend programming, deployment, Website embedding, or new application is required for the design handoff.

The existing `placement-observations.json` records successful gallery image loading and no horizontal overflow at 375px and 1440px, plus no SVG text outside either artboard. Those are recorded render observations, not a browser run performed by this reviewer. This review does not extend or rerun the earlier 102 checks of the main mockup.

## 2. Fidelity and craft floor

Compared the supplement with the existing `1440-products.png` and `375-products.png` main mockups. The white/red For Her direction, dark text, conversation authors, pale user bubble, product placeholder, local sample-information action, and composer remain recognizably consistent. The boards simplify the Website to neutral layout blocks and preserve the existing visual world; no replacement visual direction is introduced.

AO0839 is identifiable by name and code, with 350.000 ₫, S/M/L, the sourced description excerpt, and an honest missing-image placeholder. These match `../sources/selected-products.json`. No live stock, policy, contact, or purchase claims are introduced. The placement boards are supplemental location diagrams; the main mockup remains the reference for complete product fields, conversation, and states.

Static color calculations for 12 text/background pairs used in the boards and gallery gave ratios from 4.71:1 to 16.08:1. Examples: secondary `#6d6169` on schematic `#eae5e1` = 4.71:1; placeholder `#78616c` on white = 5.64:1; white on action red `#aa1e1e` = 7.21:1. These are checks of specified opaque colors, not browser-computed accessibility certification. The earlier degraded detector result is not treated as contrast evidence. Static diagrams do not demonstrate interactive focus, hover, motion, disabled states, or keyboard behavior.

## 3. Clarity and responsive composition

Desktop clearly shows the panel above the launcher: panel 440×740, right 24px and bottom 96px; launcher height 52px, right/bottom 24px. Mobile clearly separates collapsed and open states: a 52×52 launcher sits right 16px and bottom 88px above the explicitly hypothetical 72px controls area; the open panel occupies its full 375×812 frame. Header, conversation, product information, and composer are visually distinct and legible at native export size.

The gallery labels design status, links both editable SVGs and native PNGs, and supplies all 21 existing state-image links. Independently checked all 32 local `href`/`src` references: none is missing. At narrow gallery widths the two-frame mobile board becomes a small overview; its linked native PNG/SVG and the individual 375px state-image links provide the detail view. No additional mobile export is required to understand the proposed placement.

Real Website controls, cookie banners, stacking, safe areas, scrolling, and software keyboards remain later implementation considerations. The documents disclose these limits; no real-device or deployed-Website claim is supported or made by this review.

## 4. Material findings

No material finding blocks this placement supplement from being shared for design review. The proposed offsets and the distinction between the 440px Website panel diagram and 560px independent review mockup are documented. The sample labels remain visible, and the location diagrams add the missing Website-placement context without expanding the task into implementation.

Anh Đức/Lợi confirmation of AI response/contract behavior and group design review remain pending. No contact was authorized or performed. The gallery and documents correctly preserve this pending status; this internal preflight cannot substitute for those confirmations.

## 5. Disposition

**Ship for design review.** No fix, recapture, or rebuild is required for the bounded placement supplement based on the inspected evidence. This means the design exports and navigation are ready to review, not that Task 9 has been accepted, approved, integrated, deployed, merged, or validated on real devices. Preserve the main mockup and its existing evidence scope.
