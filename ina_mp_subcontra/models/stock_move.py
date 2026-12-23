# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, fields, models
from odoo.exceptions import UserError
from odoo.tools.float_utils import float_is_zero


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

    def _inael_action_done(self):
        """Equivalente a action_done() de v10: hace el movimiento entero.

        En v18 hay que indicar la cantidad hecha y marcar el movimiento como
        recogido (picked) antes de validarlo.
        """
        moves = self.filtered(lambda m: m.state not in ("done", "cancel"))
        if not moves:
            return self.browse()
        moves.filtered(lambda m: m.state == "draft")._action_confirm(merge=False)
        for move in moves:
            move.quantity = move.product_uom_qty
            move.picked = True
        return moves._action_done()

    def dividir(self, qty):
        """Divide qty del movimiento en un movimiento nuevo y lo devuelve.

        v10: copia adaptada de split(); en v18 se usa _split().
        """
        self.ensure_one()
        if self.state in ("done", "cancel"):
            raise UserError(_("No puedes dividir un mov. hecho"))
        elif self.state == "draft":
            # we restrict the split of a draft move because if not confirmed
            # yet, it may be replaced by several other moves in case of
            # phantom bom (with mrp module).
            raise UserError(
                _("No puedes dividir un mov. borrrador. Necesitas confirmar primero.")
            )
        if (
            float_is_zero(qty, precision_rounding=self.product_id.uom_id.rounding)
            or self.product_qty <= qty
        ):
            return self  # devuelto el objeto
        new_move_vals = self._split(qty)
        new_move = self.create(new_move_vals)
        new_move._action_confirm(merge=False)
        return new_move  # retorno el objeto nuevo creado
