# Copyright 2026 Inael
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Modulo para la subcontratacion de una operacion.",
    "version": "18.0.1.0.0",
    "category": "Inael mp",
    "license": "AGPL-3",
    "author": "Inael, jag",
    "website": "https://github.com/avanzosc/custom-addons",
    "depends": [
        "mail",
        "mrp",
        "purchase",
        "stock",
        "ina_mc_product_campos",
    ],
    "data": [
        "security/ir.model.access.csv",
        # La secuencia solo la usaba create() (comentado). En la BD migrada ya
        # existe el ir.sequence 'order.subcontrata'; no se vuelve a cargar.
        # "data/code_sequence.xml",
        # Migracion v18: wizards comentados (siguen en el modulo con su
        # codigo v10, sin cargar).
        # "wizard/wiz_recep_subcontra.xml",
        # "wizard/wiz_listar_osub.xml",
        # "wizard/wiz_listar_osub_agru.xml",
        # "wizard/wiz_ruta_nota.xml",
        "views/product_subcontrata_tarifa_view.xml",
        "views/product_view.xml",
        "views/stock_location_view.xml",
        "views/order_subcontrata_view.xml",
        "views/order_sub_historia_view.xml",
    ],
    "installable": True,
}
