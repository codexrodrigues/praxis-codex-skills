# Screenshot Review Checklist

Use this before finalizing visual UI work.

## Required Captures

Capture at least:

- desktop viewport representative of the target user
- narrow/mobile or tablet-width viewport when the surface can be resized
- open overlay/dropdown/menu state when the change affects overlays
- empty, selected, invalid, or busy state when relevant
- long-content or high-volume state when the component supports repeated items
- readonly or permission-limited state when relevant

If any capture is not feasible, state why.

Use only official repo routes, ports, origins, scripts, and browser validation flows. If they are not discoverable, do not improvise a replacement; report the gap and use static review.

## Review Questions

For connection diagrams, add task evidence to still screenshots: follow one
specific output, select an incoming link from its destination, close details
one layer at a time, and verify the restored context with mouse and keyboard.
Capture long catalogues, high zoom and compact mode with details open. Inspect
tooltip paint order and click-through, caption/line collisions, distinct node
identity versus link categories, and clipping at the toolbar/control strip.
Check native scroll as well as transform and focused-element bounds. A screenshot
cannot prove event ordering, focus restoration, delivery or human comprehension.

When a journey promises to restore the reading position, test keyboard and
pointer separately at fixed viewport, zoom and density.

- Track the same item and its command by stable identity across remounts.
  Record their viewport bounds, active element and scroll offsets of the page
  and owning panels before preparing the interaction, immediately before
  activation, on first return, after the last relevant response and once
  rendering and scrolling settle. Track layout and view preferences separately.
  Use observable completion events and sample frames across the transition
  to catch brief collapse, focus loss or jumps. Use timeouts only to diagnose
  missing events.
- Separate scrolling needed to reveal the command from automation that moves
  an already visible target. If a locator appears to scroll, repeat its
  preparation without activating. In a fresh run, press Enter with the command
  already focused or click directly at its visible center after confirming the
  hit target. Never refocus or scroll the page to correct the result.
- Verify selection, open detail, scope (such as the year of a timeline event)
  and visible focus independently of position. Report preparation movement and
  return displacement separately, using the pre-activation bounds for the latter.
  Check for reflow and scroll limits before attributing a difference to
  restoration. Apply only the tolerance defined for that journey.
- In an isolated fixture, hold the returning panel's preference response
  until the anchor has focus. Release it and verify uninterrupted visibility
  and focus. Compare saved collapsed and expanded states. Repeat with the
  preference arriving before focus and vary its order relative to layout.
- In separate runs while the response is pending, Tab within or out of the
  panel, scroll, change selection, close the panel, start another return or
  switch context. A late response must respect the latest action without
  reclaiming focus, undoing scroll or reviving stale content.
- Verify restoration writes no layout or preference. Leave the journey and
  re-enter normally to check the saved state. In the fixture, save an
  unrelated edit and reopen to catch accidental persistence of temporary
  state. Test explicit preference changes separately. Keep production
  checks read-only and never intercept live responses.

For Page Builder shell tabs, prove which panel receives interaction. A mounted
widget can have a nonempty rectangle and pass a visibility check while another
panel covers it. A change to `aria-selected` alone must fail the test.

- Derive each expected panel from the declared `slotGroup` and `targetWidgetKey`.
  Exercise two independent groups in the real Page Builder. Switch each in
  both directions and verify the other keeps its selection and content. Check
  initial render, immediately after activation and after saved device layouts
  settle. Expect one foreground panel per group with eligible options and
  none when no option is eligible.
- Match the selected tab to the panel title, content or empty state and
  commands. At safe points inside the visible, unclipped region, including
  the center of an enabled command, check the top hit and stack with
  `elementFromPoint` and `elementsFromPoint` or equivalent. Allow legitimate
  descendants and account for intentional overlays. Verify a panel-specific
  read action by its effect with an unforced pointer click and with Enter on
  the focused command where supported. Never click through an obstruction.
- Traverse from the section heading through the next logical block with Tab
  and back with Shift+Tab. Exercise the tablist's arrow keys. Record which
  panel or tablist owns each stop and verify visible, unobstructed focus.
  Inspect the accessibility tree for the tab–panel relationship and duplicate
  controls. Inactive panels may stay mounted but must receive no focus,
  pointer actions or shortcuts and expose no content to assistive technology.
