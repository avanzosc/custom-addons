# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class OrderSubcontrata(models.Model):
    _inherit = "order.subcontrata"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto", copy=False)

    def write(self, vals):
        if vals.get("state") == "done":
            for orden in self.filtered("proyecto_id"):
                orden.proyecto_id._marcar_producto_fabricado(orden.product_id)
        return super().write(vals)
