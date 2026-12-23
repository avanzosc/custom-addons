# ruff: noqa: E501, E741
# (c) 2017 Alfredo de la Fuente - AvanzOSC
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
from odoo import fields, models


class WizSaleMrpSugerFabrica(models.TransientModel):
    _name = "wiz.sale.mrp.suger.fabrica"
    _description = "Generar sugerencias de fabricacion"

    #   notes = fields.Text(string='Notas', required=True)
    tipo_calculo = fields.Selection(
        [
            ("seleccion", "Calcular solo lo seleccionado"),
            ("todo", "Calcular todo"),
        ],
        string="Tipo de Calculo",
        readonly=False,
        default="seleccion",
    )

    def wiz_generar_sugerencias(self):
        comp_obj = self.env["sale.mrp.sugerencia.fabrica"]
        comp_obj.calcular_sugerencia_fabrica()
        return True
