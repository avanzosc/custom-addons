# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Inael mejoras en Ventas",
    "version": "18.0.1.0.0",
    "summary": "Campos nuevos en pedidos de venta, lineas e incidencias de O.V.",
    "author": "INAEL,jag",
    "website": "https://github.com/avanzosc/custom-addons",
    "license": "AGPL-3",
    "category": "Inael md",
    # v10 dependia de "sale_order_dates" (no existe en v18: sus fechas pasan al
    # modulo sale / sale_stock). ina_mc_product_campos: vista de producto que
    # se hereda en views/sale_product_view.xml.
    "depends": [
        "sale_stock",
        "ina_mc_product_campos",
    ],
    "data": [
        "security/ir.model.access.csv",
        # Migracion v18: wizards comentados (envio de emails con PDF, v10).
        # "wizard/ov_enviar_email_confirmacion.xml",
        # "wizard/ov_enviar_email_seguimiento.xml",
        # "wizard/ov_enviar_email_plazo.xml",
        "views/sale_order.xml",
        # Migracion v18: acciones de servidor a metodos comentados.
        # "views/sale_line_view.xml",
        "views/sale_order_incidencia.xml",
        "views/sale_product_view.xml",
    ],
    "installable": True,
}
