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

    # --- Codigo v10 comentado (models/proyectodis_modificaciones.py l.28-37) ---
    #     @api.multi
    #     def action_poner_ok_modif(self):
    # #       print "   @@@ ", self.proyectodis_id, self.modificacion, self.aceptada
    #         self.aceptada=True
    # #       self.proyectodis_id.write({'state': 'validado'})
    #
    #     @api.multi
    #     def action_poner_nook_modif(self):
    #         self.aceptada=False
    # #       self.proyectodis_id.write({'state': 'validado'})
    # --- Fin codigo v10 comentado ---
