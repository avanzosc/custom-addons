# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, fields, models
from odoo.exceptions import ValidationError


class ConfirmArchivaWizard(models.TransientModel):
    _name = "confirm.archiva.wizard"
    _description = "Confirmar archivado linea OC"

    line_id = fields.Many2one(
        comodel_name="purchase.order.line", string="Linea OC", required=True
    )

    def action_confirm(self):
        order = self.line_id.order_id
        if order.state == "done":
            raise ValidationError(_("Ya esta archivada la %s", order.name))
        if order.state == "cancel":
            raise ValidationError(_("Esta cancelada la %s", order.name))
        order.write({"state": "done"})
        for picking in order.picking_ids:
            if picking.state not in ("done", "cancel"):
                picking.action_cancel()
        return {"type": "ir.actions.act_window_close"}
