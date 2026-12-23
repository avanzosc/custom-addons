# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto", copy=False)

    def button_mark_done(self):
        for production in self.filtered("proyecto_id"):
            production.proyecto_id._marcar_producto_fabricado(production.product_id)
        return super().button_mark_done()
