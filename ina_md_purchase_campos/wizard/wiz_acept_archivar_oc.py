# Migracion v18: wizard comentado (no se importa).
# from odoo import models, fields, api, _
# from odoo.exceptions import ValidationError
#
# class ConfirmArchivaWizard(models.TransientModel):
#     _name = 'confirm.archiva.wizard'
#     _description = 'Confirmar archivado linea OC'
#
#     line_id = fields.Many2one('purchase.order.line', string="Linea OC", required=True)
#
#     def action_confirm(self):
#         oc_line = self.line_id
#         order = oc_line.order_id
#
#         if order.state == "done":
#             raise ValidationError(_("Ya esta archivada la %s") % order.name)
#         if order.state == "cancel":
#             raise ValidationError(_("Esta cancelada la %s") % order.name)
#
#         order.write({'state': 'done'})
#
#         for picking in order.picking_ids:
#             if picking.state not in ('done', 'cancel'):
#                 picking.action_cancel()
#
#         return {'type': 'ir.actions.act_window_close'}
