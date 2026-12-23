# Migracion v18: wizard comentado (no se importa).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# # (c) 2017 Alfredo de la Fuente - AvanzOSC
# # License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
# from openerp import fields, models, api
#
#
# class WizSaleMrp(models.TransientModel):
#     _name = 'wiz.sale.mrp'
#
# #   notes = fields.Text(string='Notas', required=True)
#     tipo_calculo = fields.Selection(
#           [
#          ('seleccion', 'Calcular solo lo seleccionado'),
#          ('todo', 'Calcular todo'),
#          ],
#         string='Tipo de Calculo', readonly=False , default='todo' )
#
#     mps= fields.Boolean("Incluir MPS", default=True )
#     ss = fields.Boolean("Incluir Stock Seguridad", default=False )
#
#     @api.multi
#     def wiz_generar_sale_mrp(self):
#
#         explo=self.env['sale.mrp']
#         if self.tipo_calculo=="seleccion":
#            explo.generar_sale_mrp(1, self.mps, self.ss)
#         else:
#            explo.generar_sale_mrp(2, self.mps, self.ss)
#            self.action_crear_suger_oc()
#            self.action_crear_suger_of()
#            self.action_crear_suger_subcon()
#            self.action_crear_suger_corte()
# # Generar Consumos
#         self.env['sale.mrp.datos.consumo'].generar_vista_consumos()
# # Generar MRP / Fabricacion
#         explo=self.env['sale.mrp.fabrica']
#         explo.generar_sale_mrp_fabrica()
# # Generar MRP Resumen
#         explo=self.env['sale.mrp.resumen']
#         explo.generar_mrp_resumen()
# # Actualizar el MPS
#         mps_obj = self.env['sale.mps']
# # ACTIVAR cuando este el resumen
# #       mps_obj.actualizar_mps()
#
# # Generar Avisos
# # NO Lo hago, se hace en el script  19-1-2021
# #       explo=self.env['sale.mrp.aviso.ventas']
# #       explo.generar_sale_mrp_aviso()
#
#
#         return True
#
#     @api.multi
#     def action_crear_suger_oc(self):
#         ver_obj= self.env['wiz.sale.mrp.suger.compras']
#
# # Me aseguro que tenga registro la tabla de wizard
#         id_obj1= ver_obj.search ([ ('id','>=', 0 ) ],limit=1)   # traduzco al id como id
#         if not id_obj1:
#            val={ }
#            obj_id=ver_obj.create(val)  # devuelve el id como entero
#         else:
#            obj_id=id_obj1[0]
#
#         id_obj1= ver_obj.search ([ ('id','>=',0 ) ],limit=1)   # traduzco al id como id
#         obj_id=id_obj1[0]
#         obj_id.wiz_generar_sugerencias()
#         return False
#
#     @api.multi
#     def action_crear_suger_of(self):
#         ver_obj= self.env['wiz.sale.mrp.suger.fabrica']
#
# # Me aseguro que tenga registro la tabla de wizard
#         id_obj1= ver_obj.search ([ ('id','>=', 0 ) ],limit=1)   # traduzco al id como id
#         if not id_obj1:
#            val={ }
#            obj_id=ver_obj.create(val)  # devuelve el id como entero
#         else:
#            obj_id=id_obj1[0]
#
#         id_obj1= ver_obj.search ([ ('id','>=',0 ) ],limit=1)   # traduzco al id como id
#         obj_id=id_obj1[0]
#         obj_id.wiz_generar_sugerencias()
#         return False
#
#     @api.multi
#     def action_crear_suger_subcon(self):
#         ver_obj= self.env['wiz.sale.mrp.suger.subcon']
#
# # Me aseguro que tenga registro la tabla de wizard
#         id_obj1= ver_obj.search ([ ('id','>=', 0 ) ],limit=1)   # traduzco al id como id
#         if not id_obj1:
#            val={ }
#            obj_id=ver_obj.create(val)  # devuelve el id como entero
#         else:
#            obj_id=id_obj1[0]
#
#         id_obj1= ver_obj.search ([ ('id','>=',0 ) ],limit=1)   # traduzco al id como id
#         obj_id=id_obj1[0]
#         obj_id.wiz_generar_sugerencias()
#         return False
#
#     def action_crear_suger_corte(self):
#         ver_obj= self.env['wiz.sale.mrp.suger.corte']
#
# # Me aseguro que tenga registro la tabla de wizard
#         id_obj1= ver_obj.search ([ ('id','>=', 0 ) ],limit=1)   # traduzco al id como id
#         if not id_obj1:
#            val={ }
#            obj_id=ver_obj.create(val)  # devuelve el id como entero
#         else:
#            obj_id=id_obj1[0]
#
#         id_obj1= ver_obj.search ([ ('id','>=',0 ) ],limit=1)   # traduzco al id como id
#         obj_id=id_obj1[0]
#         obj_id.wiz_generar_sugerencias()
#         return False
#
#
