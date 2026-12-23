# Migracion v18: fichero v10 comentado (no se carga).
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# # Part of Odoo. See LICENSE file for full copyright and licensing details.
#
# from odoo import api, exceptions, fields, models, _
#
# class StockMove(models.Model):
#     _inherit = 'stock.move'
#
#     @api.multi
#     def do_unreserve(self):
#
# #       for r in self:
# #           if r.state=='assigned':
# #              w_order_id = r.procurement_id.sale_line_id.order_id
# #              t_lineas=[]
# #
# #               cuerpo="Anulacion Reserva de " + r.product_id.default_code.strip() + " con cantidad "+ str( r.product_uom_qty ) +"    "
# #               mensaje={
# #                 'body':cuerpo,
# #                 'message_type':'comment',
# #                 'model':'sale.order',
# ###                 'record_name':w_order_id.name,
# #                 }
# #               t_lineas +=[( 0, 0, mensaje )]
# #               w_order_id.write({ 'message_ids':t_lineas } )
# #
#         res = super(StockMove, self).do_unreserve()
#
#         return res
