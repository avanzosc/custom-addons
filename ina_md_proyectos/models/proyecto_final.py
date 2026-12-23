# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class ProyectoFinal(models.Model):
    _name = "proyecto.final"
    _description = "Producto Final de Proyecto"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto")
    product_id = fields.Many2one("product.product", "Producto", required=True)
    cantidad = fields.Float(digits="Product Unit of Measure", default=1)
    precio = fields.Float(digits="Product Price")
    order_ven_id = fields.Many2one("sale.order", string="Ord. Ventas")
    order_fab_id = fields.Many2one("mrp.production", string="Ord. Fabricacion")
    order_sub_id = fields.Many2one("order.subcontrata", string="Ord. Subcontratacion")
    fabricado = fields.Boolean(
        default=False,
        help="El producto esta ya fabricado o subcontratado",
    )
