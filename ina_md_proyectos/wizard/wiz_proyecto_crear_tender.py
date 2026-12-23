# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class WizProyectoCrearTender(models.TransientModel):
    _name = "wiz.proyecto.crear.tender"
    _description = "Crear Tender desde Proyecto"

    fecha_tender = fields.Date(
        "Fecha de Tender", default=lambda self: fields.Date.context_today(self)
    )

    @api.model
    def _dirty_check(self):
        if (
            self.env.context.get("active_model", "")
            == "proyecto.sugerencia.critica.compra"
        ):
            ids = self.env.context.get("active_ids") or []
            if len(ids) < 1:
                raise UserError(_("Tienes que seleccionar al menos 1 Sugerencia"))
            if len(ids) > 1:
                raise UserError(_("Tienes que seleccionar solo 1 Sugerencia"))

    @api.model
    def default_get(self, fields_list):
        # v10 hacia la comprobacion en fields_view_get
        self._dirty_check()
        return super().default_get(fields_list)

    def action_crear_tender(self):
        # v10: purchase.tender lo crea ina_md_purchase_tender, no migrado a v18.
        if "purchase.tender" not in self.env:
            raise UserError(
                _(
                    "Las Tender de compra (modulo ina_md_purchase_tender) no estan "
                    "disponibles en esta version."
                )
            )
        tender_obj = self.env["purchase.tender"]
        line_obj = self.env["purchase.tender.line"]
        tender_compra = False
        for suge in self.env["proyecto.sugerencia.critica.compra"].browse(
            self.env.context.get("active_ids")
        ):
            if suge.tender_creada:
                raise UserError(_("Ya esta creada la Tender"))
            if not tender_compra:
                tender_compra = tender_obj.create(
                    {
                        "partner_id1": suge.partner_id.id or False,
                        "estado1": "pendiente" if suge.partner_id else "sin_solicitar",
                        "proyecto_id": suge.proyecto_id.id,
                    }
                )
                suge.write({"tender_creada": True})
            line_obj.create(
                {
                    "tender_id": tender_compra.id,
                    "product_id": suge.product_id.id,
                    "product_qty": suge.cantidad,
                    "product_uom_id": suge.product_id.uom_po_id.id,
                }
            )
