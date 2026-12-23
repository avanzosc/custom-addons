# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto", copy=False)
    relacion_ov = fields.Char("Relacion con", copy=False)
