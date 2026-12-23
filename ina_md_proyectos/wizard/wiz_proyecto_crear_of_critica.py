# Migracion v18: fichero v10 comentado (no se carga).
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# # For copyright and license notices, see __openerp__.py file in root directory
# ##############################################################################
# from openerp import models, fields, api, exceptions, _
# import openerp.addons.decimal_precision as dp
# from datetime import datetime, timedelta
#
# class WizProyectoCrearOfCritica(models.TransientModel):
#
#     _name = 'wiz.proyecto.crear.of.critica'
#     _description = 'Crear OF'
#
#     fecha_orden= fields.Date("Fecha de las Ordenes",
#       default=lambda self: fields.Date.context_today(self) )
#
#
#     @api.multi
#     def action_crear_of(self):
# # @@@o@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
#
#         hoy=fields.datetime.now()
#         active_ids=self.env.context.get('active_ids',[])
#
#         for suge in self.env["proyecto.sugerencia.critica.fabrica"].browse(self.env.context.get('active_ids')):
#
#             if suge.state=='cancelado' or suge.state=='realizado':
#                continue
#             if suge.product_id.bloqueado_sugerencia:
#                raise exceptions.Warning(_( 'La sugerencia de (%s) esta bloqueada para sugerencia, debe hacerla manual.' % (suge.product_id.default_code ) ))
#                continue
#
#             PurchaseOrderFab = self.env['mrp.production']
# #Creo la OF
#             po_vals = self._prepare_purchase_order_data(suge)
#             orden_fabrica = PurchaseOrderFab.create(po_vals[0])
#
# # Grabo estado a realizado
#             val_sug={'state':'realizado' }
#             suge.write(val_sug)   # regrabamos el estado
#             suge.proyec_line_id.order_id = orden_fabrica.id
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
#         origen=r.proyecto_id.name
#
#         res = {
#             'name': self.env['ir.sequence'].sudo().next_by_code('mrp.production'),
#             'origin': origen,
#             'picking_type_id': picking_type_id.id,
#             'product_id': r.product_id and r.product_id.id or False,
#             'product_uom_id': r.product_id.uom_id.id,
#             'product_qty': r.cantidad,
#             'bom_id': r.product_id.bom_ids.id,
#             'location_src_id': wubicacion_consumo,
#             'location_dest_id': wubicacion_destino,
#             'date_planned_start': r.fecha_necesaria,
#             'revision_producto': r.product_id.bom_ids.revision,
#             }
#         return res
#
#
#
# #******************************************************************************************************************************
#
