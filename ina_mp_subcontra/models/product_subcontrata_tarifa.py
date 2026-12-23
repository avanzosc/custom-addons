# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class ProductSubcontrataTarifa(models.Model):
    _name = "product.subcontrata.tarifa"
    _description = "Tarifa de Subcontratacion"

    name = fields.Char(string="Descripcion")
    # product_tmpl_id= fields.Many2one('product.template', 'Producto Subcontrata')
    partner_subcontrata_id = fields.Many2one(
        comodel_name="res.partner", string="Partner para Subcontratar"
    )
    precio_partner = fields.Float(digits="Product Price")
    nota = fields.Text()
    plano = fields.Char(size=15)
    active = fields.Boolean(string="activo", default=True)
    cant_minima = fields.Float(string="Cantidad Minima", default=1.0)
