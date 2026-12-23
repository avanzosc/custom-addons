# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class OrderSubcontrataRutaHistoria(models.Model):
    _name = "order.subcontrata.ruta.historia"
    _description = "Rutas de Subcontratacion Historia"

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Subcontratacion", ondelete="cascade"
    )
    tarifa_sub_id = fields.Many2one(
        comodel_name="product.subcontrata.tarifa",
        string="Tarifa Aplicada",
        ondelete="restrict",
    )
    date = fields.Datetime(string="Fecha", required=True, default=fields.Datetime.now)
    recibido = fields.Float(
        string="Qt. Recibida", digits="Product Unit of Measure", default=0
    )
    q_deshecho = fields.Float(
        string="Qt. Deshecho ", digits="Product Unit of Measure", default=0
    )
    precio_partner = fields.Float(digits=(8, 2))
    albaran = fields.Char()
    contabilizado_subcon = fields.Boolean(string="Contabilizado Sub", default=False)
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Partner",
        related="tarifa_sub_id.partner_subcontrata_id",
        readonly=True,
        store=True,
    )
    recep_id = fields.Many2one(
        comodel_name="order.subcontrata.ruta",
        string="Recepcion ID",
        ondelete="cascade",
    )
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Producto",
        related="subcontrata_id.product_id",
    )


class OrderSubcontrataListaHistoria(models.Model):
    _name = "order.subcontrata.lista.historia"
    _description = "LdM de Subcontratacion Historia"

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Subcontratacion", ondelete="cascade"
    )
    product_id = fields.Many2one(
        comodel_name="product.product", string="Producto", required=True
    )
    date = fields.Datetime(string="Fecha", required=True, default=fields.Datetime.now)
    consumido = fields.Float(
        string="Cantidad",
        default=1.0,
        digits="Product Unit of Measure",
        required=True,
    )
