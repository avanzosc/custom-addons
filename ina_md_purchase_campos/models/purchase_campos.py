# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    nota_pedido = fields.Text(string="Nota del Pedido")
    enviado = fields.Boolean(default=False)
    listado = fields.Boolean(default=False)
    revisar_precios = fields.Boolean(default=False, tracking=True)
    semana_entrega = fields.Integer(
        string="Sem.Entrega",
        help="Semana de entrega, se deberia crear una OC para cada semana",
    )


# Migracion v18: la clase ProductProduct sobrescribia _purchase_count, que no
# existe en v18 (el nucleo calcula purchased_product_qty con otra logica).
# Se deja comentada entera.
# --- Codigo v10 comentado (models/purchase_campos.py l.35-49) ---
# class ProductProduct(models.Model):
#     _inherit = 'product.product'
#
# # reescribimos la funcion purchase_count
#     @api.multi
#     def _purchase_count(self):
#         res = super(ProductProduct,self)._purchase_count()
#         domain = [
#             ('state', 'not in', ['cancel', 'done']),
#             ('product_id', 'in', self.mapped('id')),
#         ]
#         PurchaseOrderLines = self.env['purchase.order.line'].search(domain)
#         for product in self:
#             product.purchase_count = len(PurchaseOrderLines.filtered(lambda r: r.product_id == product).mapped('order_id'))
#
# --- Fin codigo v10 comentado ---


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    # Estados de pedido en los que una linea puede quedar pendiente de recibir
    # (v10: 'purchase' y 'revision').
    _ESTADOS_PENDIENTE = ("purchase", "revision")

    @api.depends("fecha_confirmada", "date_planned", "pendiente_oc")
    def _compute_retraso_oc(self):
        ahora = fields.Datetime.now()
        for r in self:
            fecha = r.fecha_confirmada or r.date_planned
            r.retraso_oc = bool(fecha and fecha < ahora and r.pendiente_oc)

    # qty_received se calcula en el modulo purchase del nucleo
    @api.depends("product_qty", "qty_received", "order_id.state")
    def _compute_pendiente_oc(self):
        for r in self:
            r.pendiente_oc = (
                r.qty_received < r.product_qty
                and r.order_id.state in self._ESTADOS_PENDIENTE
            )

    @api.depends("product_qty", "qty_received", "order_id.state")
    def _compute_parciales_oc(self):
        for r in self:
            r.parciales_oc = (
                r.qty_received > 0
                and r.qty_received < r.product_qty
                and r.order_id.state not in ("done", "cancel")
            )

    def _lineas_pendientes(self):
        candidatas = self.search([("order_id.state", "in", self._ESTADOS_PENDIENTE)])
        return candidatas.filtered("pendiente_oc")

    @api.model
    def _dominio_busqueda(self, recs, operator, value):
        positivo = (operator == "=" and value) or (operator == "!=" and not value)
        return [("id", "in" if positivo else "not in", recs.ids)]

    @api.model
    def _search_retraso_oc(self, operator, value):
        recs = self._lineas_pendientes().filtered("retraso_oc")
        return self._dominio_busqueda(recs, operator, value)

    @api.model
    def _search_pendiente_oc(self, operator, value):
        return self._dominio_busqueda(self._lineas_pendientes(), operator, value)

    fecha_confirmada = fields.Datetime()
    retraso_oc = fields.Boolean(
        string="Retrasado",
        compute="_compute_retraso_oc",
        search="_search_retraso_oc",
    )
    pendiente_oc = fields.Boolean(
        string="Pendiente",
        compute="_compute_pendiente_oc",
        search="_search_pendiente_oc",
    )
    default_code = fields.Char(string="Referencia", related="product_id.default_code")
    estado = fields.Selection(string="Estado", related="order_id.state")
    parciales_oc = fields.Boolean(
        string="Parciales", compute="_compute_parciales_oc", store=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("display_type") and vals.get("price_unit") == 0:
                raise UserError(_("El precio unitario no puede ser 0."))
            if vals.get("fecha_confirmada"):
                vals["date_planned"] = vals["fecha_confirmada"]
        return super().create(vals_list)

    def write(self, vals):
        if "price_unit" in vals and vals.get("price_unit") == 0:
            if self.filtered(lambda r: not r.display_type):
                raise UserError(_("El precio unitario no puede ser 0."))
        if "price_unit" in vals:
            # Cambio el precio en los movimientos.
            # v10 cambiaba tambien quant.cost; en v18 el coste de las
            # existencias va en las capas de valoracion y no se toca aqui.
            self.mapped("move_ids").write({"price_unit": vals["price_unit"]})
        if vals.get("fecha_confirmada"):
            nueva = fields.Datetime.to_datetime(vals["fecha_confirmada"])
            # v10 date_expected -> v18 date (fecha prevista del movimiento)
            self.env["stock.move"].search(
                [("purchase_line_id", "in", self.ids), ("state", "!=", "done")]
            ).write({"date": nueva})
            for line in self:
                anterior = (
                    fields.Date.to_string(line.fecha_confirmada)
                    if line.fecha_confirmada
                    else " "
                )
                line.order_id.message_post(
                    body=_(
                        "Fecha confirmada %(old)s ---> %(new)s",
                        old=anterior,
                        new=fields.Date.to_string(nueva),
                    )
                )
        return super().write(vals)

    def boton_archiva_oc(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Confirmar Archivado"),
            "res_model": "confirm.archiva.wizard",
            "view_mode": "form",
            "target": "new",
            "view_id": self.env.ref(
                "ina_md_purchase_campos.view_confirm_archiva_wizard_form"
            ).id,
            "context": {"default_line_id": self.id},
        }

    def boton_borra_oc(self):
        if len(self) > 1:
            raise ValidationError(
                _("Debe marcar solamente 1 linea y archivara el pedido completo")
            )
        line = self
        order = line.order_id
        if line.qty_received > 0:
            raise UserError(_("Esta linea tiene cantidad recibida, no se puede borrar"))
        if order.state == "done":
            raise UserError(_("Ya esta archivada la %s", order.name))
        if order.state == "cancel":
            raise UserError(_("Esta cancelada la %s ", order.name))
        for move in line.move_ids:
            if move.state == "done":
                raise UserError(
                    _(
                        "No puedes Borrar esta linea, Tiene movimientos de "
                        "existencias en estado Hecho ."
                    )
                )
        # v10 guardaba una revision del pedido (modelo purchase.revision, de
        # otro modulo). Solo se hace si ese modelo existe en la base de datos.
        if "purchase.revision" in self.env and "revision" in order._fields:
            self._crear_revision_oc(order)
        # v10 ponia a 0 las operaciones de albaran (linked_move_operation_ids,
        # no existen en v18); ahora se cancelan los movimientos.
        line.move_ids.filtered(lambda r: r.state != "cancel")._action_cancel()
        line.sudo().write({"product_qty": 0, "name": "*** ANULADO ***"})

    def _crear_revision_oc(self, order):
        revision_lines_values = [
            (
                0,
                0,
                {
                    "product_id": i.product_id.id,
                    "purchase_revision_id": order.revision,
                    "product_uom_qty": i.product_qty,
                    "product_uom": i.product_uom.id,
                    "unit_price": i.price_unit,
                    "subtotal": i.price_subtotal,
                },
            )
            for i in order.order_line
        ]
        self.env["purchase.revision"].create(
            {
                "purchase_link_id": order.id,
                "name": order.name,
                "quotation_date": order.date_order,
                "revision": order.revision,
                "amount_untaxed": order.amount_untaxed,
                "amount_tax": order.amount_tax,
                "amount_total": order.amount_total,
                "currency_id": order.currency_id.id,
                "revision_date": fields.Datetime.now(),
                "purchase_revision_line": revision_lines_values,
            }
        )
        order.write({"revision": order.revision + 1})


# Migracion v18: procesar_oc se deja comentado. Es codigo copiado de la
# subcontratacion que usa campos que no existen en purchase.order.line
# (recibido, deshecho) y no se llama desde ningun sitio.
# _prepare_stock_moves se deja comentado: era la copia del metodo del nucleo
# v10 basada en procurement.order, que no existe en v18; el nucleo v18
# (purchase_stock) ya prepara los movimientos.
# --- Codigo v10 comentado (models/purchase_campos.py l.273-367) ---
#     @api.one
#     def procesar_oc(self, sub_id, recep ):  # tipo=1 para consumir  tipo=2 para alta en inventario producto fabricado
#         qty_sub = self.recibido  # no tengo en cuenta el deshecho
#
#         for move in sub_id.terminado_ids:
#             if move.state in ('done', 'cancel'):
#                continue   # los hechos paso de ellos.
#
#             qty = qty_sub
#             if move.product_uom_qty==self.recibido:
#                move.action_done()
#             elif move.product_uom_qty==(self.recibido + self.deshecho) and self.deshecho>0 and self.recibido>0:
#                nuevo_move=move.dividir(qty)
#                nuevo_move.action_done()
#                move.action_cancel()
#             elif move.product_uom_qty>(self.recibido) and self.recibido>0:
#                nuevo_move=move.dividir(qty)
#                nuevo_move.action_done()
#                if self.deshecho>0:
#                   move.write({'product_uom_qty':move.product_uom_qty - self.deshecho})
#             elif move.product_uom_qty==self.deshecho and self.recibido==0:
#                move.action_cancel()
#             #elif move.product_uom_qty>self.deshecho and self.recibido==0:
#                #move.action_cancel()
#             else:
#                sw=0
#
#         #for move in sub_id.terminado_ids:
#             #print "ID del mov=%s" %(move.id)
#             #move.dividir(qty)
#
#     #@api.one
#     #def _process(self, sub_id, tipo):  # tipo=1 para consumir  tipo=2 para alta en inventario producto fabricado
#         #print "#####################"
#         #print "  sub_id=%s recibido=%s" %( sub_id.id, self.recibido )
#
#         #moves_to_delete = sub_id.lista_material_ids
#         ##moves_to_delete = sub_id.lista_material_ids.filtered(lambda o: o.qty_done <= 0)
#         ##for pack in self.pick_id.sub_id.lista_matterial_ids - operations_to_delete:
#             ##pack.product_qty = pack.qty_done
#         #moves_to_delete.unlink()
#         ##self.pick_id.do_transfer()
#
#
#
#     @api.multi
#     def _prepare_stock_moves(self, picking):
#         """ Prepare the stock moves data for one order line. This function returns a list of
#         dictionary ready to be used in stock.move's create()
#         """
#         self.ensure_one()
#         res = []
#         if self.product_id.type not in ['product', 'consu']:
#             return res
#         qty = 0.0
#         price_unit = self._get_stock_move_price_unit()
#         for move in self.move_ids.filtered(lambda x: x.state != 'cancel'):
#             qty += move.product_qty
#
#         template = {
#             'name': self.name or '',
#             'product_id': self.product_id.id,
#             'product_uom': self.product_uom.id,
#             'date': self.order_id.date_order,
#             'date_expected': self.date_planned,
#             'location_id': self.order_id.partner_id.property_stock_supplier.id,
#             'location_dest_id': self.order_id._get_destination_location(),
#             'picking_id': picking.id,
#             'partner_id': self.order_id.dest_address_id.id,
#             'move_dest_id': False,
#             'state': 'draft',
#             'purchase_line_id': self.id,
#             'company_id': self.order_id.company_id.id,
#             'price_unit': price_unit,
#             'picking_type_id': self.order_id.picking_type_id.id,
#             'group_id': self.order_id.group_id.id,
#             'procurement_id': False,
#             'origin': self.order_id.name,
#             'route_ids': self.order_id.picking_type_id.warehouse_id and [(6, 0, [x.id for x in self.order_id.picking_type_id.warehouse_id.route_ids])] or [],
#             'warehouse_id': self.order_id.picking_type_id.warehouse_id.id,
#         }
#         # Fullfill all related procurements with this po line
#         diff_quantity = self.product_qty - qty
#
#         for procurement in self.procurement_ids.filtered(lambda p: p.state != 'cancel'):
#             # If the procurement has some moves already, we should deduct their quantity
#             sum_existing_moves = sum(x.product_qty for x in procurement.move_ids if x.state != 'cancel')
#             existing_proc_qty = procurement.product_id.uom_id._compute_quantity(sum_existing_moves, procurement.product_uom)
#             procurement_qty = procurement.product_uom._compute_quantity(procurement.product_qty, self.product_uom) - existing_proc_qty
#             if float_compare(procurement_qty, 0.0, precision_rounding=procurement.product_uom.rounding) > 0 and float_compare(diff_quantity, 0.0, precision_rounding=self.product_uom.rounding) > 0:
#                 tmp = template.copy()
#                 tmp.update({
#                     'product_uom_qty': min(procurement_qty, diff_quantity),
#                     'move_dest_id': procurement.move_dest_id.id,  # move destination is same as procurement destination
#                     'procurement_id': procurement.id,
#                     'propagate': procurement.rule_id.propagate,
#                 })
#                 res.append(tmp)
#                 diff_quantity -= min(procurement_qty, diff_quantity)
#         if float_compare(diff_quantity, 0.0,  precision_rounding=self.product_uom.rounding) > 0:
#             template['product_uom_qty'] = diff_quantity
#             res.append(template)
#
#         return res
#
# --- Fin codigo v10 comentado ---
