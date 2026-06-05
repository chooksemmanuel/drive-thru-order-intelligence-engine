# v4.1 Patch Note

This patch fixes a normalization bug from v4.

In v4, the French mapping replaced `et` with `and` globally. That accidentally changed the English word `get` into `gand`.

v4.1 now applies French replacements using word boundaries, so only standalone French terms are replaced.

Example fixed:

Input:
`Can I get a dubble cheese burger combo with frys and cok?`

Normalized text now keeps `get` correctly instead of turning it into `gand`.
