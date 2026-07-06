---
name: Player queue must mirror display order
description: In music/media players, the Next/Prev/auto-advance queue must be built from the same ordered list used to render the visible rows, not a separately-fetched query.
---

If a UI renders a list (e.g. track rows) and separately builds a playback queue array for Next/Prev/auto-advance, the two MUST be built from the exact same ordered, materialized list. If they come from two different DB queries — even with the "same" ordering — ties (e.g. near-identical `added_at` timestamps from a bulk import) can be broken differently per-query, producing different row orders. The queue then advances to a row that doesn't match what's visually next.

**Why:** Found in a Django music app: track rows were rendered from one queryset and the JS `QUEUE` array was built from a second, separately-fetched queryset. Both had the same explicit ordering, but bulk-imported tracks shared timestamps, so tie-breaking diverged between the two queries and Next/Prev/auto-advance silently jumped to the wrong track. Also watch for template-level `reversed` filters on the display loop — if the display list is reversed but the queue isn't, the same mismatch reappears even when both come from one list.

**How to apply:** Materialize the list once (e.g. `list(queryset)`), render rows from it, and derive the playback queue from that same in-memory list — never re-query. Also grep the template for `reversed`/manual sort filters on the row loop to make sure they aren't applied asymmetrically vs. the queue.
