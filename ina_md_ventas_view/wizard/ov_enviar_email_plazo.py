# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class WizOvEnviarEmailPlazo(models.TransientModel):
    _name = "wiz.ov.enviar.email.plazo"
    _inherit = "ina.ov.enviar.email.base"
    _description = "Wizard para enviar OV por email plazo"

    _asunto = "INAEL-Confirmacion plazo de entrega"
    _texto = (
        "de su pedido con el plazo confirmado de entrega.<br/>"
        "Esperamos que el servicio haya sido de su agrado. No obstante, nos "
        "pondremos en contacto con usted telefonicamente para coordinar la "
        "entrega."
    )
    _campo_marca = "email_actu1"

    def enviar_ov_email_plazo(self):
        return self._enviar()
