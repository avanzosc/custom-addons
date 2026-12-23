# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
from odoo import _, fields, models


class WizCrearSubconSaleMrp(models.TransientModel):
    _name = "wiz.crear.subcon.sale.mrp"
    _description = "Crear Subcon"

    fecha_pedido = fields.Date(
        "Fecha de Orden", default=lambda self: fields.Date.context_today(self)
    )

    def action_crear_subcon(self):
        for suge in self.env["sale.mrp.sugerencia.subcon"].browse(
            self.env.context.get("active_ids")
        ):
            if suge.state == "cancelado" or suge.state == "realizado":
                continue
            # if not wprov:
            # raise UserError(_( 'La sugerencia de (%s) no tiene Proveedor' % (wnombre_prod) ))
            # continue

            sub_obj = self.env["order.subcontrata"]

            # -----------------------------------------------------
            origen = (
                "MRP-"
                + str(self.fecha_pedido)
                + " Año:"
                + str(suge.ano)
                + " Sem:"
                + str(suge.semana)
            )
            val = {
                "state": "draft",
                "product_id": suge.product_id.id,
                "cantidad": suge.cantidad if suge.cantidad > 0 else 1,
                "location_id": suge.product_id.product_tmpl_id.ubicacion_salida_id.id
                if suge.product_id.product_tmpl_id.ubicacion_salida_id
                else False,
                "location_entrada_id": suge.product_id.product_tmpl_id.ubicacion_entrada_sub_id.id
                if suge.product_id.product_tmpl_id.ubicacion_entrada_sub_id
                else False,
                "date": self.fecha_pedido,
                "origen": origen,
            }
            sub_id = sub_obj.create(val)
            sub_id.action_crear_linea()

            val_sug = {"state": "realizado"}
            suge.write(val_sug)  # regrabamos el estado

        w_domain = [("state", "=", "draft")]
        return {
            "name": _("Subcontratacion Borrador"),
            "type": "ir.actions.act_window",
            "view_mode": "list,form",
            "domain": w_domain,
            "res_model": "order.subcontrata",
        }
