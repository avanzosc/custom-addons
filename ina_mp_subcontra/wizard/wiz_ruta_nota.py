# Migracion v18: fichero v10 no cargado por el modulo, se deja comentado.
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# # (c) 2017 Alfredo de la Fuente - AvanzOSC
# # License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
# from openerp import fields, models, api
#
#
# class WizRutaNota(models.TransientModel):
#     _name = 'wiz.ruta.nota'
#
# #   notes = fields.Text(string='Notas', required=True)
#     notes = fields.Text(string='Notas')
#
#     @api.model
#     def default_get(self, var_fields):
#         l = self.env['product.subcontrata.ruta'].browse(self.env.context.get('active_id'))
#         res = super(WizRutaNota, self).default_get(var_fields)
#         res.update({'notes': l.nota})
#         return res
#
#     @api.multi
#     def button_change_notes(self):
#         self.ensure_one()
#         self.env['product.subcontrata.ruta'].browse(
#             self.env.context.get('active_id')).write({'nota': self.notes})
#
