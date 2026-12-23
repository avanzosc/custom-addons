# Migracion v18: wizard comentado (no se importa).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# # For copyright and license notices, see __openerp__.py file in root directory
# ##############################################################################
# from openerp import models, fields, api, exceptions, _
# import openerp.addons.decimal_precision as dp
# from datetime import datetime, timedelta
#
# class WizCrearOfSaleMrp(models.TransientModel):
#
#     _name = 'wiz.crear.of.sale.mrp'
#     _description = 'Crear OF'
#
#     fecha_orden = fields.Date("Fecha de las Ordenes",
#       default=lambda self: fields.Date.context_today(self) )
#
#
#     @api.multi
#     def action_crear_of(self):
# # @@@o@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
#
#         active_ids=self.env.context.get('active_ids',[])
#         self._cr.execute("DELETE FROM mrp_sugerencia_fabrica_of")  # borro la tabla de mrp.sugerido
#
#         for suge in self.env['sale.mrp.sugerencia.fabrica'].browse(self.env.context.get('active_ids')):
#             wid=suge.id
#             wprod=suge.product_id
#             wnombre_prod=suge.product_id.name
#             wcia_id = self.env.ref('base.main_company')
#
#             if suge.state=='cancelado' or suge.state=='realizado':
#                continue
#             if suge.product_id.bloqueado_sugerencia:
#                raise exceptions.Warning(_( 'La sugerencia de (%s) esta bloqueada para sugerencia, debe hacerla manual.' % (suge.product_id.default_code + " "+wnombre_prod) ))
#                continue
#
#
# #           fpos = self.env['account.fiscal.position'].with_context(company_id=self.company_id.id).get_fiscal_position(self.partner_id.id)
# #           self = self.with_context(force_company=company.id, company_id=company.id)
#
#             PurchaseOrderFab = self.env['mrp.production']
# #           Suge_OF = self.env['mrp.sugerencia.fabrica.of']
#
#             hoy=fields.datetime.now()
# #           wfn=datetime.strptime( suge.fecha_necesaria,"%Y-%m-%d %H:%M:%S" )  # Traduzco fecha a formato datetime
#
# #           wfec_inicio=wfn-timedelta(suge.dias)-timedelta(1)
# #           wfec_previs=wfec_inicio+timedelta(suge.dias)
#
# #           wano=wfec_inicio.strftime("%Y")
# #           wsemana=wfec_inicio.strftime("%W")
#            ##print "*********%s %s    %s %s" %(wfn,suge.dias,wano,wsemana)
# #           d=str(wano)+"-W"+str(wsemana)
# #  saco el primer dia de la semana y el ultimo de la semana y año en cuestion.
# #           f_in=datetime.strptime(d + '-1', "%Y-W%W-%w")
# #           f_fi=datetime.strptime(d + '-0', "%Y-W%W-%w")
# #           f_i=str(f_in)
# #           f_f=str(f_fi)
# #           f_ini=f_i[0:4]+"-"+f_i[5:7]+"-"+f_i[8:10]
# #           f_fin=f_f[0:4]+"-"+f_f[5:7]+"-"+f_f[8:10]
# #   ##print "---fechas:%s   %s" %(f_ini,f_fin)
#
# # Grabo estado a realiado
#             val_sug={'state':'realizado' }
#             suge.write(val_sug)   # regrabamos el estado
#
# #Creo la OF
#             po_vals = self._prepare_purchase_order_data(suge)
# #           print "**************************************"
# #           print po_vals
#
#             orden_fabrica = PurchaseOrderFab.create(po_vals[0])
#
#
#
#     @api.one
#     def _prepare_purchase_order_data(self, r):
#
#         PurchaseOrderFab = self.env['mrp.production']
#
#         wubicacion_consumo=0
#         if r.product_id.categ_id.location_consumo_id:
#            wubicacion_consumo=r.product_id.categ_id.location_consumo_id.id
#         elif r.product_id.product_type.location_consumo_id:
#            wubicacion_consumo=r.product_id.product_type.location_consumo_id.id
#
#         wubicacion_destino=0
#         if r.product_id.categ_id.location_pte_id:
#            wubicacion_destino=r.product_id.categ_id.location_pte_id.id
#         elif r.product_id.product_type.location_pte_id:
#            wubicacion_destino=r.product_id.product_type.location_pte_id.id
#
#         walmacen=self.env['stock.warehouse'].search([], limit=1).id
#         if not walmacen:
#             raise exceptions.Warning(_( 'Configure correctamente el almacen.' ))
#
#         picking_type_id = self.env['stock.picking.type'].search([
#             ('code', '=', 'mrp_operation'), ('warehouse_id', '=', walmacen)
#         ], limit=1)
#         if not picking_type_id:
#             picking_type_id = PurchaseOrderFab.sudo()._get_default_picking_type()
#
#         origen="MRP-"+str(self.fecha_orden)
#
#         res = {
#             'name': self.env['ir.sequence'].sudo().next_by_code('mrp.production'),
#             'origin': origen,
#             'picking_type_id': picking_type_id.id,
# #           'company_id': wcia.id,
#             'product_id': r.product_id and r.product_id.id or False,
#             'product_uom_id': r.product_id.uom_id.id,
#             'product_qty': r.cantidad,
#             'bom_id': r.product_id.bom_ids.id,
#             'location_src_id': wubicacion_consumo,
#             'location_dest_id': wubicacion_destino,
#             'date_planned_start': self.fecha_orden,
#             'revision_producto': r.product_id.bom_ids.revision,
#             }
#         return res
#
#
#
# #******************************************************************************************************************************
#
