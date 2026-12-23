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
# class WizProyectoCrearTender(models.TransientModel):
#
#     _name = 'wiz.proyecto.crear.tender'
#     _description = 'Crear Tender desde Proyecto'
#
#     fecha_tender = fields.Date("Fecha de Tender",
#       default=lambda self: fields.Date.context_today(self) )
#
#     @api.model
#     def _dirty_check(self):
#         if self.env.context.get('active_model', '') == 'proyecto.sugerencia.critica.compra':
#             ids = self.env.context['active_ids']
#             if len(ids) < 1:
#                 raise exceptions.Warning(
#                     _('Tienes que seleccionar al menos 1 Sugerencia'))
#             if len(ids) > 1:
#                 raise exceptions.Warning(
#                     _('Tienes que seleccionar solo 1 Sugerencia'))
#             fra_obj = self.env['purchase.tender']
#             context = dict(self._context or {})
#
#         return {}
#
#     @api.model
#     def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
#                         submenu=False):
#         """Changes the view dynamically
#          @param self: The object pointer.
#          @param cr: A database cursor
#          @param uid: ID of the user currently logged in
#          @param context: A standard dictionary
#          @return: New arch of view.
#         """
#         res = super(WizProyectoCrearTender, self).fields_view_get(
#             view_id=view_id, view_type=view_type, toolbar=toolbar,
#             submenu=False)
#         self._dirty_check()
#         return res
#
#     @api.multi
#     def action_crear_tender(self):
#
#         PurchaseOrder = self.env['purchase.tender']
#         PurchaseOrderLine = self.env['purchase.tender.line']
#
#         active_ids=self.env.context.get('active_ids',[])
#
#         sw=False
#         for suge in self.env['proyecto.sugerencia.critica.compra'].browse(self.env.context.get('active_ids')):
#             if suge.tender_creada:
#                 raise exceptions.Warning(
#                     _('Ya esta creada la Tender'))
#
#             if not sw:
#                res = {
#                'partner_id1': suge.partner_id.id and suge.partner_id.id or False,
#                'estado1': 'pendiente' if suge.partner_id.id else "sin_solicitar",
#                'proyecto_id': suge.proyecto_id.id
#                }
#                tender_compra = PurchaseOrder.create(res)[0]
#                suge.write( {'tender_creada':True} )
#                sw =True
#
#             val = {
#                 'tender_id': tender_compra.id,
#                 'product_id': suge.product_id and suge.product_id.id or False,
#                 'product_qty': suge.cantidad,
#                 'product_uom_id': suge.product_id and suge.product_id.uom_po_id.id ,
#             }
#             PurchaseOrderLine.create(val)
#
# #******************************************************************************************************************************
#
