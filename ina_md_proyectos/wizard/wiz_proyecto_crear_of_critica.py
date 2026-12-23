# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, fields, models
from odoo.exceptions import UserError

from .wiz_proyecto_crear_oc_critica import _campo


class WizProyectoCrearOfCritica(models.TransientModel):
    _name = "wiz.proyecto.crear.of.critica"
    _description = "Crear OF"

    fecha_orden = fields.Date(
        "Fecha de las Ordenes", default=lambda self: fields.Date.context_today(self)
    )

    def action_crear_of(self):
        production_obj = self.env["mrp.production"]
        for suge in self.env["proyecto.sugerencia.critica.fabrica"].browse(
            self.env.context.get("active_ids")
        ):
            if suge.state in ("cancelado", "realizado"):
                continue
            if _campo(suge.product_id, "bloqueado_sugerencia"):
                raise UserError(
                    _(
                        "La sugerencia de (%s) esta bloqueada para sugerencia, "
                        "debe hacerla manual.",
                        suge.product_id.default_code,
                    )
                )
            orden_fabrica = production_obj.create(
                self._prepare_purchase_order_data(suge)
            )
            suge.write({"state": "realizado"})  # regrabamos el estado
            suge.proyec_line_id.order_id = orden_fabrica.id

    def _prepare_purchase_order_data(self, r):
        production_obj = self.env["mrp.production"]
        product = r.product_id
        walmacen = self.env["stock.warehouse"].search([], limit=1).id
        if not walmacen:
            raise UserError(_("Configure correctamente el almacen."))
        picking_type = self.env["stock.picking.type"].search(
            [("code", "=", "mrp_operation"), ("warehouse_id", "=", walmacen)],
            limit=1,
        )
        bom = product.bom_ids[:1]
        res = {
            "origin": r.proyecto_id.name,
            "product_id": product.id,
            "product_uom_id": product.uom_id.id,
            "product_qty": r.cantidad,
            "bom_id": bom.id,
            # v10: date_planned_start -> v18: date_start
            "date_start": r.fecha_necesaria or fields.Datetime.now(),
        }
        if picking_type:
            res["picking_type_id"] = picking_type.id
        # v10: ubicaciones de la categoria / tipo de producto (modulos v10)
        for campo, destino in (
            ("location_consumo_id", "location_src_id"),
            ("location_pte_id", "location_dest_id"),
        ):
            ubicacion = _campo(product.categ_id, campo) or _campo(
                _campo(product, "product_type"), campo
            )
            if ubicacion:
                res[destino] = ubicacion.id
        if "revision_producto" in production_obj._fields:
            res["revision_producto"] = _campo(bom, "revision")
        return res
