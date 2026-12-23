# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import math

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ProyectodisOrder(models.Model):
    _name = "proyectodis.order"
    _description = "proyecto Diseño Orden"
    _inherit = ["mail.thread"]  # Para poner historia abajo
    _order = "id desc"

    @api.depends("line_etapas_ids", "state")
    def _compute_etapas(self):
        for r in self:
            r.etapas = bool(r.line_etapas_ids) or r.state in ("cancel", "close")

    @api.depends("poten_trafo", "tension1", "tension2")
    def _compute_calculo_intensidad(self):
        for r in self:
            w_i_1 = w_i_2 = 0.0
            if r.tension1 and r.poten_trafo:
                w_i_1 = round(r.poten_trafo.name / (r.tension1 / math.sqrt(3)), 2)
            if r.tension2 and r.poten_trafo:
                w_i_2 = round(r.poten_trafo.name / (r.tension2 / math.sqrt(3)), 2)
            w_i = str(w_i_1)
            if w_i_2:
                w_i += " / " + str(w_i_2)
            r.intensidad = w_i

    name = fields.Char(
        string="proyecto diseño num",
        required=True,
        copy=False,
        default="/",
        readonly=True,
    )
    state = fields.Selection(
        [
            ("draft", "Borrador"),
            ("inicial", "Datos Iniciales"),
            ("realiza", "Realizacion"),
            ("fabrica", "Fabricacion"),
            ("verifica", "Ensayos"),
            ("valida", "Validacion"),
            ("close", "Cerrado"),
            ("cancel", "Cancelado"),
        ],
        "Estado",
        required=True,
        tracking=True,
        copy=False,
        default="draft",
    )
    proyectodis = fields.Selection(
        [
            ("aparellaje", "1) Aparellaje"),
            ("inext", "3) Inext"),
            ("celdas", "7) Celdas"),
            ("centros", "8) Centros"),
        ],
        "Tipologia",
        default="centros",
    )
    asignado_id = fields.Many2one("res.users", string="Asignado a", copy=False)
    descripcion = fields.Text()
    mercado = fields.Selection(
        [("nacional", "Nacional"), ("exporta", "Exportacion")],
        default="nacional",
    )
    cia_id = fields.Many2one("product.cia", string="Compañia")
    observa = fields.Text("Otra Informacion/embalaje/accesorios incluidos")
    tension = fields.Many2one("proyecto.tension", "Tension (kV)")
    motorizacion = fields.Boolean(default=False)
    moto_tension = fields.Many2one("proyecto.tension_motori", "Tension Motorizacion")
    rele_proteccion = fields.Boolean("Rele de Proteccion", default=False)
    poten_trafo = fields.Many2one("proyecto.potencia", "Potencia Transformador (kV)")
    hormigon = fields.Char()
    tierras = fields.Boolean(default=False)
    alumbrado = fields.Boolean(default=False)
    tension_nominal = fields.Many2one("proyecto.tension", "Tension Nominal (kV)")
    trafo_1 = fields.Boolean(default=False)
    trafo_2 = fields.Boolean(default=False)
    celdas = fields.Text("Celdas(Descripcion)")
    funciones_rele = fields.Char("Funciones de proteccion del rele")
    fusibles = fields.Boolean(default=False)
    tension1 = fields.Float("Tension 1 (kV)", related="tension.tension1")
    tension2 = fields.Float("Tension 2 (kV)", related="tension.tension2")
    intensidad = fields.Char(compute="_compute_calculo_intensidad", readonly=True)
    # --- Codigo v10 comentado (models/proyectodis_order.py l.94-100) ---
    # #   ini_tex = fields.Text("Datos Iniciales")
    # #   ini_fecha_ini = fields.Datetime(string='Fecha Inicio'  )
    # #   ini_fecha_fin = fields.Datetime(string='Fecha Fin'  )
    # #   ini_validado = fields.Boolean("Validado", default=False)
    # #   ini_verificado = fields.Boolean("Verificado", default=False)
    # #   ini_dpto_id = fields.Many2one('hr.department', 'Dpto. Responsable', )
    # #   rea_tex = fields.Text("Datos Iniciales")
    # --- Fin codigo v10 comentado ---
    etapas = fields.Boolean("Etapas creadas", compute="_compute_etapas", default=False)
    # v10: domain=[('customer', '=', True)]; en v18 el campo es customer_rank.
    partner_id = fields.Many2one(
        "res.partner", string="Partner", domain=[("customer_rank", ">", 0)]
    )
    line_etapas_ids = fields.One2many(
        "proyectodis.etapas", "proyectodis_id", string="Etapas", copy=True
    )
    line_compras_ids = fields.One2many(
        "proyectodis.order.compras",
        "proyectodis_id",
        string="Compras criticas",
        copy=True,
    )
    line_documen_ids = fields.One2many(
        "proyectodis.docus", "proyectodis_id", string="Documentos", copy=True
    )
    line_modifi_ids = fields.One2many(
        "proyectodis.modificaciones",
        "proyectodis_id",
        string="Modificaciones del proyecto",
        copy=True,
    )

    _sql_constraints = [
        (
            "proyectodis_orden__unique_code",
            "UNIQUE (name)",
            "El numero de proyecto diseño debe ser unico!",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code("proyectodis.order")
        return super().create(vals_list)

    @api.model
    def _ina_crear_secuencia(self):
        """Crea la secuencia solo si no existe.

        En la BD migrada de v10 la secuencia ya existe (con un xml id con
        espacios); no se crea otra para no repetir numeracion.
        """
        secuencias = self.env["ir.sequence"].with_context(active_test=False)
        if not secuencias.search_count([("code", "=", "proyectodis.order")]):
            secuencias.sudo().create(
                {
                    "name": "Proyecto Diseno Code",
                    "code": "proyectodis.order",
                    "padding": 4,
                    "use_date_range": True,
                    "prefix": "PD%(y)s",
                }
            )

    # v10: onchange_zip_id no se migra: el campo zip_id no existia en este
    # modelo (era una copia del de proyecto.order) y el onchange no se usaba.

    @api.ondelete(at_uninstall=False)
    def _unlink_except_borrador(self):
        if self.filtered(lambda p: p.state not in ("draft", "cancel")):
            raise UserError(_("Solo se puede borrar en estado borrador o cancelado."))

    def action_cancel(self):
        self.write({"state": "cancel"})
        return True

    def action_close(self):
        self.write({"state": "close"})
        return True

    # v10: action_validar no se migra. Era una copia del de proyecto.order,
    # no se llamaba desde ninguna vista y escribia el estado 'validado', que
    # no existe en este modelo (en v18 daria error).

    def action_crear_etapas(self):
        for proyecto in self:
            if proyecto.line_etapas_ids:
                raise UserError(_("Las etapas ya estan creadas "))
            self.env["proyectodis.etapas"].create(
                [
                    {"proyectodis_id": proyecto.id, "etapa": etapa}
                    for etapa in ("inicial", "realiza", "fabrica", "ensayo", "valida")
                ]
            )
        return True


class ProyectodisEtapas(models.Model):
    _name = "proyectodis.etapas"
    _description = "proyectodis Etapas"

    proyectodis_id = fields.Many2one(
        "proyectodis.order",
        string="Proyecto diseño ingenieria",
        ondelete="cascade",
    )
    etapa = fields.Selection(
        [
            ("inicial", "Datos Iniciales"),
            ("realiza", "Realizacion"),
            ("fabrica", "Fabricacion"),
            ("ensayo", "Ensayos"),
            ("valida", "Validacion"),
            ("close", "Cerrado"),
        ],
        required=True,
    )
    eta_tex = fields.Text("Descripcion")
    eta_fecha_ini = fields.Datetime(string="Fecha Inicio Planif.")
    eta_fecha_fin = fields.Datetime(string="Fecha Fin Planif.")
    eta_fecha_ini_real = fields.Datetime(string="Fecha Inicio Real")
    eta_fecha_fin_real = fields.Datetime(string="Fecha Fin Real")
    eta_validado = fields.Boolean("Realizado", default=False)
    eta_verificado = fields.Boolean("Verificado", default=False)
    eta_dpto_id = fields.Many2one("hr.department", "Dpto. Responsable")
    eta_fechas_ok = fields.Boolean("Fechas Bloqueadas")

    def action_cerrar_fechas(self):
        for etapa in self:
            if not etapa.eta_fecha_ini or not etapa.eta_fecha_fin:
                raise UserError(
                    _("Tienes que establecer ambas fechas inciales para bloquear")
                )
        self.write({"eta_fechas_ok": True})


class ProyectodisOrderCompras(models.Model):
    _name = "proyectodis.order.compras"
    _description = "proyectodis compras criticas"

    proyectodis_id = fields.Many2one(
        "proyectodis.order",
        string="Proyecto diseño ingenieria",
        ondelete="cascade",
    )
    product_id = fields.Many2one(
        "product.product",
        string="Producto",
        domain=[("purchase_ok", "=", True)],
        required=True,
    )
    product_qty = fields.Float(string="Cantidad", digits="Product Unit of Measure")
