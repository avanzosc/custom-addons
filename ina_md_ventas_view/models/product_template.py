# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models

# --- Codigo v10 comentado (models/product_template.py l.7-8) ---
# from odoo import api, exceptions, fields, models,  _
# import openerp.addons.decimal_precision as dp
# --- Fin codigo v10 comentado ---


class ProductTemplate(models.Model):
    _inherit = "product.template"

    unidad_embalaje = fields.Integer("Unidad de Embalaje")
