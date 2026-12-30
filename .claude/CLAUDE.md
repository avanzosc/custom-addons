# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in
this repository.

## What this repository is

AvanzOSC's `custom-addons` repository for **Odoo 18.0**: customer-specific addons, one
per top-level directory, with no shared Python package. The prefix of the addon name
identifies the customer (`ina_*` for Inael, `oktn_*`, `mpf_*`, `drcol_*`, `lx_*`,
`mot_*`, `rms_*`, `sghair_*`, `spcrp_*`). Generic functionality belongs in the other
AvanzOSC repos, not here.

Manifests use `version` `18.0.x.y.z` and `license` AGPL-3. `author` is "AvanzOSC",
except in the `ina_*` addons, which carry the customer's own author. The `README.rst` at
the addon root is written by hand (no addon has OCA-style `readme/` fragments, so the
`oca-gen-addon-readme` hook does not generate it): edit it directly when the addon's
behaviour changes. Python files start with a `# Copyright <year> ...` line and the
AGPL-3 license line.

## External dependencies

- OCA: `account_payment_partner` and `account_payment_sale` (bank-payment),
  `l10n_es_aeat_sii_oca` (l10n-spain), `sale_order_line_date` and
  `sale_order_line_sequence` (sale-workflow), `web_tree_dynamic_colored_field` (web).
- AvanzOSC: `crm_claim_links` (crm-addons), `mrp_laser_cut` (mrp-addons),
  `sale_order_line_product_description` (sale-addons), and `account_invoice_weight`,
  `product_make`, `res_company_signature_fields` and `res_partner_eori_number`
  (odoo-addons).

## Architecture

The addons of most customers are small and independent: report (`*_report`, `*_reports`)
and view customizations. The `ina_*` addons are the exception: they form one
application, ported from Odoo 10, and depend on each other. Their code, fields and
labels are in Spanish.

- **Base addons**: `ina_mc_permisos` defines the Inael security groups and
  `ina_mc_product_campos` the extra product fields. Most of the other `ina_*` addons
  depend on one or both; add new groups to `ina_mc_permisos`.
- **Multilevel MRP**: `ina_md_sale_mrp` calculates requirements from sales and the
  master production schedule (`sale.mps`) in `sale.mrp`, and stores purchase,
  manufacturing, subcontracting and cutting suggestions in `sale.mrp.sugerencia.*`. The
  calculation state (`posicion`, `padre`, `ov_name`...) is not in fields: the
  `_estado_mrp` properties keep it per thread, shared by all the records.
- **Engineering projects**: `ina_md_proyectos` (`proyecto.order`) builds on the MRP,
  subcontracting (`ina_mp_subcontra`) and homologation (`ina_mp_product_homologaciones`)
  addons; `ina_md_proyectos_diseno` extends it with design projects.
- **Laboratory tests**: `ina_mp_lat_res_ensayos` is the base of `ina_mp_lat_numserie`,
  `ina_mp_lat_resina` and `ina_mp_ensayos_lat`. Serial numbers are Odoo lots (`lot_id`).
  Its `lat_lot_migration.py` has the helpers that convert the old serial number columns
  to lots, and the migration scripts of the other addons import them: check those
  scripts before changing it.
- **Data from Odoo 10**: several `ina_*` addons have `migrations/` scripts or install
  hooks that adapt the customer's existing tables. Take them into account when renaming
  fields or models.
- **Files that are not loaded**: some old copies in `models/` are not imported in
  `__init__.py` (`sale_mrp2.py`, `sale_mrp_sugerencia_compra_feb05.py` and `_feb12.py`
  in `ina_md_sale_mrp`; `order_subcontrata_140622.py` and `stock_picking_NO.py` in
  `ina_mp_subcontra`). Check `__init__.py` before editing a file.

## Lint and format

CI runs pre-commit on every PR; locally it only runs on `git commit` after
`pre-commit install`. It follows the OCA setup (`.pre-commit-config.yaml`): ruff (lint
and format, config in `.ruff.toml`, py310, isort sections `odoo` / `odoo.addons`),
pylint-odoo (`.pylintrc` optional checks, `.pylintrc-mandatory` blocking), prettier with
the XML plugin, eslint, the OCA module and `.po` checks, and whool (generates each
addon's `pyproject.toml`).

```bash
pre-commit run --files <addon>/path/to/file.py   # lint specific files
pre-commit run --all-files                       # whole repo (slow)
```

If ruff-format or prettier rewrite files during `git commit`, the commit is aborted:
review the changes, `git add` them again and recommit. `en.po` files are forbidden;
translations go in `i18n/<lang>.po` plus the regenerated `i18n/<addon>.pot`.

## Tests

Tests are Odoo `TransactionCase` classes in `<addon>/tests/`, run through Odoo itself;
there is no standalone test runner. For addons without tests, installing or updating the
addon is still the minimum check, as it validates views and data:

```bash
# Install the addon with its tests in a scratch database
odoo -c <odoo.conf> -d <test_db> -i <addon> --test-enable --stop-after-init
# Single test class or method (Odoo test tags)
odoo -c <odoo.conf> -d <test_db> -u <addon> --test-tags /<addon>:TestClass.test_method --stop-after-init
```

The `addons_path` must include this repo, the OCA dependencies and the sibling AvanzOSC
repos. `odoo` is `odoo-bin` when running from a source checkout.

CI (`.github/workflows/test.yml`) runs against both Odoo and OCB 18.0 (`oca-ci` py3.10
containers) on PRs to `18.0*` and pushes to `18.0`, and **only tests the addons
changed** in the diff. `.github/scripts/ci_prepare_addons.py` resolves dependencies
(this repo → cloned sibling AvanzOSC repos → Odoo core → OCA wheels via pip), skips
addons whose dependencies cannot be found (Enterprise/private) and exports `TEST_ADDONS`
/ `DEP_ADDONS`. The run fails on any `ERROR` or `CRITICAL` line in the Odoo log, not
only on failing tests, so even an addon without tests gets an install check. To run it
for specific addons, use the workflow's manual `workflow_dispatch` with a
comma-separated `addons` list.

## Git conventions

- Work for one addon happens on a branch named `18.0-<addon>`, pushed to a personal
  fork; PRs target `18.0`.
- Commit subjects are `[TAG] <addon>: <summary>`, with `TAG` one of `ADD`, `IMP`, `FIX`,
  `MIG`, `REF`, and **no** `[18.0]` version prefix, even though older commits in the
  history use `[18.0][TAG]`. Use `ci` as the scope for workflow changes.
- PR titles **do** carry the target version: `[18.0][TAG] <addon>: <summary>`.
- When a change needs data migration, bump the manifest `version` and add
  `migrations/<version>/pre-migration.py` / `post-migration.py` (usually with
  `openupgradelib`, declared in `external_dependencies`, or plain SQL). Odoo only runs
  scripts for versions above the installed one.
