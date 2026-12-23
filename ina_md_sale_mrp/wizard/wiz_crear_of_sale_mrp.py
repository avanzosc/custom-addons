# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
from odoo import _, fields, models
from odoo.exceptions import UserError


def _campo(record, nombre):
    """Valor de un campo que venia de modulos v10 que pueden no existir."""
    return record[nombre] if record and nombre in record._fields else False


class WizCrearOfSaleMrp(models.TransientModel):
    _name = "wiz.crear.of.sale.mrp"
    _description = "Crear OF"

    fecha_orden = fields.Date(
        string="Fecha de las Ordenes",
        default=lambda self: fields.Date.context_today(self),
    )

    def action_crear_of(self):
        # mrp_sugerencia_fabrica_of es de ina_mp_mrp_sugerido (no migrado)
        if "mrp.sugerencia.fabrica.of" in self.env:
            self.env.flush_all()
            self.env.cr.execute("DELETE FROM mrp_sugerencia_fabrica_of")
            self.env.invalidate_all()
        production_obj = self.env["mrp.production"]
        for suge in self.env["sale.mrp.sugerencia.fabrica"].browse(
            self.env.context.get("active_ids")
        ):
            if suge.state in ("cancelado", "realizado"):
                continue
            if _campo(suge.product_id, "bloqueado_sugerencia"):
                raise UserError(
                    _(
                        "La sugerencia de (%s) esta bloqueada para sugerencia, "
                        "debe hacerla manual.",
                        f"{suge.product_id.default_code} {suge.product_id.name}",
                    )
                )
            # Grabo estado a realizado
            suge.write({"state": "realizado"})
            # Creo la OF
            production_obj.create(self._prepare_purchase_order_data(suge))

    def _ubicacion(self, product, nombre):
        ubicacion = _campo(product.categ_id, nombre)
        if not ubicacion:
            ubicacion = _campo(_campo(product, "product_type"), nombre)
        return ubicacion.id if ubicacion else False

    def _prepare_purchase_order_data(self, r):
        production_obj = self.env["mrp.production"]
        product = r.product_id
        walmacen = self.env["stock.warehouse"].search([], limit=1).id
        if not walmacen:
            raise UserError(_("Configure correctamente el almacen."))
        picking_type_id = self.env["stock.picking.type"].search(
            [("code", "=", "mrp_operation"), ("warehouse_id", "=", walmacen)],
            limit=1,
        )
        if not picking_type_id:
            picking_type_id = production_obj.sudo()._get_default_picking_type_id(
                self.env.company.id
            )
            picking_type_id = self.env["stock.picking.type"].browse(picking_type_id)
        bom = product.bom_ids[:1]
        res = {
            "name": self.env["ir.sequence"].sudo().next_by_code("mrp.production"),
            "origin": "MRP-" + str(self.fecha_orden),
            "picking_type_id": picking_type_id.id,
            "product_id": product.id,
            "product_uom_id": product.uom_id.id,
            "product_qty": r.cantidad,
            "bom_id": bom.id,
            # v10: date_planned_start -> v18: date_start
            "date_start": self.fecha_orden,
        }
        # v10: ubicaciones de la categoria / tipo de producto (modulos v10)
        consumo = self._ubicacion(product, "location_consumo_id")
        destino = self._ubicacion(product, "location_pte_id")
        if consumo:
            res["location_src_id"] = consumo
        if destino:
            res["location_dest_id"] = destino
        if "revision_producto" in production_obj._fields:
            res["revision_producto"] = _campo(bom, "revision")
        return res
