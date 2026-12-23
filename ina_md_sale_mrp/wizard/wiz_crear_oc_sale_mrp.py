# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class WizCrearOcSaleMrp(models.TransientModel):
    _name = "wiz.crear.oc.sale.mrp"
    _description = "Crear OC"

    _modelo_sugerencia = "sale.mrp.sugerencia.compra"

    fecha_pedido = fields.Datetime(
        string="Fecha de Pedidos",
        default=lambda self: fields.Date.context_today(self),
    )

    def action_crear_oc(self):  # noqa: C901
        w_aviso = False
        purchase_obj = self.env["purchase.order"]
        line_obj = self.env["purchase.order.line"]
        wcia_id = self.env.ref("base.main_company")
        for suge in self.env[self._modelo_sugerencia].browse(
            self.env.context.get("active_ids")
        ):
            if suge.partner_id.purchase_warn_msg:
                w_aviso = (
                    suge.partner_id.name.strip()
                    + " : \n\n"
                    + suge.partner_id.purchase_warn_msg
                )
            if suge.state in ("cancelado", "realizado"):
                continue
            if not suge.partner_id:
                raise UserError(
                    _("La sugerencia de (%s) no tiene Proveedor", suge.product_id.name)
                )
            if (
                "bloqueado_sugerencia" in suge.product_id._fields
                and suge.product_id.bloqueado_sugerencia
            ):
                raise UserError(
                    _(
                        "La sugerencia de (%s) esta bloqueada para sugerencia, "
                        "debe hacerla manual.",
                        f"{suge.product_id.default_code} {suge.partner_id.name}",
                    )
                )
            # Ver si existe pedido para ese proveedor en esa semana
            pedido = purchase_obj.search(
                [
                    ("partner_id", "=", suge.partner_id.id),
                    ("state", "=", "draft"),
                    ("semana_entrega", "=", suge.semana_entrega),
                    ("create_uid", "=", self.env.user.id),
                ],
                limit=1,
            )
            if pedido:  # Encontrado pedido
                linea = line_obj.search(
                    [
                        ("order_id", "=", pedido.id),
                        ("product_id", "=", suge.product_id.id),
                    ],
                    limit=1,
                )
                if linea:  # misma referencia: modificamos la cantidad
                    linea.write(
                        {
                            "product_qty": linea.product_qty + suge.cantidad,
                            "price_unit": suge.precio_unit,
                        }
                    )
                else:
                    line_obj.create(
                        self._prepare_purchase_order_line_data(suge, pedido.id, wcia_id)
                    )
            else:  # no hemos encontrado pedidos
                orden_compra = purchase_obj.create(
                    self._prepare_purchase_order_data(suge, wcia_id, suge.partner_id)
                )
                line_obj.create(
                    self._prepare_purchase_order_line_data(
                        suge, orden_compra.id, wcia_id
                    )
                )
            # Grabo estado a realizado
            suge.write({"state": "realizado"})
        if w_aviso:
            # v10 usaba ina.mensaje.wizard (modulo no migrado)
            if "ina.mensaje.wizard" in self.env:
                message = self.env["ina.mensaje.wizard"].create({"mensaje": w_aviso})
                return {
                    "name": _("ATENCION"),
                    "type": "ir.actions.act_window",
                    "view_mode": "form",
                    "res_model": "ina.mensaje.wizard",
                    "res_id": message.id,
                    "target": "new",
                }
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {"title": _("ATENCION"), "message": w_aviso, "sticky": True},
            }
        return True

    def _prepare_purchase_order_data(self, suge, wcia, wprov):
        purchase_obj = self.env["purchase.order"]
        walmacen = self.env["stock.warehouse"].search([], limit=1).id
        if not walmacen:
            raise UserError(_("Configure correctamente el almacen."))
        picking_type_id = self.env["stock.picking.type"].search(
            [("code", "=", "incoming"), ("warehouse_id", "=", walmacen)], limit=1
        )
        origen = "MRP-{} Año:{} Sem:{}".format(
            datetime.now().strftime("%d/%m/%Y"), suge.ano, suge.semana
        )
        res = {
            "name": self.env["ir.sequence"].sudo().next_by_code("purchase.order"),
            "origin": origen,
            "partner_id": wprov.id,
            "date_order": self.fecha_pedido,
            "company_id": wcia.id,
            "fiscal_position_id": wprov.property_account_position_id.id,
            "payment_term_id": wprov.property_supplier_payment_term_id.id,
            "semana_entrega": suge.semana_entrega,
        }
        if picking_type_id:
            res["picking_type_id"] = picking_type_id.id
        # v10: campos de modulos de compras v10 no migrados
        for campo in ("autorizacion_solicitud", "contabilizado_solicitud"):
            if campo in purchase_obj._fields:
                res[campo] = True
        return res

    @api.model
    def _prepare_purchase_order_line_data(self, suge, orden_compra, wcia):
        product = suge.product_id
        # Default taxes, filtrados por compania
        company_taxes = product.supplier_taxes_id.filtered(
            lambda t: t.company_id.id == wcia.id
        )
        w_name = product.name or ""
        if product.description_purchase:
            w_name += "\n" + product.description_purchase
        d = str(suge.ano) + "-W" + str(suge.semana_entrega)
        pre = datetime.strptime(d + "-1", "%Y-W%W-%w")
        # viernes de la semana de entrega
        vie = datetime.strptime(pre.strftime("%Y-W%W") + "-5", "%Y-W%W-%w")
        res = {
            "name": w_name,
            "order_id": orden_compra,
            "product_qty": suge.cantidad,
            "product_id": product.id,
            "product_uom": product.uom_po_id.id,
            "price_unit": suge.precio_unit or 0.0,
            "company_id": wcia.id,
            "date_planned": vie,
            "taxes_id": [(6, 0, company_taxes.ids)],
        }
        # v10: location_dest_id del producto (campo de modulo v10 no migrado)
        if "location_dest_id" in product._fields and "location_dest_id" in (
            self.env["purchase.order.line"]._fields
        ):
            res["location_dest_id"] = product.location_dest_id.id
        return res
