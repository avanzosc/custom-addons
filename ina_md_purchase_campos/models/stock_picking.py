# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, models
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    # v10 do_new_transfer -> v18 button_validate.
    # v10 comprobaba picking_type_id.id == 1 (recepciones); en v18 se usa el
    # tipo de operacion "incoming".
    def button_validate(self):
        for picking in self:
            if (
                picking.picking_type_id.code == "incoming"
                and picking.purchase_id.revisar_precios
            ):
                raise UserError(
                    _("PEDIDO BLOQUEADO para revisar precios antes de la recepcion.")
                )
        return super().button_validate()
