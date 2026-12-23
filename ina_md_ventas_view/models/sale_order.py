# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# Migracion v18: solo se migran los campos nuevos (con sus computes y defaults).
# El resto del codigo v10 queda comentado.
from odoo import _, api, fields, models
from odoo.exceptions import UserError

# --- Codigo v10 comentado (models/sale_order.py l.8-10) ---
# from odoo import api, exceptions, fields, models, _
# from datetime import datetime,timedelta
# from odoo.exceptions import Warning as UserError
# --- Fin codigo v10 comentado ---


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.depends("fecha_confirmada")
    def _compute_semana(self):
        for r in self:
            r.semana = r.fecha_confirmada.isocalendar()[1] if r.fecha_confirmada else 0

    # requested_date (de sale_order_dates v10) no es un campo nuevo: en v12
    # pasa a ser commitment_date ("Fecha de entrega") del modulo sale, y la
    # BD migrada ya tiene sus datos en commitment_date. Se deja comentado.
    # --- Codigo v10 comentado (models/sale_order.py l.22-30) ---
    #     requested_date = fields.Datetime('Fecha Prevista',
    #                                      help="Fecha de entrega Prevista al cliente.\n "
    #                           "Deja este campo vacio si quieres que se procese el envio "
    #                           "lo antes posible. En este caso la fecha estimada se "
    #                           "calculara utilizando el metodo por defecto, basado en "
    #                           "el tiempo de entrega del producto y los dias de seguridad "
    #                           "configurados en el sistema.", copy=True,
    #                       default=lambda self: fields.Date.context_today(self)
    #                           )
    # --- Fin codigo v10 comentado ---
    plazo_entrega = fields.Char(
        "Plazo de Entrega", help="Plazo de entrega, principalmente para ofertas"
    )
    fecha_confirmada = fields.Datetime(
        "Fecha Planificada",
        tracking=True,
        default=lambda self: fields.Date.context_today(self),
    )
    notificado_email_clien = fields.Boolean(
        "Enviado email a cliente",
        default=False,
        help="Cuando se modifica la fecha confirmada, se quitara el check",
    )
    fecha_envio_email = fields.Datetime("F. Email", copy=False)
    responsable_ventas = fields.Boolean(
        "Es Responsable de Ventas",
        default=lambda s: s._default_responsable_ventas(),
    )
    objetivo = fields.Char()
    fecha_albaran = fields.Datetime(copy=False)
    seguir_ov = fields.Boolean("Seguir OV", default=False)
    email_cliente = fields.Char()
    email_confir = fields.Boolean(
        "email Confirmar", default=False, help="Envio email Confirmacion OV"
    )
    email_actu2 = fields.Boolean(
        "email Act. 2", default=False, help="Envio email Actualizacion 2 meses"
    )
    email_actu1 = fields.Boolean(
        "email Act. 1", default=False, help="Envio email Actualizacion 1 mes"
    )
    persona_cliente = fields.Char("Persona de contacto")

    # email_contacto apunta al modelo partner.contacto, que lo crea el modulo
    # ina_mc_partner_contactos (aun no migrado a v18). Se deja comentado.
    # --- Codigo v10 comentado (models/sale_order.py l.47-47) ---
    #     email_contacto = fields.Many2one('partner.contacto', string='Email Contacto' )
    # --- Fin codigo v10 comentado ---
    semana = fields.Integer(compute="_compute_semana")

    def _default_responsable_ventas(self):
        return self.env.user.has_group("sales_team.group_sale_salesman_all_leads")

    # --- Codigo v10 comentado (models/sale_order.py l.59-119) ---
    #     @api.multi
    #     @api.onchange('partner_shipping_id', 'partner_id')
    #     def onchange_partner_shipping_id(self):
    #         super(SaleOrder, self).onchange_partner_shipping_id()
    #         if self.partner_id != self.partner_shipping_id:
    #            for r in self.partner_shipping_id.agents:
    #                if r.user_id:
    #                   self.user_id=r.user_id
    #                else:
    #                   self.user_id=self.env.user.id
    #                break
    #
    #
    #     @api.multi
    #     @api.onchange('fecha_confirmada')
    #     def onchange_fecha_confirmada(self):
    #         self.notificado_email_clien= False
    #
    #     @api.multi
    #     @api.onchange('client_order_ref')
    #     def onchange_client_order_ref(self):
    #         if self.client_order_ref:
    #            sql="select name from sale_order where client_order_ref='%s' and partner_id=%s " %(self.client_order_ref, self.partner_id.id )
    #            self.env.cr.execute(sql)
    #            res= self.env.cr.dictfetchall()
    #            for r in res:
    #                 w_nam=r['name']
    #                 raise exceptions.Warning(
    #                     _('Parece que este pedido ya existe para este cliente en la orden %s' %(w_nam) ))
    #
    #
    #     @api.model
    #     def create(self, vals):
    #
    # #       if not vals.get('requested_date'):
    # #          vals['requested_date']= fields.Date.context_today(self)
    #
    #         vals['fecha_confirmada'] = vals.get('requested_date')
    #
    #         if vals.get('requested_date') < fields.Date.context_today(self):
    #            vals['fecha_confirmada']  = vals['requested_date'] = fields.Date.context_today(self)
    #
    #         return super(SaleOrder, self).create(vals)
    #
    #     @api.multi
    #     def write(self, vals):
    #         if 'fecha_confirmada' in vals and   vals.get('fecha_confirmada') and self.procurement_group_id:
    #            move_ids=self.env['stock.move'].search([('group_id','=', self.procurement_group_id.id), ('state', '!=', 'done') ])
    #            for move in move_ids :
    #               move.write({'date_expected': vals['fecha_confirmada']})
    #         if 'requested_date' in vals and   vals.get('requested_date'):
    #             if vals['requested_date']>self.fecha_confirmada:
    #                    vals['fecha_confirmada'] = vals.get('requested_date')
    #
    #         res = super(SaleOrder, self).write(vals)               #grabamos con super
    #         return res
    #
    #     def button_seguir_ov(self):
    #         for r in self:
    #            r.seguir_ov = True
    #
    # --- Fin codigo v10 comentado ---

    def button_crear_inci(self):
        for r in self:
            if self.env["sale.order.incidencia"].search_count([("name", "=", r.id)]):
                raise UserError(_("Ya ha sido creada la incidencia "))
            self.env["sale.order.incidencia"].create({"name": r.id})

    # --- Codigo v10 comentado (models/sale_order.py l.130-171) ---
    #
    #
    #     @api.model
    #     def action_confirm(self):
    #
    #         for ov in self:
    #             ov.date_order = fields.Date.context_today(self)
    #             if ov.date_order > ov.fecha_confirmada or ov.date_order>ov.requested_date:
    #                raise exceptions.Warning(
    #                  _('Comprueba las fechas de entrega, no son correctas '))
    #             if not ov.email_contacto :
    #                raise exceptions.Warning(
    #                  _('Es obligatorio tener Email de contacto '))
    #
    #         super(SaleOrder, self).action_confirm()
    #         return True
    #
    #
    # #   def Nada_write(self, vals):
    # #       if 'fecha_confirmada' in vals and   vals.get('fecha_confirmada'):
    # #          sale_order_lines = self.filtered(lambda move: move.procurement_id.sale_line_id and move.product_id.expense_policy == 'no').mapped('procurement_id.sale_line_id')
    # #          for line in sale_order_lines:
    # #              line.qty_delivered = line._get_delivered_qty()
    #
    # #  **********************************
    # #       for move in self:
    # #           if move.picking_id and move.picking_id.group_id:
    # #               picking = move.picking_id
    # #               order = self.env['sale.order'].sudo().search([('procurement_group_id', '=', picking.group_id.id)])
    # #               picking.message_post_with_view(
    # #                   'mail.message_origin_link',
    # #                   values={'self': picking, 'origin': order},
    # #                   subtype_id=self.env.ref('mail.mt_note').id)
    # #       return result
    #
    # #           self.env['stock.move'].search([
    # #               ('group_id', 'in', self.group_id), ('state', '!=', 'done')
    # #           ]).write({'date_expected': vals['fecha_confirmada']})
    # #  **********************************
    #
    # #       res = super(SaleOrder, self).write(vals)               #grabamos con super
    # #       return res
    # --- Fin codigo v10 comentado ---


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    @api.depends("order_id.fecha_confirmada", "pendiente_ov")
    def _compute_retraso_ov(self):
        now = fields.Datetime.now()
        for r in self:
            r.retraso_ov = bool(
                r.fecha_confirmada and r.fecha_confirmada < now and r.pendiente_ov
            )

    @api.depends("product_uom_qty", "qty_delivered", "estado")
    def _compute_pendiente_ov(self):
        for r in self:
            # v10 comparaba con product_qty; en v18 sale.order.line no tiene
            # ese campo, se usa product_uom_qty.
            r.pendiente_ov = bool(
                r.qty_delivered < r.product_uom_qty
                and r.order_id.state not in ("done", "cancel")
            )

    @api.depends("product_uom_qty", "qty_delivered", "estado")
    def _compute_parciales_ov(self):
        for r in self:
            r.parciales_ov = bool(
                r.qty_delivered > 0
                and r.qty_delivered < r.product_uom_qty
                and r.order_id.state not in ("done", "cancel")
            )

    @api.depends("product_uom_qty", "qty_delivered", "discount", "price_unit", "tax_id")
    def _compute_amount_pendiente(self):
        """Subtotal (sin impuestos) de la cantidad pendiente de entregar."""
        for line in self:
            price = line.price_unit * (1 - (line.discount or 0.0) / 100.0)
            pendiente = line.product_uom_qty - line.qty_delivered
            taxes = line.tax_id.compute_all(
                price,
                line.order_id.currency_id,
                pendiente,
                product=line.product_id,
                partner=line.order_id.partner_shipping_id,
            )
            line.price_subtotal_pendiente = taxes["total_excluded"]

    fecha_confirmada = fields.Datetime(
        "Fecha Confirmada", related="order_id.fecha_confirmada", store=True
    )
    # v10: related="order_id.requested_date" -> en v18 commitment_date.
    fecha_prevista = fields.Datetime(
        "Fecha Prevista", related="order_id.commitment_date", store=True
    )
    retraso_ov = fields.Boolean("Retrasado", compute="_compute_retraso_ov", store=True)
    pendiente_ov = fields.Boolean(
        "Pendiente", compute="_compute_pendiente_ov", store=True
    )
    default_code = fields.Char("Referencia", related="product_id.default_code")
    estado = fields.Selection(string="Estado", related="order_id.state", store=True)
    parciales_ov = fields.Boolean(
        "Parciales", compute="_compute_parciales_ov", store=True
    )
    unidad_embalaje = fields.Integer(
        "Unidad de Embalaje", related="product_id.unidad_embalaje"
    )
    price_subtotal_pendiente = fields.Monetary(
        compute="_compute_amount_pendiente",
        string="Subtotal Pte.",
        readonly=True,
        store=True,
    )

    # --- Codigo v10 comentado (models/sale_order.py l.224-478) ---
    #
    #     @api.model
    #     def create(self, vals):
    #         if vals.get('price_unit') == 0:
    #            raise exceptions.Warning(
    #                  _("El precio unitario no puede ser 0." ))
    #
    #         return super(SaleOrderLine, self).create(vals)
    #
    #     @api.model
    #     def write(self, vals):
    #         if 'price_unit' in vals and vals.get('price_unit') == 0:   # miramos si viene el campo modificado "actual" y si el valor es True
    #            raise exceptions.Warning(
    #                  _("El precio unitario no puede ser 0." ))
    #
    #         res = super(SaleOrderLine, self).write(vals)               #grabamos con super
    #         return res
    #
    #     @api.multi
    #     def boton_archiva_ov(self):
    #
    #         ov_ids= self.env['sale.order.line'].browse(self.env.context.get('active_ids'))
    #         for r in ov_ids:
    #
    #             if r.order_id.state=="done":
    #                continue
    #             if r.order_id.state=="cancel":
    #                continue
    #             if r.order_id.invoice_status== 'to invoice':
    #                raise UserError('No puedes Archivar un pedido pendiente de Facturar.')
    #
    #             r.order_id.write({'state':'done'})
    #             for p in r.order_id.picking_ids:
    #                if p.state not in ('done','cancel'):
    #                   p.action_cancel()
    #
    #     @api.multi
    #     def boton_archiva_ov_OLD(self):
    #
    #         active_ids=self.env.context.get('active_ids',[])
    #         if len(active_ids) > 1:
    #             raise exceptions.ValidationError(_('Debe marcar solamente 1 linea y archivara el pedido completo'))
    #             return False
    #
    #         ov_ids= self.env['sale.order.line'].browse(self.env.context.get('active_ids'))
    #
    #         if ov_ids.order_id.state=="done":
    #            raise exceptions.Warning(
    #                  _("Ya esta archivada la %s" %ov_ids.order_id.name ))
    #         if ov_ids.order_id.state=="cancel":
    #            raise exceptions.Warning(
    #                  _("Esta cancelada la %s " %ov_ids.order_id.name ))
    #         if ov_ids.order_id.invoice_status== 'to invoice':
    #            raise UserError('No puedes Archivar un pedido pendiente de Facturar.')
    #
    # # #### Anulo lo siguiente, porque ahora cancelare los movimientos y el stock picking   03-06-2020
    # #       for lin in ov_ids.order_id.order_line:
    # #         for move in lin.move_ids:
    # #              if move.state not in ('done', 'cancel'):
    # #                 raise exceptions.Warning(
    # #                    _("Aun tiene movimientos pendientes, tienes que cancelarlos antes. %s" %ov_ids.order_id.name ))
    #
    #         ov_ids.order_id.write({'state':'done'})
    # #
    #         for p in ov_ids.order_id.picking_ids:
    #            if p.state not in ('done','cancel'):
    #               p.action_cancel()
    #
    #     @api.multi
    #     def boton_borra_ov(self):
    #
    #         active_ids=self.env.context.get('active_ids',[])
    #         if len(active_ids) > 1:
    #             raise exceptions.ValidationError(_('Debe marcar solamente 1 linea'))
    #             return False
    #
    #         ov_ids= self.env['sale.order.line'].browse(self.env.context.get('active_ids'))
    #
    #         if ov_ids.qty_delivered>0:
    #            raise exceptions.Warning(
    #                  _("Esta linea tiene cantidad recibida, no se puede borrar" ))
    #
    #         if not ov_ids.procurement_ids.move_ids:  # NO tiene movimientos de stock
    #            revision_obj = self.env['sale.revision']
    #            revision_values = {
    #                    'sale_link_id': ov_ids.order_id.id,
    #                    'name': ov_ids.order_id.name,
    #                    'quotation_date': ov_ids.order_id.date_order,
    #                    'revision': ov_ids.order_id.revision,
    #                    'amount_untaxed': ov_ids.order_id.amount_untaxed,
    #                    'amount_tax': ov_ids.order_id.amount_tax,
    #                    'amount_total': ov_ids.order_id.amount_total,
    #                    'currency_id': ov_ids.order_id.currency_id.id,
    #                    'revision_date': datetime.today(),
    #                    'sale_revision_line': [],
    #                }
    #            revision_lines_values = []
    #            for i in ov_ids.order_id.order_line:
    #                  revision_lines_values.append((0, 0, {
    #                        'product_id': i.product_id.id,
    #                        'sale_revision_id': ov_ids.order_id.revision,
    #                        'product_uom_qty': i.product_qty,
    #                        'product_uom': i.product_uom.id,
    #                        'unit_price': i.price_unit,
    #                        'subtotal': i.price_subtotal,
    #                        'discount': i.discount,
    #                  }))
    #            revision_values['sale_revision_line'] = revision_lines_values
    #            revision_obj.create(revision_values)
    #            revision = ov_ids.order_id.revision + 1
    #            ov_ids.order_id.write({'revision': revision})
    #
    #            self._cr.execute("DELETE from sale_order_line where id=%s " %(ov_ids.id) )
    #
    #            return True
    #
    #         if ov_ids.order_id.state=="done":
    #            raise exceptions.Warning(
    #                  _("Ya esta archivada la %s" %ov_ids.order_id.name ))
    #         if ov_ids.order_id.state == "cancel":
    #            raise exceptions.Warning(
    #                  _("Esta cancelada la %s " %ov_ids.order_id.name ))
    #
    #         for p in ov_ids.procurement_ids.move_ids:
    #             if p.state == 'done':
    #                raise UserError('No puedes Borrar esta linea, Tiene movimientos de existencias en estado Hecho .')
    #             else:
    #                revision_obj = self.env['sale.revision']
    #                revision_values = {
    #                    'sale_link_id': ov_ids.order_id.id,
    #                    'name': ov_ids.order_id.name,
    #                    'quotation_date': ov_ids.order_id.date_order,
    #                    'revision': ov_ids.order_id.revision,
    #                    'amount_untaxed': ov_ids.order_id.amount_untaxed,
    #                    'amount_tax': ov_ids.order_id.amount_tax,
    #                    'amount_total': ov_ids.order_id.amount_total,
    #                    'currency_id': ov_ids.order_id.currency_id.id,
    #                    'revision_date': datetime.today(),
    #                    'sale_revision_line': [],
    #                }
    #                revision_lines_values = []
    #                for i in ov_ids.order_id.order_line:
    #                    revision_lines_values.append((0, 0, {
    #                        'product_id': i.product_id.id,
    #                        'sale_revision_id': ov_ids.order_id.revision,
    #                        'product_uom_qty': i.product_qty,
    #                        'product_uom': i.product_uom.id,
    #                        'unit_price': i.price_unit,
    #                        'subtotal': i.price_subtotal,
    #                        'discount': i.discount,
    #                    }))
    #                revision_values['sale_revision_line'] = revision_lines_values
    #                revision_obj.create(revision_values)
    #                revision = ov_ids.order_id.revision + 1
    #                ov_ids.order_id.write({'revision': revision})
    #
    #                for s in p.linked_move_operation_ids:
    #                    if s.operation_id.picking_id.state != 'done':
    # #                     s.operation_id.unlink()
    #                       s.operation_id.write({'product_qty':0})
    #
    #                p.filtered(lambda r: r.state != 'cancel').action_cancel()
    #                self._cr.execute("UPDATE sale_order_line  set product_uom_qty=0 where id=%s " %(ov_ids.id) )
    #                ov_ids.sudo().write({'name':'*** ANULADO ***'} )
    #                ov_ids._compute_amount()
    #
    #
    #     @api.one
    #     def procesar_ov(self, sub_id, recep ):  # tipo=1 para consumir  tipo=2 para alta en inventario producto fabricado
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
    #             'date_expected': self.fecha_prevista,
    #             'location_id': self.order_id.partner_id.property_stock_supplier.id,
    #             'location_dest_id': self.order_id._get_destination_location(),
    #             'picking_id': picking.id,
    #             'partner_id': self.order_id.dest_address_id.id,
    #             'move_dest_id': False,
    #             'state': 'draft',
    #             'sale_line_id': self.id,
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
    # --- Fin codigo v10 comentado ---
