# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Inael Gestion de Proyectos de Ingenieria",
    "version": "18.0.1.0.0",
    "summary": "Proyectos de ingenieria: datos tecnicos, compras y fabricacion "
    "criticas, documentacion y modificaciones",
    "author": "INAEL,jag",
    "website": "https://github.com/avanzosc/custom-addons",
    "license": "AGPL-3",
    "category": "Inael md",
    "depends": [
        "mail",
        "purchase",
        "mrp",
        "ina_mc_permisos",
        "ina_md_sale_mrp",
        "ina_mp_product_homologaciones",
        "ina_mp_subcontra",
        "ina_md_ventas_view",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/proyecto_order.xml",
        "views/mrp_production_proyecto.xml",
        "views/order_subcontrata_proyecto.xml",
        "views/sale_order_proyecto.xml",
        "views/proyecto_suger_critica.xml",
        "views/proyecto_tablas_view.xml",
        # Migracion v18: wizards comentados (crear OC/OF/tender, listados).
        # "wizard/wiz_proyecto_crear_oc_critica.xml",
        # "wizard/wiz_proyecto_crear_of_critica.xml",
        # "wizard/wiz_proyecto_crear_tender.xml",
        # "wizard/docu_proy_ver.xml",
        # "wizard/wiz_proyecto_listar_coste.xml",
        # La secuencia solo la usaba create() (comentado). En la BD migrada ya
        # existe el ir.sequence 'proyecto.order'; no se vuelve a cargar.
        # "data/code_sequence.xml",
    ],
    "installable": True,
}
