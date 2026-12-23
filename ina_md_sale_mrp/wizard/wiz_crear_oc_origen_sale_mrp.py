# Migracion v18: wizard comentado (no se importa).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# # For copyright and license notices, see __openerp__.py file in root directory
# ##############################################################################
# from openerp import models, fields, api, exceptions, _
# import openerp.addons.decimal_precision as dp
# from datetime import datetime
# from datetime import timedelta
#
# class WizCrearOcOrigenSaleMrp(models.TransientModel):
#
#     _name = 'wiz.crear.oc.origen.sale.mrp'
#     _description = 'Crear OC desde origen'
#
#     fecha_pedido = fields.Datetime("Fecha de Pedidos",
#       default=lambda self: fields.Date.context_today(self) )
#
#
#     @api.multi
#     def action_crear_oc(self):
# # @@@o@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@22
#
#        active_ids=self.env.context.get('active_ids',[])
#
#        w_aviso=False
#        for suge in self.env['sale.mrp.sugerencia.compra.origen'].browse(self.env.context.get('active_ids')):
#
#             if suge.partner_id.purchase_warn_msg:
#                w_aviso = suge.partner_id.name.strip() + " : \n\n" + suge.partner_id.purchase_warn_msg
#
#             wcia_id = self.env.ref('base.main_company')
#
#             if suge.state=='cancelado' or suge.state=='realizado':
#                continue
#             if not suge.partner_id:
#                raise exceptions.Warning(_( 'La sugerencia de (%s) no tiene Proveedor' % (suge.product_id.name) ))
#                continue
#             if suge.product_id.bloqueado_sugerencia:
#                raise exceptions.Warning(_( 'La sugerencia de (%s) esta bloqueada para sugerencia, debe hacerla manual.' % (suge.product_id.default_code + " "+ suge.partner_id.name) ))
#                continue
#
# #           fpos = self.env['account.fiscal.position'].with_context(company_id=self.company_id.id).get_fiscal_position(self.partner_id.id)
# #           self = self.with_context(force_company=company.id, company_id=company.id)
#
#             PurchaseOrder = self.env['purchase.order']
#             PurchaseOrderLine = self.env['purchase.order.line']
#
#
#             w_usuario=self.env.user.id
#
#
# # Ver si existe pedido para ese proveed en esa semana
# #           cond = [ ('partner_id','=',wprov.id),('state','=','draft'),('date_planned','>=',f_ini),('date_planned','<=',f_fin)  ]
# #           pedidos_ids=PurchaseOrderLine.search( cond, limit=1)
#
#             cond = [ ('partner_id','=',suge.partner_id.id),('state','=','draft'),('semana_entrega','=',suge.semana_entrega),('create_uid','=',w_usuario)  ]
#             pedidos_ids=PurchaseOrder.search( cond, limit=1)
#
#             if pedidos_ids:   # Encontrado pedido
#                cond = [('order_id','=',pedidos_ids.id),('product_id','=',suge.product_id.id  ) ]
#                pedidos_ref_ids=PurchaseOrderLine.search( cond, limit=1)
#                if pedidos_ref_ids:   # Encontrada linea del pedido con la misma referencia, modificamos la cantidad
#                   nueva_cantidad=pedidos_ref_ids.product_qty + suge.cantidad
#                   val={'product_qty':nueva_cantidad,'price_unit':suge.precio_unit }
#                   pedidos_ref_ids.write(val)   # regrabamos la cantidad
#                else:  # no hemos encontrado ninguna referencia en este pedido.
#                   po_line_vals = self._prepare_purchase_order_line_data(suge, pedidos_ids.id, wcia_id)
#                   PurchaseOrderLine.create(po_line_vals)
#             else: # no hemos encontrado pedidos
#                po_vals = self._prepare_purchase_order_data(suge, wcia_id, suge.partner_id)
#                orden_compra = PurchaseOrder.create(po_vals[0])
#
#                po_line_vals = self._prepare_purchase_order_line_data(suge, orden_compra.id, wcia_id)
#                PurchaseOrderLine.create(po_line_vals)
#
# # Grabo estado a realiado
#             val_sug={'state':'realizado' }
#             suge.write(val_sug)   # regrabamos el estado
#
#        if w_aviso:
#           w_mensaje=w_aviso
#           message_id = self.env['ina.mensaje.wizard'].create({'mensaje': _('%s' % (w_mensaje) )})
#           return {
#                'name': _('ATENCION'),
#                'type': 'ir.actions.act_window',
#                'view_mode': 'form',
#                'res_model': 'ina.mensaje.wizard',
#                # pasa el id
#                'res_id': message_id.id,
#                'target': 'new'
#            }
#        else:
#           return True
#
#     @api.one
#     def _prepare_purchase_order_data(self, suge, wcia,wprov):
#
#         PurchaseOrder = self.env['purchase.order']
#
#         walmacen=self.env['stock.warehouse'].search([], limit=1).id
#         if not walmacen:
#             raise exceptions.Warning(_( 'Configure correctamente el almacen.' ))
#
#         picking_type_id = self.env['stock.picking.type'].search([
#             ('code', '=', 'incoming'), ('warehouse_id', '=', walmacen)
#         ], limit=1)
#         if not picking_type_id:
#             picking_type_id = PurchaseOrder.sudo()._default_picking_type()
#
# #       origen="MRP-"+str(self.fecha_pedido)+" Año:"+str(suge.ano)+" Sem:"+str(suge.semana)
#         hoy=datetime.now().strftime("%d/%m/%Y")
#         w_a=hoy[6:10]
#         w_m=hoy[3:5]
#         w_d=hoy[0:2]
#         origen="MRP-"+str(w_d)+"/"+str(w_m)+"/"+str(w_a)+ " Año:"+str(suge.ano)+" Sem:"+str(suge.semana)
#
#
#         res = {
#             'name': self.env['ir.sequence'].sudo().next_by_code('purchase.order'),
#             'origin': origen,
#             'partner_id': wprov.id,
#             'picking_type_id': picking_type_id.id,
#             'date_order': self.fecha_pedido,
#             'company_id': wcia.id,
#             'fiscal_position_id': wprov.property_account_position_id.id,
#             'payment_term_id': wprov.property_supplier_payment_term_id.id,
#             'autorizacion_solicitud':True,
#             'contabilizado_solicitud':True,
#             'semana_entrega':suge.semana_entrega,
# #           'auto_generated': True,
# #           'auto_sale_order_id': self.id,
# #           'partner_ref': self.name,
#
# #           'currency_id': self.currency_id.id
#         }
#         return res
#
#     @api.model
#     def _prepare_purchase_order_line_data(self, suge, orden_compra, wcia):
#         wcant=suge.cantidad
#         wprec=suge.precio_unit
#
# #       hoy=fields.datetime.now()
# #       wfec_previs=hoy+timedelta(suge.dias)
#
#         # computing Default taxes of so_line. It may not affect because of parallel company relation
#         taxes = suge.product_id.supplier_taxes_id
#
#         # fetch taxes by company
#         company_taxes = [tax_rec.id for tax_rec in taxes if tax_rec.company_id.id == wcia.id]
#         w_name=suge.product_id.name if suge.product_id.name else ""
#
#         d=str(suge.ano)+"-W"+str(suge.semana_entrega)
#         pre=datetime.strptime(d + '-1', "%Y-W%W-%w")
#         vie=datetime.strptime( ( str(pre.strftime('%Y'))+"-W"+str(pre.strftime('%W')) )+'-5', "%Y-W%W-%w")  # saco el lunes de la fecha nec
#
#
#         if suge.product_id.description_purchase:
#            w_name+="\n"
#            w_name+=suge.product_id.description_purchase
#         return {
#             'name': w_name,
#             'order_id': orden_compra,
#             'product_qty': wcant,
#             'product_id': suge.product_id and suge.product_id.id or False,
#             'product_uom': suge.product_id and suge.product_id.uom_po_id.id ,
#             'price_unit': wprec or 0.0,
#             'company_id': wcia.id,
#             'date_planned': vie,
#             'location_dest_id':suge.product_id and suge.product_id.location_dest_id.id or False,
#             'taxes_id': [(6, 0, company_taxes)],
#         }
#
#
#
# #******************************************************************************************************************************
#
