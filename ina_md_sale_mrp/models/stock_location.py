# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
from odoo import fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    # v10: campo del modulo ina_mp_mrp_analisis_stock (no migrado). El MRP de
    # ventas lo usa en sus consultas; la columna ya existe en la BD migrada.
    incluir_stock = fields.Boolean(
        help="Si se marca, el stock de esta ubicacion se tiene en cuenta en el MRP"
    )