- In an isolated fixture, start with a panel saved as collapsed. Open it
  fullscreen by keyboard, press Escape and check that the opener or its
  equivalent has visible focus inside the viewport. Tab to the selected tab.
  Use arrow keys to switch away and back. Verify the destination tab is visible,
  selected and focused inside the viewport. Fail if focus lands on
  `document.body` or the next Tab cannot advance. Check that navigation writes
  neither the transient selection nor a change to the saved preference.
  Reopen the page and verify the collapsed state returns. Keep production
  checks read-only.

For a ScopeBar with projected inline filters, test the composed surface.

- At a fixed viewport and density, measure bar height and control bounds with
  zero active filters, after applying a filter and after clearing it. Check for
  clipping, overlap and unexpected row shifts.
- For a tri-state toggle, inspect the visible label and state in all three
  positions. Exclude hidden sizing copies from measurements. Each state must
  be readable without a tooltip. Verify keyboard focus returns to the toggle
  after clearing it.
- In compact layouts, check keyboard access through the disclosure when
  present. Collapse and reopen it with an active filter. Verify the projected
  filter instance survives and the query, locks and selection stay unchanged.
  Keep raw filter values out of the collapsed summary.
- Exercise scope reset and individual field clearing separately. Verify each
  against the configured defaults and the resulting query.

Ask these from the screenshot, not from code intent:

1. What does the eye see first?
2. Is that the correct primary task or state?
3. Can the selected entity be identified immediately?
4. Can the primary action be identified immediately?
5. Are secondary actions quieter but still discoverable?
6. Are labels, values, helper text, and errors visually distinct?
7. Are there unnecessary boxes, borders, or nested panels?
8. Is any overlay clipped or visually detached from its trigger?
9. Does spacing express grouping without needing extra dividers?
10. Does the narrow viewport preserve task flow?
11. Can the selected object be identified by name, type, and status?
12. Are dirty, invalid, saving/applying, readonly, and permission states visible when relevant?
13. Would a keyboard user know where focus is and what happens next?
14. Are compact controls stranded in wide empty rows?
15. Do full-width fields deserve their width because of content length, preview, or workflow importance?
16. Do row breaks and column spans reflect related editing tasks?
17. For each awkward row, what is the intended redistribution: full-width, paired medium fields, compact cluster, dependent inline group, or advanced section?
18. Does the first viewport give the largest meaningful region to the primary work surface?
19. Does the selected entity remain visible while editing long inspectors or details?
20. Do equivalent inline chip affordances, especially clear/close icon buttons, use consistent target size, background treatment, icon color, hover/focus state, and theme contrast across selected fields?
21. For inline chips with more than one suffix action, do clear, dropdown/toggle, and decorative icons have reserved space without overlap, redundant affordances, or unnecessary width?
22. When an inline component computes its own width, is any host shell, filter bar, grid minimum, or global Material override forcing a wider visual size than the component needs?
23. Could this screenshot be mistaken for an untouched Material demo or generic AI admin template?
24. What concrete element or behavior is the product-specific signature?
25. Does the visual thesis remain visible in typography, composition, state treatment, and interaction?
26. Which three defaults were rejected, and are their replacements actually visible?
27. Does the signature survive the narrow, empty, busy, invalid, and readonly states that were captured?
28. Would swapping the palette, typography, or layout for a common default leave the product meaning unchanged?
29. In operational tables, does Column 1 present the primary dense business identifier/description (never a predominantly blank/`—` sparse metric or composite ID object), and do legitimately empty `@MicroVisualization` cells display explicit domain `emptyText` without overriding masked `NULLIFY` `'—'` cells?

## Iteration Rule

If the screenshot still looks crude or generic, do not finish. List the top three defects, including
at least one direction/signature defect when distinctiveness is in scope. Name the concrete
redistribution, primitive replacement, or direction correction, fix the highest-impact one first,
then recapture.

Stop only when remaining defects are either out of scope, blocked by a canonical dependency, or explicitly accepted as follow-up debt.

## Final Evidence

Report:

- route and official origin/port used
- viewport sizes
- states captured
- browser/screenshot tool used
- build/spec/e2e validation run
- validation skipped and exact reason
- visual defects fixed
- residual visual risk
