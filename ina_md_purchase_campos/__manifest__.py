# Copyright 2026 Inael
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Inael Campos Nuevos de Compra",
    "summary": "Este modulo añade campos nuevos en los pedidos de compra",
    "version": "18.0.1.0.0",
    "category": "Inael md",
    "license": "AGPL-3",
    "author": "INAEL,jag",
    "website": "https://github.com/avanzosc/custom-addons",
    "depends": ["purchase_stock"],
    "data": [
        "security/ir.model.access.csv",
        "views/md_purchase_view.xml",
        "wizard/wiz_acept_archivar_oc.xml",
        "views/purchase_line_view.xml",
    ],
    "installable": True,
}
