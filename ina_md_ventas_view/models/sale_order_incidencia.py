# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models

# --- Codigo v10 comentado (models/sale_order_incidencia.py l.22-28) ---
# from odoo import api, exceptions, fields, models,  _
# import openerp.addons.decimal_precision as dp
#
# # para correo
# from smtplib import SMTP
# from email.MIMEMultipart import MIMEMultipart
# from email.MIMEText import MIMEText
# --- Fin codigo v10 comentado ---


class SaleOrderIncidencia(models.Model):
    _name = "sale.order.incidencia"
    _description = "Incidencias en O.V."

    name = fields.Many2one("sale.order", string="O.V.", required=True)
    partner_id = fields.Many2one(
        "res.partner", string="Cliente", related="name.partner_id"
    )
    motivo = fields.Text()
    fecha_contrato = fields.Datetime()
    fecha_planif = fields.Datetime("Fecha Planificada", related="name.fecha_confirmada")
    nota = fields.Char()
    state = fields.Selection(
        selection=[
            ("draft", "Pendiente"),
            ("cancel", "Cancelado"),
            ("done", "Cerrada"),
        ],
        default="draft",
        string="Estado",
    )
    semana = fields.Integer("Semana", related="name.semana", store=True)
