# Migracion v18: fichero v10 no cargado por el modulo, se deja comentado.
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# # (c) 2017 Alfredo de la Fuente - AvanzOSC
# # License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
# from odoo import api, exceptions, fields, models, _
# import openerp.addons.decimal_precision as dp
# from odoo.exceptions import Warning as UserError
#
# class WizRecepSubcontra(models.TransientModel):
#     _name = 'wiz.recep.subcontra'
#
# #   notes = fields.Text(string='Notas', required=True)
#     recibido = fields.Float( 'Cantidad Recibida',
#              digits=dp.get_precision('Product Unit of Measure'),default=0)
#     deshecho = fields.Float( 'Cantidad Deshecho',
#              digits=dp.get_precision('Product Unit of Measure'),default=0)
#     albaran = fields.Char("Albaran numero", required=True)
#
#     @api.multi
#     def boton_recepcionar(self):
#
#         active_ids=self.env.context.get('active_ids',[])
#
#         if self.recibido<0 or self.deshecho<0:
#            raise exceptions.Warning(
#                  _("No puedes poner cantidad negativa" ))
#         if self.recibido==0 and self.deshecho==0:
#            raise exceptions.Warning(
#                  _("No puedes recepcionar con cantidad 0." ))
#
#         recep_ids= self.env['order.subcontrata.ruta'].browse(self.env.context.get('active_ids'))
#
#         w_min=0
#         w_max=0
#         sub_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=',recep_ids.subcontrata_id.id)],order='secuencia ASC', limit=1)
#         for recep in sub_ids:
#             w_min=recep.id
#         sub_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=',recep_ids.subcontrata_id.id)],order='secuencia DESC', limit=1)
#         for recep in sub_ids:
#             w_max=recep.id
#
#         if recep_ids.subcontrata_id.agrupar_partner: # si esta marcado agrupar_partner tengo que recorrer todas las rutas del mismo partner
#            w_partner = recep_ids.partner_id.id
#            recep_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=',recep_ids.subcontrata_id.id),('partner_id', '=', w_partner ) ],order='secuencia ASC')
#
#         w_subcontrata_id=0
#         for recep  in recep_ids:
#            w_secuencia = recep.secuencia
#            if w_secuencia>1:
#               w_secuencia -= 1
#               anterior_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=',recep.subcontrata_id.id),('secuencia', '=', w_secuencia)], limit=1)
#               w_cant_maxima=0
#               for s in anterior_ids:
#                  w_cant_maxima= s.recibido - recep.recibido - recep.deshecho
#            else:
#               w_cant_maxima = recep.inicial - recep.recibido - recep.deshecho
#
#            if (self.recibido + self.deshecho) > w_cant_maxima:
#                 raise exceptions.Warning(
#                     _("Existe algun dato erroneo y no se puede recepcionar " %(w_cant_maxima) ))
#            if recep.id==w_min and recep.id==w_max:
#               self.procesar_consumo(recep.subcontrata_id, recep)
#               self.procesar_final(recep.subcontrata_id, recep)
#               recep.subcontrata_id.recibido += self.recibido
#               self.crear_historia_ruta(recep.subcontrata_id, recep)
#            elif recep.id==w_min:
#               self.procesar_consumo(recep.subcontrata_id, recep)
#               self.crear_historia_ruta(recep.subcontrata_id, recep)
#            elif recep.id != w_min and recep.id != w_max:
#               self.crear_historia_ruta(recep.subcontrata_id, recep)
#            elif recep.id==w_max:
#               self.procesar_final(recep.subcontrata_id, recep)
#               recep.subcontrata_id.recibido += self.recibido
#               self.crear_historia_ruta(recep.subcontrata_id, recep)
#
#            recep.write( {'recibido':self.recibido + recep.recibido,'deshecho':self.deshecho + recep.deshecho } )
#            recep.subcontrata_id.state='parcial'
#            w_subcontrata_id=recep.subcontrata_id.id
#
#         w_esta_done=True
#         sub_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=', w_subcontrata_id)] )
#         for r in sub_ids:
#             r._compute_pendiente() #recalculo lo pendiente
#             if r.pendiente>0:
#                w_esta_done=False
#         if w_esta_done: # si todo recibido pongo done en status
#            recep.subcontrata_id.state='done'
#            if recep.subcontrata_id.coste_unitario:
#               w_precio_medio1 = (recep.subcontrata_id.coste_unitario * recep.subcontrata_id.recibido ) + ( (recep.subcontrata_id.stock_real - recep.subcontrata_id.recibido ) * recep.subcontrata_id.product_id.standard_price)
#
# #             w_stock = ( recep.subcontrata_id.recibido + recep.subcontrata_id.stock_real)
#               w_stock = recep.subcontrata_id.stock_real   # es un related del available
#               if w_stock<=0:
#                  w_stock=recep.subcontrata_id.recibido
#
#               w_precio_medio = (w_precio_medio1 / w_stock) + recep.subcontrata_id.coste_recargo
#
#               val={
#                    'standard_price':w_precio_medio,
#                    'ultimo_precio_compra':w_precio_medio,
#                  }
#
#               recep.subcontrata_id.product_id.write(val)
#
# #             recep.subcontrata_id.product_id.standard_price = w_precio_medio + recep.subcontrata_id.coste_recargo  #actualizo el precio medio
# #             recep.subcontrata_id.product_id.ultimo_precio_compra= w_precio_medio + recep.subcontrata_id.coste_recargo  #actualizo el precio medio
#
#               coste_ids = self.env['product.costes'].search( [('product_id', '=', recep.subcontrata_id.product_id.id)], limit=1)
#               for cos in coste_ids:
#                   val={
#                        'precio_medio':w_precio_medio,
#                        'coste_estandar':w_precio_medio,
#                        'ultimo_precio_compra':0,
#                        'coste_sub_acum':0,
#                        'coste_mo':0,
#                        'subcon_1':0,
#                        'coste_recargo':0,
#                        'coste_mp_acum':0,
#                        'coste_sub_acum':0,
#                        'coste_recargo_acum':0,
#                        'coste_recargo_no_acum':0,
#                      }
#                   cos.write(val)
#
#            sub_ids= self.env['order.subcontrata'].search([('id','=', w_subcontrata_id)] )
#            for move in sub_ids.terminado_ids:
#                if move.state in ('done', 'cancel'):
#                   continue   # los hechos paso de ellos.
#                move.action_cancel()
#
#
#         return {
#                'type': 'ir.actions.client',
#                'tag': 'reload',
#               'nodestroy': True,
#                }
#
#     def crear_historia_ruta(self, sub_id, recep):  # tipo=1 para consumir  tipo=2 para alta en inventario producto fabricado
#            # Creo la historia de recepciones
#         ruta_obj = self.env['order.subcontrata.ruta.historia']
#         val={
#             'subcontrata_id':sub_id.id,
#             'recep_id': recep.id,
#             'tarifa_sub_id':recep.tarifa_sub_id.id,
#             'recibido':self.recibido,
#             'q_deshecho':self.deshecho,
#             'precio_partner':recep.precio_partner,
#             'albaran':self.albaran,
#         }
#         ruta_obj.create(val)
#
#     @api.one
#     def procesar_consumo(self, sub_id, recep):  # tipo=1 para consumir  tipo=2 para alta en inventario producto fabricado
#         qty_sub = self.recibido + self.deshecho
#
#         lista_obj= self.env['order.subcontrata.lista.historia']
#
#         for move in sub_id.lista_material_ids:
#             if move.state in ('done', 'cancel'):
#                continue   # los hechos paso de ellos.
#
#             qty = qty_sub * move.cantidad_ldm
#             if recep.pendiente==qty_sub:
#                move.action_done()
#             else:
#                nuevo_move=move.dividir(qty)
#                nuevo_move.action_done()
#             # Creo la historia de consumo
#             val={
#                 'subcontrata_id':sub_id.id,
#                 'product_id':move.product_id.id,
#                 'consumido':qty,
#             }
#             lista_obj.create(val)
#
#     @api.one
#     def procesar_final(self, sub_id, recep ):  # tipo=1 para consumir  tipo=2 para alta en inventario producto fabricado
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
