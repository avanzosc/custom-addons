# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class ProyectoTension(models.Model):
    _name = "proyecto.tension"
    _description = "Tensiones (kV)"
    _order = "name"

    name = fields.Char("Tension(kV)")
    # v10: digit=(6,2) (parametro mal escrito, Odoo lo ignoraba). Se quita.
    tension1 = fields.Float("Tension 1")
    tension2 = fields.Float("Tension 2")


class ProyectoPotencia(models.Model):
    _name = "proyecto.potencia"
    _description = "Potencias (kVA)"
    _order = "name"

    name = fields.Integer("Potencia (kVA)")


class ProyectoTensionMotori(models.Model):
    _name = "proyecto.tension_motori"
    _description = "Tension Motorizada"

    name = fields.Char("Tension Motorizada")
