# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from markupsafe import Markup

from odoo import api, fields, models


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

    @api.model_create_multi
    def create(self, vals_list):
        proyectos = self.env["proyecto.order"].browse(
            [vals["proyecto_id"] for vals in vals_list if vals.get("proyecto_id")]
        )
        proyectos.write({"state": "modificar"})
        return super().create(vals_list)

    def action_poner_ok_modif(self):
        for modif in self:
            modif.aceptada = True
            modif.proyecto_id.write({"state": "validado"})
            modif.email_modificacion()

    def action_poner_nook_modif(self):
        self.aceptada = False
        self.proyecto_id.write({"state": "validado"})

    def email_modificacion(self):
        # Migracion v18: el email se envia con el correo de Odoo (ver
        # proyecto.order._ina_enviar_email); v10 usaba smtplib con la
        # contrasena en el codigo.
        self.ensure_one()
        asignado = self.proyecto_id.asignado_id
        cuerpo = Markup(
            "<h4>{}</h4> asignado a {}<br/><br/>Enviado por {}<br/><br/><br/><br/>"
        ).format(
            (self.modificacion or "").strip(),
            asignado.name or "",
            (self.env.user.name or "").strip(),
        )
        self.proyecto_id._ina_enviar_email(
            "Modificacion proyecto " + self.proyecto_id.name.strip(),
            cuerpo,
            asignado.partner_id.email,
        )
        return True
