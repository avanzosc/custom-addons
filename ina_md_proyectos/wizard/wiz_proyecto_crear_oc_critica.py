# Migracion v18: fichero v10 comentado (no se carga).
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
# class WizProyectoCrearOcCritica(models.TransientModel):
#
#     _name = 'wiz.proyecto.crear.oc.critica'
#     _description = 'Crear OC'
#
#     fecha_pedido = fields.Datetime("Fecha de Pedidos",
#       default=lambda self: fields.Date.context_today(self) )
#
#
#     @api.multi
#     def action_crear_oc(self):
# # @@@o@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@22
#
#         active_ids=self.env.context.get('active_ids',[])
#
#         for suge in self.env["proyecto.sugerencia.critica.compra"].browse(self.env.context.get('active_ids')):
#
#             if suge.state=='cancelado' or suge.state=='realizado':
#                continue
#             if not suge.partner_id:
#                raise exceptions.Warning(_( 'La sugerencia de (%s) no tiene Proveedor' % (suge.product_id.name) ))
#                continue
#             if suge.product_id.bloqueado_sugerencia:
#                raise exceptions.Warning(_( 'La sugerencia de (%s) esta bloqueada para sugerencia, hable con el responsable.' % (suge.product_id.default_code ) ))
#                continue
#
# #           fpos = self.env['account.fiscal.position'].with_context(company_id=self.company_id.id).get_fiscal_position(self.partner_id.id)
# #           self = self.with_context(force_company=company.id, company_id=company.id)
#
#             PurchaseOrder = self.env['purchase.order']
#             PurchaseOrderLine = self.env['purchase.order.line']
#
#
# # Ver si existe pedido para ese proveed en esa semana
#
#             cond = [ ('partner_id','=',suge.partner_id.id),('state','=','draft'),('origin','=',suge.proyecto_id.name) ]
#             pedidos_ids=PurchaseOrder.search( cond, limit=1)
#
#             if pedidos_ids:   # Encontrado pedido
#               po_line_vals = self._prepare_purchase_order_line_data(suge, pedidos_ids.id )
#               PurchaseOrderLine.create(po_line_vals)
#               orden_compra = pedidos_ids
#             else: # no hemos encontrado pedidos
#                po_vals = self._prepare_purchase_order_data(suge )
#                orden_compra = PurchaseOrder.create(po_vals[0])
#
#                po_line_vals = self._prepare_purchase_order_line_data(suge, orden_compra.id )
#                PurchaseOrderLine.create(po_line_vals)
#
# #           po_vals = self._prepare_purchase_order_data(suge )
# #           orden_compra = PurchaseOrder.create(po_vals[0])
#
# #           po_line_vals = self._prepare_purchase_order_line_data(suge, orden_compra.id)
# #           PurchaseOrderLine.create(po_line_vals)
#
# # Grabo estado a realizado
#             val_sug={'state':'realizado' }
#             suge.write(val_sug)   # regrabamos el estado
#
#             suge.proyec_line_id.order_id = orden_compra.id
#
#
#     @api.one
#     def _prepare_purchase_order_data(self, suge):
#
#         PurchaseOrder = self.env['purchase.order']
#
#         wprov = suge.partner_id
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
#         wcia = self.env.ref('base.main_company')
#         origen=suge.proyecto_id.name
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
# #           'auto_generated': True,
# #           'auto_sale_order_id': self.id,
# #           'partner_ref': self.name,
#
# #           'currency_id': self.currency_id.id
#         }
#         return res
#
#     @api.model
#     def _prepare_purchase_order_line_data(self, suge, orden_compra):
#         wcia = self.env.ref('base.main_company')
#         wcant=suge.cantidad
#         wprec=suge.precio_unit
#         hoy=fields.datetime.now()
# #       wfec_previs=hoy+timedelta(suge.dias)
#
#         # computing Default taxes of so_line. It may not affect because of parallel company relation
#         taxes = suge.product_id.supplier_taxes_id
#
#         # fetch taxes by company
#         company_taxes = [tax_rec.id for tax_rec in taxes if tax_rec.company_id.id == wcia.id]
#         w_name=suge.product_id.name if suge.product_id.name else ""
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
#             'date_planned': suge.fecha_prevista,
#             'location_dest_id':suge.product_id and suge.product_id.location_dest_id.id or False,
#             'taxes_id': [(6, 0, company_taxes)],
#         }
#
#
#
# #******************************************************************************************************************************
#
