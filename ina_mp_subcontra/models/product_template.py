# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    subcontrata_id = fields.One2many(
        comodel_name="product.subcontrata.ruta",
        inverse_name="product_id",
        string="Subcontratacion",
    )
    ubicacion_salida_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Salida",
        domain=[("ubi_es_subcontrata", "=", True)],
        help="Ubicacion de Salida para Subcontratacion.",
    )
    ubicacion_entrada_sub_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Entrada",
        domain=[("ubi_es_subcontrata", "=", True)],
        help="Ubicacion de Entrada para Subcontratacion.",
    )
    dpto_sub = fields.Selection(
        string="Dpto. responsable",
        selection=[
            ("compras", "Compras"),
            ("fabrica", "Fabrica"),
        ],
    )


# --- Codigo v10 comentado (models/product_template.py l.39-55) ---
#           )
#
#     @api.multi
#     def action_view_subcon(self):
#         self.ensure_one()
#         action = self.env.ref('ina_mp_subcontra.action_subcontrata_product_tree')
#         product_ids = self.with_context(active_test=False).product_variant_ids.ids
#
#         return {
#             'name': action.name,
#             'help': action.help,
#             'type': action.type,
#             'view_type': action.view_type,
#             'view_mode': action.view_mode,
#             'target': action.target,
#             'context': "{'default_product_id': " + str(product_ids[0]) + "}",
#             'res_model': action.res_model,
# --- Fin codigo v10 comentado ---


# Migracion v18: la clase ProductProduct solo tenia un metodo (accion), se
# deja comentada entera.
# --- Codigo v10 comentado (models/product_template.py l.57-84) ---
#         }
#
# class ProductProduct(models.Model):
#     _inherit = 'product.product'
#
#     @api.multi
#     def action_view_compras(self):
#         self.ensure_one()
#         action = self.env.ref('purchase.action_purchase_line_product_tree')
#         product_ids = self.with_context(active_test=False).product_tmpl_id.id
#
#         return {
#             'name': action.name,
#             'help': action.help,
#             'type': action.type,
#             'view_type': action.view_type,
#             'view_mode': action.view_mode,
#             'target': action.target,
#             'context': "{'default_product_id': " + str(self.id) + "}",
#             'res_model': action.res_model,
#             'domain': [ ('product_id.product_tmpl_id', '=', self.product_tmpl_id.id)],
#         }
#
#
#
# #   @api.model
# #   def create(self, vals):
# #       if vals.get('tipo_comp_fab') == "subcontratado" and vals.get('dpto_sub') not in ("compras","fabrica"):
# --- Fin codigo v10 comentado ---


class ProductSubcontrataRuta(models.Model):
    _name = "product.subcontrata.ruta"
    _description = "Rutas de Subcontratacion del Producto"

    @api.depends("nota")
    def _compute_nota(self):
        for ruta in self:
            ruta.nota_si = "SI" if ruta.nota else ""

    default_code = fields.Char(string="Referencia", related="product_id.default_code")
    product_id = fields.Many2one(
        comodel_name="product.template", string="Producto Subcontratacion"
    )
    tarifa_sub_id = fields.Many2one(
        comodel_name="product.subcontrata.tarifa",
        string="Tarifa Aplicada",
        ondelete="restrict",
    )
    factor_subcon = fields.Float(
        string="Factor Subcontratacion",
        digits="Product Price",
        help="El precio de la compra = Factor * precio del prov. * unidades ",
        default=1,
    )
    ubicacion_destino_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Destino",
        domain=[("ubi_es_subcontrata", "=", True)],
        required=True,
        help="Ubicacion destino de Subcontratacion.",
    )
    nota = fields.Text(
        string="Nota del componente",
        help="Nota utilizada en fabricacion para este componente",
    )
    nota_si = fields.Char(string="Nota", compute="_compute_nota", size=4, store=False)
    partner_subcontrata_id = fields.Many2one(
        comodel_name="res.partner",
        string="Partner para Subcontratar",
        related="tarifa_sub_id.partner_subcontrata_id",
        readonly=True,
    )
    precio_partner = fields.Float(
        string="Precio Partner",
        digits="Product Price",
        related="tarifa_sub_id.precio_partner",
        readonly=True,
    )
    cant_minima = fields.Float(
        string="Cantidad Minima",
        related="tarifa_sub_id.cant_minima",
        readonly=True,
        store=True,
    )
    dias_entrega = fields.Integer(string="Dias de entrega")
    active = fields.Boolean(string="Archivado", related="product_id.active")
    ubicacion_salida_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Salida",
        related="product_id.ubicacion_salida_id",
        help="Ubicacion de Salida para Subcontratacion.",
    )
    ubicacion_entrada_sub_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Entrada",
        related="product_id.ubicacion_entrada_sub_id",
        help="Ubicacion de Entrada para Subcontratacion.",
    )
    ver_desglose = fields.Boolean(
        default=False,
        help="Permite ver el desglose de precios en la orden listada",
    )
    uom_id = fields.Many2one(comodel_name="uom.uom", string="Ud. en Factor")
    secuencia = fields.Integer(default=1)
    tarifa_activa = fields.Boolean(
        default=False,
        help="Se marcara para definir la tarifa que esta activa de una "
        "proveedor determinado",
    )
