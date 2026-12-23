# Migracion v18: fichero v10 no cargado por el modulo, se deja comentado.
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# # For copyright and license notices, see __openerp__.py file in root directory
# ##############################################################################
# from odoo import models, fields, api, _, tools
#
#
# class StockPicking(models.Model):
#     _inherit = 'stock.picking'
#
#     @api.multi
# #   def do_new_transfer(self):
#     def do_transfer(self):
#
#        res = super(StockPicking, self).do_transfer()
#
#        for pick in self:
#            if pick.purchase_id.subcontratacion==True:
# 	      for op in pick.pack_operation_ids:
# 	         if op.qty_done!=0:
# 		    self._toca_en_inventario(pick,op,)
# #  ANULO lo siguiente, porque tenemos que hacer transferencia manualmente, creo una Orden de Transferencia
# #                   self._apunte_subcontrata(pick,op,op.qty_done)
#            self._crear_orden_transfer(pick.purchase_id)
#
#     def _crear_orden_transfer(self,oc):
# 	tran_obj= self.env['stock.transferencia']
#
# 	cond = [ ('usage','=','inventory'),('scrap_location','=',False) ]
# 	location_ajuste=self.env['stock.location'].search( cond, limit=1 )
#
# 	cond = [ ('purchase_id','=',oc.id),('state','!=','cancel' ) ]
# 	tran_ids=tran_obj.search( cond,limit=1 )
# 	if tran_ids:
# 	   ubica_destino_old=tran_ids.location_dest_id.id
# 	   w_name="REC-"+tran_ids.name
# 	   tran_id=tran_ids.copy()
# 	   vals={
# 		'name':w_name,
#                 'location_dest_id':location_ajuste.id,
# 		'note':"Creada en Recepcion Subcontratacion",
# 		'state':"subcon",
# 	   }
# 	   tran_id.write(vals)
# 	   for linea in tran_id.lineas_ids:
# 	       vals={
#                     'location_id':ubica_destino_old,
# 	       }
# 	       linea_id=linea.write(vals)
#
#     def _NOapunte_subcontrata(self,pick,pack,cant):
# 	w_cant_asig=0
#         for mov in pick.move_lines:  # saco uno o mas movimientos por stock.picking
#           for oc in mov.purchase_line_id:  # busco las lineas del pedido de compra
# 	    sub_obj=self.env['mrp.subcontrata']
# 	    sub_line_obj=self.env['mrp.subcontrata.linea']
# 	    for sub in oc.subcontrata_ids:
#                 hoy=fields.datetime.now()
# 		cant_pte=sub.cantidad - sub.recibido
# 		cant_rec=sub.recibido
# 		if cant_pte<=(cant-w_cant_asig):
# 		   cant_linea=cant_pte
#                 else:
# 		   cant_linea=cant-w_cant_asig
# 		w_cant_asig+=cant_linea
#
# 		cant_rec+=cant_linea
# 		w_state="pedido"
# 		if sub.cantidad==cant_rec:
# 		      w_state="done"
# 	        val_sug={'recibido':cant_rec,'state':w_state }
#                 sub.write(val_sug)   # regrabamos el estado en la OF
# #
# 	        val={'subcontrata_id':sub.id,'recibido':cant_linea,'date':hoy }
#                 sub_line_id = sub_line_obj.create(val)
#
#                 val={'qty_producing':cant_linea  }
# 		sub.workorder_id.write(val)
#
# 		sub.workorder_id.record_production()
#
# #               ot.button_start()   # pongo la OT en estado de empezada (en progreso)
#                 self.baja_en_ubicacion(sub,cant_linea)
#
# 		if w_cant_asig==cant:
# 		   break
#
#
#     def NO_baja_en_ubicacion(self,sub,cant):
#         """ Changes the Product Quantity by making a Physical Inventory. """
#         stock_obj = self.env['stock.inventory']
#
#         Quant = self.env['stock.quant']
# 	domain=[('location_id', '=', sub.location_id_ext.id )]
#         domain+=[('product_id', '=', sub.product_id.id )]
#         quants_res = dict((item['product_id'][0], item['qty']) for item in Quant.read_group(domain, ['product_id', 'qty'], ['product_id'], orderby='id'))
#
#         exis=quants_res.get(sub.product_id.id, 0.0)
# 	can_exis=exis-cant
# 	if can_exis<0:
# 	   can_exis=0
#
#         producto = sub.product_id
#         th_qty = producto.qty_available
#
#         line_data= {
#                'product_qty': can_exis,
#                'location_id': sub.location_id_ext.id,
#                'product_id': producto.id,
#                'product_uom_id': producto.uom_id.id,
#                'theoretical_qty': th_qty,
# #              'prod_lot_id': self.lot_id.id,
#         }
# 	print " LINE_DATA= %s" %line_data
#
#         inventory_filter = 'product'
#         stock_obj = stock_obj.create({
#                 'name': _('INV: %s') % tools.ustr(producto.name),
#                 'filter': inventory_filter,
#                 'product_id': producto.id,
#                 'location_id': sub.location_id_ext.id,
# #               'lot_id': wizard.lot_id.id,
#                 'line_ids': [(0, 0, line_data)],
#             })
#         stock_obj.action_done()
#
#
#     def _toca_en_inventario(self,pick,pack):
# 	print "***** toca en ubicacion ******************************"
#         stock_obj = self.env['stock.inventory']
#
# 	cant=0
#         producto = pack.product_id
# 	location = pack.location_dest_id
#         th_qty = producto.qty_available
#
#         line_data= {
#                'product_qty': cant,
#                'location_id': location.id,
#                'product_id': producto.id,
#                'product_uom_id': producto.uom_id.id,
#                'theoretical_qty': th_qty,
# #              'prod_lot_id': self.lot_id.id,
#         }
#
# #           if wizard.product_id.id and wizard.lot_id.id:
# #               inventory_filter = 'none'
# #           elif wizard.product_id.id:
# #               inventory_filter = 'product'
# #           else:
# #               inventory_filter = 'none'
#         inventory_filter = 'product'
#         stock_obj = stock_obj.create({
#                 'name': _('INV: %s') % tools.ustr(producto.name),
#                 'filter': inventory_filter,
#                 'product_id': producto.id,
#                 'location_id': location.id,
# #               'lot_id': wizard.lot_id.id,
#                 'line_ids': [(0, 0, line_data)],
#         })
#         stock_obj.action_done()
#
#
# #        Anular stock que ha ido a location_dest
# #Crear linea con cant_recibido en subcontra
# #Marcar subcont como done, si recibido=cantidad
# #Terminar la operacion de subcontrata de la OF
# #Ver error si se borra pedido
