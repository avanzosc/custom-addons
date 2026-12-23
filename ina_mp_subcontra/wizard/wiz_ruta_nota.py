# (c) 2017 Alfredo de la Fuente - AvanzOSC
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
from odoo import api, fields, models


class WizRutaNota(models.TransientModel):
    _name = "wiz.ruta.nota"
    _description = "Nota de la ruta de subcontratacion"

    notes = fields.Text(string="Notas")

    @api.model
    def default_get(self, var_fields):
        res = super().default_get(var_fields)
        ruta = self.env["product.subcontrata.ruta"].browse(
            self.env.context.get("active_id")
        )
        res.update({"notes": ruta.nota})
        return res

    def button_change_notes(self):
        self.ensure_one()
        self.env["product.subcontrata.ruta"].browse(
            self.env.context.get("active_id")
        ).write({"nota": self.notes})
