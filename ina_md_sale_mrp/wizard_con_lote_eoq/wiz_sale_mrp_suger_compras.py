# Migracion v18: fichero v10 no cargado por el modulo, se deja comentado.
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# # (c) 2017 Alfredo de la Fuente - AvanzOSC
# # License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
# from openerp import fields, models, api
#
#
# class WizSaleMrpSugerCompras(models.TransientModel):
#     _name = 'wiz.sale.mrp.suger.compras'
#
# #   notes = fields.Text(string='Notas', required=True)
#     tipo_calculo = fields.Selection(
#           [
#          ('seleccion', 'Calcular solo lo seleccionado'),
#          ('todo', 'Calcular todo'),
#          ],
#         string='Tipo de Calculo', readonly=False , default='seleccion' )
#
#     @api.multi
#     def wiz_generar_sugerencias(self):
#         comp_obj=self.env['sale.mrp.sugerencia.compra']
#         comp_obj.calcular_sugerencia_compras()
#         return True
