# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501
from odoo import fields, models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto", copy=False)

    # --- Codigo v10 comentado (models/mrp_production.py l.18-35) ---
    #     @api.multi
    #     def button_mark_done(self):
    #         self.ensure_one()
    #
    #         if self.proyecto_id:
    #            py_ids=self.env['proyecto.order'].browse(self.proyecto_id.id)
    #            for r in py_ids.line_final_ids:
    #               if r.product_id==self.product_id:
    #                  r.fabricado=True
    #
    #            todos=True
    #            for r in py_ids.line_final_ids:
    #                if not r.fabricado:
    #                   todos=False
    #            if todos:
    #               self.proyecto_id.action_fabricado()
    #
    #         return super(MrpProduction, self).button_mark_done()
    # --- Fin codigo v10 comentado ---
