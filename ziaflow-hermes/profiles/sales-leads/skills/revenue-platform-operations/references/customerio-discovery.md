# Customer.io discovery

1. Discover and describe `connectors__customerio_mcp__CIO_SCHEMA` and `connectors__customerio_mcp__CIO_READ_API` before accessing records.
2. Discover the schema before constructing paths or parameters. Prefer a targeted resource query when known; a full resource inventory can be very large.
3. If discovery output spills to a saved file, parse or page that file and select relevant resources rather than requesting the same remote inventory again. Schema success proves metadata access, not access to customer records.
4. Inspect the authorized workspace and a bounded record sample. Determine whether submissions exist as events, profile attributes, segments, or upstream storage; do not assume the original payload is retained.
5. Before proposing writes, inspect whether identifying a person, changing attributes, or emitting events would enter an active campaign. Keep audit operations read-only until effects and approval scope are clear.
