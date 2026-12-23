# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models

from .ov_enviar_email_base import RUTA_CONDICIONES, RUTA_GARANTIA


class WizOvEnviarEmailConfirmacion(models.TransientModel):
    _name = "wiz.ov.enviar.email.confirmacion"
    _inherit = "ina.ov.enviar.email.base"
    _description = "Wizard para enviar OV por email confirmacion"

    _asunto = "INAEL-Confirmacion de Venta"
    _texto = (
        "de su pedido con los plazos planificados de entrega, asi como las "
        "condiciones generales de venta y garantia."
    )
    _campo_marca = "email_confir"
    _adjuntos_fijos = (RUTA_CONDICIONES, RUTA_GARANTIA)

    def enviar_ov_email_confirmacion(self):
        return self._enviar()
