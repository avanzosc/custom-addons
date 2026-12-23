# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501
from odoo import fields, models


class OrderSubcontrata(models.Model):
    _inherit = "order.subcontrata"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto", copy=False)

    # --- Codigo v10 comentado (models/order_subcontrata.py l.17-33) ---
    #     @api.multi
    #     def write(self, vals):
    #         if 'state' in vals and   vals.get('state') in ('done') :
    #             if self.proyecto_id:
    #               py_ids=self.env['proyecto.order'].browse(self.proyecto_id.id)
    #               for r in py_ids.line_final_ids:
    #                  if r.product_id==self.product_id:
    #                     r.fabricado=True
    #
    #               todos=True
    #               for r in py_ids.line_final_ids:
    #                   if not r.fabricado:
    #                      todos=False
    #               if todos:
    #                  self.proyecto_id.action_fabricado()
    #
    #         return super(OrderSubcontrata, self).write(vals)
    # --- Fin codigo v10 comentado ---
