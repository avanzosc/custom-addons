# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501
from odoo import fields, models

# --- Codigo v10 comentado (models/proyecto_modificaciones.py l.10-13) ---
# # para correo
# from smtplib import SMTP
# from email.MIMEMultipart import MIMEMultipart
# from email.MIMEText import MIMEText
# --- Fin codigo v10 comentado ---


class ProyectoModificaciones(models.Model):
    _name = "proyecto.modificaciones"
    _description = "Modificaciones sobre el Proyecto"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto")
    modificacion = fields.Text(required=True)
    causa = fields.Selection(
        [
            ("cliente", "Solicitud del cliente"),
            ("pedido", "Ampliacion del pedido"),
            ("error", "Error en la oferta"),
        ],
        default="cliente",
        required=True,
    )
    aceptada = fields.Boolean("Aceptar Modificacion", default=False)
    aceptada_causa = fields.Text("Nota")

    # --- Codigo v10 comentado (models/proyecto_modificaciones.py l.32-104) ---
    #     @api.model
    #     def create(self, vals):
    #         pro_id= vals.get('proyecto_id')  # dejo que ponga menor que 0
    #
    #         if pro_id:
    #            py_ids=self.env['proyecto.order'].browse(pro_id)
    #            for r in py_ids:
    #                r.write({'state':'modificar'})
    #
    #         return super(ProyectoModificaciones, self).create(vals)
    #
    #     @api.multi
    #     def action_poner_ok_modif(self):
    # #       print "   @@@ ", self.proyecto_id, self.modificacion, self.aceptada
    #         self.aceptada=True
    #         self.proyecto_id.write({'state': 'validado'})
    #         self.email_modificacion()
    #
    #     @api.multi
    #     def action_poner_nook_modif(self):
    #         self.aceptada=False
    #         self.proyecto_id.write({'state': 'validado'})
    #
    #     @api.multi
    #     def email_modificacion(self):
    #
    #         enviar_a = wasignado =""
    #
    #         for u in self.env['res.users'].browse(self.proyecto_id.asignado_id.id):
    #            enviar_a = u.partner_id.email
    #            wasignado=u.name
    #
    #         EnviarCorreo=SMTP(host="smtp.office365.com",port=587 )
    #         EnviarCorreo.starttls()
    #         EnviarCorreo.login("informes@inael.com","********" )
    #
    #         msg = MIMEMultipart()
    #
    #         asunto = u" Modificacion proyecto " +  self.proyecto_id.name.strip()
    #         msg["Subject"] = asunto
    #
    #         msg["From"] = "informes@inael.com"
    #
    # #       enviar_a ="jgutierrez@inael.com"+","      # comentar esto para que se envie bien
    #
    #         msg["To"] = enviar_a
    #
    #         mensaje = ""
    #
    #         w_m = "<h3>"+"Modificacion: "+ "</h3>"
    #         w_cp=self.modificacion.strip()
    #
    #         w_m = "<h4>"+ w_cp + "</h4>"
    #         mensaje += w_m
    #         mensaje +=" asignado a "+wasignado+"<br><br>"
    #
    #         w_usuario=(self.env.user.name).strip()
    #
    #         mensaje += "Enviado por "+ w_usuario  + "<br>"
    #
    #         mensaje +="<br>"+"<br>"+"<br>"
    #
    #
    #         body = MIMEText(mensaje, 'html', _charset='utf-8' )
    #         msg.attach(body)
    #
    #         EnviarCorreo.sendmail(msg["From"], msg["To"].split(",") , msg.as_string())
    #
    #         EnviarCorreo.quit()
    #         EnviarCorreo.close()
    #
    #
    #         return True
    # --- Fin codigo v10 comentado ---
