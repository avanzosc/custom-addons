# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class WizOvEnviarEmailSeguimiento(models.TransientModel):
    _name = "wiz.ov.enviar.email.seguimiento"
    _inherit = "ina.ov.enviar.email.base"
    _description = "Wizard para enviar OV por email seguimiento"

    _asunto = "INAEL-Seguimiento"
    _texto = (
        "de su pedido con los plazos actualizados de entrega.<br/>"
        "Les recordamos que dentro de un mes nos pondremos en contacto con "
        "usted para continuar con el seguimiento de su pedido."
    )
    _campo_marca = "email_actu2"

    def enviar_ov_email_seguimiento(self):
        return self._enviar()
