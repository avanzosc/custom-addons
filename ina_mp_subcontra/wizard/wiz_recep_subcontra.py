# (c) 2017 Alfredo de la Fuente - AvanzOSC
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
from odoo import _, fields, models
from odoo.exceptions import UserError


class WizRecepSubcontra(models.TransientModel):
    _name = "wiz.recep.subcontra"
    _description = "Recepcion de ruta de subcontratacion"

    recibido = fields.Float(
        string="Cantidad Recibida", digits="Product Unit of Measure", default=0
    )
    deshecho = fields.Float(
        string="Cantidad Deshecho", digits="Product Unit of Measure", default=0
    )
    albaran = fields.Char(string="Albaran numero", required=True)

    def _cantidad_maxima(self, recep):
        ruta_obj = self.env["order.subcontrata.ruta"]
        if recep.secuencia > 1:
            anterior = ruta_obj.search(
                [
                    ("subcontrata_id", "=", recep.subcontrata_id.id),
                    ("secuencia", "=", recep.secuencia - 1),
                ],
                limit=1,
            )
            return anterior.recibido - recep.recibido - recep.deshecho
        return recep.inicial - recep.recibido - recep.deshecho

    def boton_recepcionar(self):  # noqa: C901
        if self.recibido < 0 or self.deshecho < 0:
            raise UserError(_("No puedes poner cantidad negativa"))
        if self.recibido == 0 and self.deshecho == 0:
            raise UserError(_("No puedes recepcionar con cantidad 0."))
        ruta_obj = self.env["order.subcontrata.ruta"]
        recep_ids = ruta_obj.browse(self.env.context.get("active_ids"))
        subcontrata = recep_ids.subcontrata_id
        rutas = ruta_obj.search(
            [("subcontrata_id", "=", subcontrata.id)], order="secuencia ASC"
        )
        w_min = rutas[:1].id
        w_max = rutas[-1:].id
        # si esta marcado agrupar_partner tengo que recorrer todas las rutas
        # del mismo partner
        if subcontrata.agrupar_partner:
            recep_ids = ruta_obj.search(
                [
                    ("subcontrata_id", "=", subcontrata.id),
                    ("partner_id", "=", recep_ids.partner_id.id),
                ],
                order="secuencia ASC",
            )
        for recep in recep_ids:
            w_cant_maxima = self._cantidad_maxima(recep)
            if (self.recibido + self.deshecho) > w_cant_maxima:
                raise UserError(
                    _(
                        "Existe algun dato erroneo y no se puede recepcionar "
                        "(maximo %s)",
                        w_cant_maxima,
                    )
                )
            if recep.id == w_min and recep.id == w_max:
                self.procesar_consumo(recep.subcontrata_id, recep)
                self.procesar_final(recep.subcontrata_id, recep)
                recep.subcontrata_id.recibido += self.recibido
            elif recep.id == w_min:
                self.procesar_consumo(recep.subcontrata_id, recep)
            elif recep.id == w_max:
                self.procesar_final(recep.subcontrata_id, recep)
                recep.subcontrata_id.recibido += self.recibido
            self.crear_historia_ruta(recep.subcontrata_id, recep)
            recep.write(
                {
                    "recibido": self.recibido + recep.recibido,
                    "deshecho": self.deshecho + recep.deshecho,
                }
            )
            recep.subcontrata_id.state = "parcial"
        # recalculo lo pendiente; si todo recibido pongo done en status
        todas = ruta_obj.search([("subcontrata_id", "=", subcontrata.id)])
        todas.invalidate_recordset(["pendiente"])
        if not any(r.pendiente > 0 for r in todas):
            subcontrata.state = "done"
            if subcontrata.coste_unitario:
                w_precio_medio1 = (
                    subcontrata.coste_unitario * subcontrata.recibido
                ) + (
                    (subcontrata.stock_real - subcontrata.recibido)
                    * subcontrata.product_id.standard_price
                )
                # stock_real es un related del disponible
                w_stock = subcontrata.stock_real
                if w_stock <= 0:
                    w_stock = subcontrata.recibido
                if w_stock:
                    w_precio_medio = (
                        w_precio_medio1 / w_stock
                    ) + subcontrata.coste_recargo
                    subcontrata._actualizar_coste_producto(w_precio_medio)
            subcontrata.terminado_ids.filtered(
                lambda m: m.state not in ("done", "cancel")
            )._action_cancel()
        return {"type": "ir.actions.client", "tag": "reload"}

    def crear_historia_ruta(self, sub_id, recep):
        # Creo la historia de recepciones
        self.env["order.subcontrata.ruta.historia"].create(
            {
                "subcontrata_id": sub_id.id,
                "recep_id": recep.id,
                "tarifa_sub_id": recep.tarifa_sub_id.id,
                "recibido": self.recibido,
                "q_deshecho": self.deshecho,
                "precio_partner": recep.precio_partner,
                "albaran": self.albaran,
            }
        )

    def procesar_consumo(self, sub_id, recep):
        qty_sub = self.recibido + self.deshecho
        lista_obj = self.env["order.subcontrata.lista.historia"]
        for move in sub_id.lista_material_ids:
            if move.state in ("done", "cancel"):
                continue  # los hechos paso de ellos.
            qty = qty_sub * move.cantidad_ldm
            if recep.pendiente == qty_sub:
                move._inael_action_done()
            else:
                move.dividir(qty)._inael_action_done()
            # Creo la historia de consumo
            lista_obj.create(
                {
                    "subcontrata_id": sub_id.id,
                    "product_id": move.product_id.id,
                    "consumido": qty,
                }
            )

    def procesar_final(self, sub_id, recep):
        qty = self.recibido  # no tengo en cuenta el deshecho
        for move in sub_id.terminado_ids:
            if move.state in ("done", "cancel"):
                continue  # los hechos paso de ellos.
            if move.product_uom_qty == self.recibido:
                move._inael_action_done()
            elif (
                move.product_uom_qty == (self.recibido + self.deshecho)
                and self.deshecho > 0
                and self.recibido > 0
            ):
                move.dividir(qty)._inael_action_done()
                move._action_cancel()
            elif move.product_uom_qty > self.recibido and self.recibido > 0:
                move.dividir(qty)._inael_action_done()
                if self.deshecho > 0:
                    move.write(
                        {"product_uom_qty": move.product_uom_qty - self.deshecho}
                    )
            elif move.product_uom_qty == self.deshecho and self.recibido == 0:
                move._action_cancel()
