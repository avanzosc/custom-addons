# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

# Migracion v18: este fichero solo sobrescribia do_new_transfer (no crea
# objetos ni campos). Se deja comentado entero.
# --- Codigo v10 comentado (models/stock_picking.py l.19-34) ---
#
# from odoo import api, exceptions, fields, models, _
# from odoo.exceptions import Warning as UserError
#
# class StockPicking(models.Model):
#     _inherit = 'stock.picking'
#
#     @api.multi
#     def do_new_transfer(self):
#
#         if self.picking_type_id.id==1:
#            if self.purchase_id.revisar_precios:
#               raise exceptions.Warning(
#                  _("PEDIDO BLOQUEADO para revisar precios antes de la recepcion." ))
#
#         return super(StockPicking, self).do_new_transfer()
# --- Fin codigo v10 comentado ---
