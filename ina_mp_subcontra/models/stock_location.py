# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    ubi_es_subcontrata = fields.Boolean(
        string="Es Ubicacion de Subcontratacion", default=False
    )
