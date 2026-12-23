# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
from odoo import models


class WizCrearOcOrigenSaleMrp(models.TransientModel):
    # v10: copia exacta de wiz.crear.oc.sale.mrp cambiando el modelo origen
    _name = "wiz.crear.oc.origen.sale.mrp"
    _inherit = "wiz.crear.oc.sale.mrp"
    _description = "Crear OC desde origen"

    _modelo_sugerencia = "sale.mrp.sugerencia.compra.origen"
