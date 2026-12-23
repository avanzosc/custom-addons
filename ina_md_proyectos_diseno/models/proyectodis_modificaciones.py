# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class ProyectodisModificaciones(models.Model):
    _name = "proyectodis.modificaciones"
    _description = "Modificaciones sobre el Proyecto"

    proyectodis_id = fields.Many2one("proyectodis.order", "Proyecto")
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

    def action_poner_ok_modif(self):
        # v10 tampoco cambiaba el estado del proyecto aqui (estaba comentado).
        self.aceptada = True

    def action_poner_nook_modif(self):
        self.aceptada = False
