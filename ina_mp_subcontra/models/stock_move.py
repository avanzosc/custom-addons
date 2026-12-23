# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
from odoo import fields, models


class StockMove(models.Model):
    _inherit = "stock.move"

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata",
        string="Orden Subcontrata (producto fabricado)",
    )
    lista_material_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Lista de Materiales"
    )
    cantidad_ldm = fields.Float(
        string="Cantidad en LdM", digits="Product Unit of Measure"
    )
    subcon_salida_inael = fields.Boolean(string="Mov. salida de inael")


# --- Codigo v10 comentado (models/stock_move.py l.21-70) ---
#     @api.multi
#     def dividir(self, qty):
#         """ Splits qty from move move into a new move
#
#         :param qty: float. quantity to split (given in product UoM)
#         :param restrict_lot_id: optional production lot that can be given in order to force the new move to restrict its choice of quants to this lot.
#         :param restrict_partner_id: optional partner that can be given in order to force the new move to restrict its choice of quants to the ones belonging to this partner.
#         :param context: dictionay. can contains the special key 'source_location_id' in order to force the source location when copying the move
#         :returns: id of the backorder move created """
#
#         self = self.with_prefetch() # This makes the ORM only look for one record and not 300 at a time, which improves performance
#         if self.state in ('done', 'cancel'):
#             raise UserError(_('No puedes dividir un mov. hecho'))
#         elif self.state == 'draft':
#             # we restrict the split of a draft move because if not confirmed yet, it may be replaced by several other moves in
#             # case of phantom bom (with mrp module). And we don't want to deal with this complexity by copying the product that will explode.
#             raise UserError(_('No puedes dividir un mov. borrrador. Necesitas confirmar primero.'))
#
#         if float_is_zero(qty, precision_rounding=self.product_id.uom_id.rounding) or self.product_qty <= qty:
#             #return self.id
#             return self  # devuelto el objeto
#
#         # HALF-UP rounding as only rounding errors will be because of propagation of error from default UoM
#         uom_qty = self.product_id.uom_id._compute_quantity(qty, self.product_uom, rounding_method='HALF-UP')
#         defaults = {
#             'product_uom_qty': uom_qty,
#             'procure_method': 'make_to_stock',
#             #'restrict_lot_id': restrict_lot_id,
#             'split_from': self.id,
#             #'procurement_id': self.procurement_id.id,
#             'move_dest_id': self.move_dest_id.id,
#             'origin_returned_move_id': self.origin_returned_move_id.id,
#         }
#         #if restrict_partner_id:
#             #defaults['restrict_partner_id'] = restrict_partner_id
#
#         # TDE CLEANME: remove context key + add as parameter
#         if self.env.context.get('source_location_id'):
#             defaults['location_id'] = self.env.context['source_location_id']
#         new_move = self.with_context(rounding_method='HALF-UP').copy(defaults)
#         # ctx = context.copy()
#         # TDE CLEANME: used only in write in this file, to clean
#         # ctx['do_not_propagate'] = True
#         self.with_context(do_not_propagate=True, rounding_method='HALF-UP').write({'product_uom_qty': self.product_uom_qty - uom_qty})
#         self._propagate_split(new_move, qty)
#         # returning the first element of list returned by action_confirm is ok because we checked it wouldn't be exploded (and
#         # thus the result of action_confirm should always be a list of 1 element length)
#         new_move = new_move.action_confirm()
#         # TDE FIXME: due to action confirm change
#         return new_move  #retorno el objeto nuevo creado
# --- Fin codigo v10 comentado ---
