# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, api, fields, models
from odoo.exceptions import UserError


def _campo(record, nombre):
    """Valor de un campo que venia de modulos v10 que pueden no existir."""
    return record[nombre] if record and nombre in record._fields else False


class WizProyectoCrearOcCritica(models.TransientModel):
    _name = "wiz.proyecto.crear.oc.critica"
    _description = "Crear OC"

    fecha_pedido = fields.Datetime(
        "Fecha de Pedidos", default=lambda self: fields.Date.context_today(self)
    )

    def action_crear_oc(self):
        purchase_obj = self.env["purchase.order"]
        line_obj = self.env["purchase.order.line"]
        for suge in self.env["proyecto.sugerencia.critica.compra"].browse(
            self.env.context.get("active_ids")
        ):
            if suge.state in ("cancelado", "realizado"):
                continue
            if not suge.partner_id:
                raise UserError(
                    _("La sugerencia de (%s) no tiene Proveedor", suge.product_id.name)
                )
            if _campo(suge.product_id, "bloqueado_sugerencia"):
                raise UserError(
                    _(
                        "La sugerencia de (%s) esta bloqueada para sugerencia, "
                        "hable con el responsable.",
                        suge.product_id.default_code,
                    )
                )
            orden_compra = purchase_obj.search(
                [
                    ("partner_id", "=", suge.partner_id.id),
                    ("state", "=", "draft"),
                    ("origin", "=", suge.proyecto_id.name),
                ],
                limit=1,
            )
            if not orden_compra:  # no hemos encontrado pedidos
                orden_compra = purchase_obj.create(
                    self._prepare_purchase_order_data(suge)
                )
            line_obj.create(
                self._prepare_purchase_order_line_data(suge, orden_compra.id)
            )
            suge.write({"state": "realizado"})  # regrabamos el estado
            suge.proyec_line_id.order_id = orden_compra.id

    def _prepare_purchase_order_data(self, suge):
        purchase_obj = self.env["purchase.order"]
        wprov = suge.partner_id
        walmacen = self.env["stock.warehouse"].search([], limit=1).id
        if not walmacen:
            raise UserError(_("Configure correctamente el almacen."))
        picking_type = self.env["stock.picking.type"].search(
            [("code", "=", "incoming"), ("warehouse_id", "=", walmacen)], limit=1
        )
        res = {
            "origin": suge.proyecto_id.name,
            "partner_id": wprov.id,
            "date_order": self.fecha_pedido,
            "company_id": self.env.ref("base.main_company").id,
            "fiscal_position_id": wprov.property_account_position_id.id,
            "payment_term_id": wprov.property_supplier_payment_term_id.id,
        }
        if picking_type:
            res["picking_type_id"] = picking_type.id
        # v10: campos de modulos de compras v10 no migrados
        for campo in ("autorizacion_solicitud", "contabilizado_solicitud"):
            if campo in purchase_obj._fields:
                res[campo] = True
        return res

    @api.model
    def _prepare_purchase_order_line_data(self, suge, orden_compra):
        wcia = self.env.ref("base.main_company")
        product = suge.product_id
        company_taxes = product.supplier_taxes_id.filtered(
            lambda t: t.company_id.id == wcia.id
        )
        w_name = product.name or ""
        if product.description_purchase:
            w_name += "\n" + product.description_purchase
        res = {
            "name": w_name,
            "order_id": orden_compra,
            "product_qty": suge.cantidad,
            "product_id": product.id,
            "product_uom": product.uom_po_id.id,
            "price_unit": suge.precio_unit or 0.0,
            "company_id": wcia.id,
            "date_planned": suge.fecha_prevista,
            "taxes_id": [(6, 0, company_taxes.ids)],
        }
        # v10: location_dest_id del producto (campo de modulo v10 no migrado)
        if _campo(product, "location_dest_id") and "location_dest_id" in (
            self.env["purchase.order.line"]._fields
        ):
            res["location_dest_id"] = product.location_dest_id.id
        return res
