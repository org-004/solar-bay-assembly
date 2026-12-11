# Modules a day by region, beside the reference farm (task 507)

`regions.md` here is written by `python3 site/site_regions.py --write`, run by the publish job on `main`
(`tools/publish/publish.py`, generator `site-regions`) whenever the fingerprint of what it reads moves
(`fingerprint.json`: the site model's inputs and code, `site/site_regions.py`, `docs/site-typical/results.json`);
never by hand and never on a branch. The same table is the block "By region" of [`site/README.md`](../../site/README.md).

It is a simulation: each farm sampled by tasks 492 and 504 (`docs/site-typical/`) is run on the tree's site model
at its own hours worked after the weather and its own mud share; the farms' weather and ground come from ERA5,
ERA5-Land and soil maps, checked on the ground only where the table says.
