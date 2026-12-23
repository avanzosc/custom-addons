# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
from odoo import api, fields, models

# Migracion v18: solo se migran campos nuevos (con sus computes y busquedas).
# El resto de la logica v10 queda comentada.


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


# Migracion v18: la clase ProductProduct solo sobrescribia _purchase_count,
# se deja comentada entera.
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


# --- Codigo v10 comentado (models/purchase_campos.py l.103-367) ---
#     @api.model
#     def create(self, vals):
#         if vals.get('price_unit') == 0:
#            raise exceptions.Warning(
#                  _("El precio unitario no puede ser 0." ))
#
# #       vals['fecha_confirmada'] = vals.get('date_planned')
#         if vals.get('fecha_confirmada'):
#            vals['date_planned'] = vals.get('fecha_confirmada')
#
#         return super(PurchaseOrderLine, self).create(vals)
#
#     @api.model
#     def write(self, vals):
#         if 'price_unit' in vals and vals.get('price_unit') == 0:   # miramos si viene el campo modificado "actual" y si el valor es True
#            raise exceptions.Warning(
#                  _("El precio unitario no puede ser 0." ))
#
#         if 'price_unit' in vals:
#            w_precio=vals.get('price_unit')
#            for r in self.move_ids:
#              r.price_unit = w_precio # cambio el precio en los movimientos
#              for s in r.quant_ids:
#                  s.cost = w_precio   # cambio el precio en la cantidad de stock
#
#         # Update expectged date of corresponding moves
#         if 'fecha_confirmada' in vals and   vals.get('fecha_confirmada'):
#             self.env['stock.move'].search([
#                 ('purchase_line_id', 'in', self.ids), ('state', '!=', 'done')
#             ]).write({'date_expected': vals['fecha_confirmada']})
#
#             t_lineas=[]
#
#             w_f1=self.fecha_confirmada[:10] if self.fecha_confirmada else " "
#             w_f2=vals.get('fecha_confirmada')
#
#             cuerpo="Fecha confirmada " +w_f1+" ---> "+w_f2
#             mensaje={
#                     'body':cuerpo,
#                     'message_type':'comment',
#                     'model':'purchase.order',
#                     'record_name':self.order_id.name,
#                     }
#             t_lineas +=[( 0, 0, mensaje )]
#             self.order_id.write({ 'message_ids':t_lineas } )
#
#         res = super(PurchaseOrderLine, self).write(vals)               #grabamos con super
#         return res
#
#     @api.multi
#     def boton_archiva_oc(self):
#         self.ensure_one() #Rodrigo
#         '''
#         active_ids=self.env.context.get('active_ids',[])
#         if len(active_ids) > 1:
#             raise exceptions.ValidationError(_('Debe marcar solamente 1 linea y archivara el pedido completo'))
#         return False
#             '''
#         return {
#             'type': 'ir.actions.act_window',
#             'res_model': 'confirm.archiva.wizard',
#             'view_mode': 'form',
#             'target': 'new',
#             'view_id': self.env.ref('ina_md_purchase_campos.view_confirm_archiva_wizard_form').id,
#             'context': {
#                 'default_line_id': self.id
#             },
#         }
#
#         '''
#         oc_ids= self.env['purchase.order.line'].browse(self.env.context.get('active_ids'))
#
#         if oc_ids.order_id.state=="done":
#            raise exceptions.Warning(
#                  _("Ya esta archivada la %s" %oc_ids.order_id.name ))
#         if oc_ids.order_id.state=="cancel":
#            raise exceptions.Warning(
#                  _("Esta cancelada la %s " %oc_ids.order_id.name ))
#
# # #### Anulo lo siguiente, porque ahora cancelare los movimientos y el stock picking   03-06-2020
# #       for lin in oc_ids.order_id.order_line:
# #         for move in lin.move_ids:
# #              if move.state not pedido_reclamadoin ('done', 'cancel'):
# #                 raise exceptions.Warning(
# #                    _("Aun tiene movimientos pendientes, tienes que cancelarlos antes. %s" %oc_ids.order_id.name ))
#
#         oc_ids.order_id.write({'state':'done'})
# #
#         for p in oc_ids.order_id.picking_ids:
#            if p.state not in ('done','cancel'):
#               p.action_cancel()
# '''
#     @api.multi
#     def boton_borra_oc(self):
#
#         active_ids=self.env.context.get('active_ids',[])
#         if len(active_ids) > 1:
#             raise exceptions.ValidationError(_('Debe marcar solamente 1 linea y archivara el pedido completo'))
#             return False
#
#         oc_ids= self.env['purchase.order.line'].browse(self.env.context.get('active_ids'))
#
#         if oc_ids.qty_received>0:
#            raise exceptions.Warning(
#                  _("Esta linea tiene cantidad recibida, no se puede borrar" ))
#         if oc_ids.order_id.state=="done":
#            raise exceptions.Warning(
#                  _("Ya esta archivada la %s" %oc_ids.order_id.name ))
#         if oc_ids.order_id.state == "cancel":
#            raise exceptions.Warning(
#                  _("Esta cancelada la %s " %oc_ids.order_id.name ))
#
# #       for p in oc_ids.move_ids:
# #           if p.state == 'done':
# #              raise UserError('No puedes Borrar esta linea, Tiene movimientos de existencias en estado Hecho .')
# #           else:
# #              p.filtered(lambda r: r.state != 'cancel').action_cancel()
#         for p in oc_ids.move_ids:
#             if p.state == 'done':
#                raise UserError('No puedes Borrar esta linea, Tiene movimientos de existencias en estado Hecho .')
#             else:
#                revision_obj = self.env['purchase.revision']
#                revision_values = {
#                    'purchase_link_id': oc_ids.order_id.id,
#                    'name': oc_ids.order_id.name,
#                    'quotation_date': oc_ids.order_id.date_order,
#                    'revision': oc_ids.order_id.revision,
#                    'amount_untaxed': oc_ids.order_id.amount_untaxed,
#                    'amount_tax': oc_ids.order_id.amount_tax,
#                    'amount_total': oc_ids.order_id.amount_total,
#                    'currency_id': oc_ids.order_id.currency_id.id,
#                    'revision_date': datetime.today(),
#                    'purchase_revision_line': [],
#                }
#                revision_lines_values = []
#                for i in oc_ids.order_id.order_line:
#                    revision_lines_values.append((0, 0, {
#                        'product_id': i.product_id.id,
#                        'purchase_revision_id': oc_ids.order_id.revision,
#                        'product_uom_qty': i.product_qty,
#                        'product_uom': i.product_uom.id,
#                        'unit_price': i.price_unit,
#                        'subtotal': i.price_subtotal,
#                    }))
#                revision_values['purchase_revision_line'] = revision_lines_values
#                revision_obj.create(revision_values)
#                revision = oc_ids.order_id.revision + 1
#                oc_ids.order_id.write({'revision': revision})
#
#                for s in p.linked_move_operation_ids:
#                    if s.operation_id.picking_id.state != 'done':
# #                     s.operation_id.unlink()
#                       s.operation_id.write({'product_qty':0})
#
#                p.filtered(lambda r: r.state != 'cancel').action_cancel()
#                self._cr.execute("UPDATE purchase_order_line  set product_qty=0 where id=%s " %(oc_ids.id) )
#                oc_ids.sudo().write({'name':'*** ANULADO ***'} )
#                oc_ids._compute_amount()
#
#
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
