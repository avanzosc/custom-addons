# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import math
from datetime import datetime, timedelta

from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError


def _campo(record, nombre):
    """Valor de un campo que venia de modulos v10 que pueden no existir."""
    return record[nombre] if record and nombre in record._fields else False


class ProyectoOrder(models.Model):
    _name = "proyecto.order"
    _description = "Proyecto Orden"
    _inherit = ["mail.thread"]  # Para poner historia abajo
    _order = "id desc"

    @api.model
    def _ina_crear_secuencia(self):
        """Crea la secuencia solo si no existe.

        En la BD migrada de v10 la secuencia ya existe (con un xml id con
        espacios); no se crea otra para no repetir numeracion.
        """
        secuencias = self.env["ir.sequence"].with_context(active_test=False)
        if not secuencias.search_count([("code", "=", "proyecto.order")]):
            secuencias.sudo().create(
                {
                    "name": "Proyecto Code",
                    "code": "proyecto.order",
                    "padding": 4,
                    "use_date_range": True,
                    "prefix": "PY%(y)s",
                }
            )

    @api.depends("line_compras_ids.suger_id", "state")
    def _compute_suge_oc(self):
        for r in self:
            r.suge_oc = r.state in ("cancel", "close") or all(
                c.suger_id for c in r.line_compras_ids
            )

    @api.depends("line_fabrica_ids.suger_id", "state")
    def _compute_suge_of(self):
        for r in self:
            r.suge_of = r.state in ("cancel", "close") or all(
                c.suger_id for c in r.line_fabrica_ids
            )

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

    @api.depends("line_modifi_ids")
    def _compute_ver_modif(self):
        for r in self:
            r.proyecto_modif = bool(r.line_modifi_ids)

    name = fields.Char(
        string="Proyecto numero", required=True, copy=False, default="/", readonly=True
    )
    line_compras_ids = fields.One2many(
        "proyecto.order.compras", "proyecto_id", string="Compras criticas", copy=True
    )
    line_fabrica_ids = fields.One2many(
        "proyecto.order.fabrica",
        "proyecto_id",
        string="Fabricacion critica",
        copy=True,
    )
    state = fields.Selection(
        [
            ("draft", "Borrador"),
            ("ptecomercial", "Pte Comercial"),
            ("validado", "Pte Planos"),
            ("ptecliente", "Pte de cliente"),
            ("desarrollo", "En Desarrollo"),
            ("done", "Terminado"),
            ("activo", "Activo"),
            ("fabricado", "Fabricado"),
            ("close", "Cerrado"),
            ("cancel", "Cancelado"),
            ("modificar", "Modificar"),
        ],
        "Estado",
        required=True,
        tracking=True,  # Para poner historia abajo
        copy=False,
        default="draft",
    )
    proyecto = fields.Selection(
        [
            ("aparellaje", "1) Aparellaje"),
            ("inext", "3) Inext"),
            ("celdas", "7) Celdas"),
            ("centros", "8) Centros"),
            ("libre", "10) Libre SF6"),
        ],
        "Tipologia",
        default="centros",
    )
    asignado_id = fields.Many2one("res.users", string="Asignado a", copy=False)
    tipo = fields.Selection(
        [("externo", "Externo"), ("interno", "Interno")], default="externo"
    )
    descripcion = fields.Text()
    product_id = fields.Many2one("product.product", "Producto")
    # v10: domain=[('customer', '=', True)]; en v18 el campo es customer_rank.
    partner_id = fields.Many2one(
        "res.partner", string="Partner", domain=[("customer_rank", ">", 0)]
    )
    fecha_entrega = fields.Datetime(
        string="Fecha de Entrega",
        default=lambda self: datetime.now() + timedelta(days=30),
    )
    pedido_cliente = fields.Char()
    mercado = fields.Selection(
        [("nacional", "Nacional"), ("exporta", "Exportacion")],
        default="nacional",
    )
    cia_id = fields.Many2one("product.cia", string="Compañia")
    # zip_id: res.better.zip no existe en v18 (pasa a res.city.zip), y los ids
    # guardados en la BD no corresponden a los de res_city_zip. Se deja
    # comentado hasta migrar esos datos.
    # --- Codigo v10 comentado (models/proyecto_order.py l.111-111) ---
    #     zip_id = fields.Many2one('res.better.zip', 'C.P. de Instalacion')
    # --- Fin codigo v10 comentado ---
    direc = fields.Text("Lugar de Instalacion")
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
    cbt = fields.Selection(
        [
            ("suministro", "Suministro"),
            ("instal_sumi", "Instalacion y Suministro"),
            ("instal", "Instalacion"),
            ("no", "No lleva"),
        ],
        "CBT",
        default="suministro",
    )
    contadores = fields.Selection(
        [
            ("instal", "Instalacion"),
            ("suministro", "Suministro"),
            ("instal_sumi", "Instalacion, Suministro y Cableado"),
            ("instal_cable", "Instalacion y Cableado"),
        ],
        default="suministro",
    )
    enlaces_mt = fields.Selection(
        [
            ("suministro", "Suministro"),
            ("instal_sumi", "Instalacion y Suministro"),
            ("instal", "Instalacion"),
            ("no", "No lleva"),
        ],
        "Enlaces MT",
        default="suministro",
    )
    enlaces_bt = fields.Selection(
        [
            ("suministro", "Suministro"),
            ("instal_sumi", "Instalacion y Suministro"),
            ("instal", "Instalacion"),
            ("no", "No lleva"),
        ],
        "Enlaces BT",
        default="suministro",
    )
    equipo_segur = fields.Selection(
        [
            ("suministro", "Suministro"),
            ("instal_sumi", "Instalacion y Suministro"),
            ("instal", "Instalacion"),
            ("no", "No lleva"),
        ],
        "Equipo de seguridad",
        default="suministro",
        help="Equipo de seguridad y carteleria",
    )
    suge_oc = fields.Boolean(
        "Sugerencias Compra creadas", compute="_compute_suge_oc", default=False
    )
    suge_of = fields.Boolean(
        "Sugerencias Fabricacion ", compute="_compute_suge_of", default=False
    )
    resumen = fields.Char()
    line_ov_ids = fields.One2many(
        "proyecto.order.ov", "proyecto_id", string="Ord. Ventas", copy=False
    )
    line_of_ids = fields.One2many(
        "proyecto.order.of", "proyecto_id", string="Ord. Fabricacion", copy=False
    )
    line_os_ids = fields.One2many(
        "proyecto.order.os", "proyecto_id", string="Ord. Subcontratacion", copy=False
    )
    cantidad = fields.Float(digits="Product Unit of Measure", default=1)
    precio = fields.Float(digits="Product Price")
    tension1 = fields.Float("Tension 1 (kV)", related="tension.tension1")
    tension2 = fields.Float("Tension 2 (kV)", related="tension.tension2")
    intensidad = fields.Char(compute="_compute_calculo_intensidad", readonly=True)
    line_documen_ids = fields.One2many(
        "proyecto.docus", "proyecto_id", string="Documentos", copy=True
    )
    line_modifi_ids = fields.One2many(
        "proyecto.modificaciones",
        "proyecto_id",
        string="Modificaciones del Proyecto",
        copy=True,
    )
    proyecto_modif = fields.Boolean(
        "Proyecto Modificado", compute="_compute_ver_modif", default=False
    )
    line_final_ids = fields.One2many(
        "proyecto.final",
        "proyecto_id",
        string="Producto Final del Proyecto",
        copy=True,
    )
    presupuesto_id = fields.Many2one("sale.order", string="Presupuesto")
    pvp = fields.Float(string="Precio Venta", digits=(9, 2))
    plano_cli = fields.Text("Plano Cliente")
    contacto_name = fields.Char("Nombre del contacto")
    contacto_email = fields.Char("Email del contacto")
    instal_neutro = fields.Selection(
        [
            ("sin", "Sin Neutro"),
            ("aislado", "Neutro Aislado"),
            ("tierra", "Neutro Puesto a Tierra"),
        ],
        "Instalacion Neutro",
    )
    estudio_cober = fields.Boolean("Estudio de cobertura", default=False)
    datos_cs_iber = fields.Boolean("Datos CS Iberdrola", default=False)
    line_datoscs_ids = fields.One2many(
        "proyecto.order.datoscs",
        "proyecto_id",
        string="Lineas Datos CS Iberdrola",
        copy=False,
    )
    sintra_ok = fields.Boolean("Validado SINTRA", default=False)
    trafo_id = fields.Many2one("product.product", "Trafo", help="Referencia del Trafo")
    frecuencia = fields.Selection([("50", "50 Hz"), ("60", "60 Hz")], default="50")
    mail_estudio_cober = fields.Boolean("Enviado email estudio", default=False)
    cobertura = fields.Selection(
        [("hecho", "Hecho"), ("pte", "Pendiente")],
    )
    plano_envi = fields.Boolean("Planos Enviados", default=False)
    fecha_envio = fields.Datetime(string="Fecha de envio")
    planos_acep = fields.Boolean("Planos Aceptados", default=False)
    fecha_acept = fields.Datetime(string="Fecha Aceptada")
    material_clien = fields.Boolean("Material de cliente", default=False)
    pendiete_comercial = fields.Boolean("Pendiente Comercial", default=False)
    fto_voltaico = fields.Boolean("Fotovoltaico", default=False)
    rcarg_vehiulos = fields.Boolean("Recarga Vehiculos", default=False)
    # v10: domain=[('agent', '=', True)]. El campo agent lo crea el modulo OCA
    # de comisiones, que no esta instalado en v18: se quita el dominio.
    agente_id = fields.Many2one("res.partner", string="Agente")
    agente_email = fields.Char("eMail Agente", related="agente_id.email")
    proy_relacion = fields.Char("Proyecto Relacionado")

    _sql_constraints = [
        (
            "proyecto_orden__unique_code",
            "UNIQUE (name)",
            "El numero de proyecto debe ser unico!",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code("proyecto.order")
        return super().create(vals_list)

    # Esto lo que hace es que al marcar los Boolean se anada la fecha y cambie
    # al estado ptecliente y al estado desarrollo
    @api.onchange("plano_envi", "planos_acep", "pendiete_comercial")
    def onchange_planos(self):
        if self.pendiete_comercial:
            self.state = "ptecomercial"
        else:
            self.state = "validado"
        if self.plano_envi:
            self.fecha_envio = fields.Datetime.now()
            self.state = "ptecliente"
        else:
            self.fecha_envio = False
        if self.planos_acep:
            self.fecha_acept = fields.Datetime.now()
            self.state = "desarrollo"
        else:
            self.fecha_acept = False

    # v10: onchange_zip_id rellenaba la direccion desde zip_id
    # (res.better.zip), campo que no se migra (ver zip_id arriba).

    def write(self, vals):
        res = super().write(vals)
        if vals.get("fecha_entrega"):
            for proyecto in self:
                self.env["proyecto.sugerencia.critica.compra"].search(
                    [("proyecto_id", "=", proyecto.id)]
                ).write({"fecha_necesaria": proyecto.fecha_entrega})
        return res

    @api.ondelete(at_uninstall=False)
    def _unlink_except_borrador(self):
        if self.filtered(lambda p: p.state not in ("draft", "cancel")):
            raise UserError(_("Solo se puede borrar en estado borrador."))

    def action_cancel(self):
        self.write({"state": "cancel"})

    def action_validar(self):
        for proyecto in self:
            if not proyecto.asignado_id:
                raise UserError(_("Tienes que asignar una persona."))
        # v10 escribia tambien 'fecha_cambio_estado', que no es un campo (v10
        # lo ignoraba con un aviso; v18 da error).
        self.write({"state": "validado"})
        return True

    def action_poner_borrador(self):
        self.write({"state": "draft"})

    def action_abrir(self):
        self.write({"state": "desarrollo"})
        return True

    def action_close(self):
        self.write({"state": "close"})
        for modelo in (
            "proyecto.sugerencia.critica.compra",
            "proyecto.sugerencia.critica.fabrica",
        ):
            self.env[modelo].search([("proyecto_id", "in", self.ids)]).unlink()
        return True

    def action_done(self):
        self.write({"state": "done"})
        return True

    def action_fabricado(self):
        self.write({"state": "fabricado"})
        return True

    def action_activo(self):
        for proyecto in self:
            if not proyecto.line_final_ids:
                raise UserError(_("No tiene ningun producto final."))
            if not proyecto.line_final_ids.filtered("order_ven_id"):
                proyecto.action_crear_ov()
        self.write({"state": "activo"})
        return True

    def action_crea_sug_oc(self):
        self.env["proyecto.sugerencia.critica.compra"].generar_suger(self.id)
        return True

    def action_crea_sug_of(self):
        self.env["proyecto.sugerencia.critica.fabrica"].generar_suger(self.id)
        return True

    def _accion_filtrada(self, xml_id, context=None):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(xml_id)
        action["domain"] = [("proyecto_id", "=", self.id)]
        if context is not None:
            action["context"] = context
        return action

    def action_ver_suge_oc(self):
        return self._accion_filtrada("ina_md_proyectos.action_proyecto_compra_critica")

    def action_ver_suge_of(self):
        return self._accion_filtrada("ina_md_proyectos.action_proyecto_fabric_critica")

    def action_ver_ventas(self):
        return self._accion_filtrada("sale.action_orders", context={})

    def action_ver_fabrica(self):
        return self._accion_filtrada("mrp.mrp_production_action", context={})

    # **** CREAR OV ****
    def action_crear_ov(self):
        sale_line_obj = self.env["sale.order.line"]
        wcia = self.env.ref("base.main_company")
        for r in self:
            partner = r.partner_id
            lineas = r.line_final_ids.filtered(lambda p: not p.order_ven_id)
            for p in lineas:
                if not p.product_id.sale_ok:
                    raise UserError(
                        _(
                            "El producto %s No esta marcado como vendible. No se "
                            "puede crear la Ord. Venta.",
                            p.product_id.default_code,
                        )
                    )
            if not r.partner_id:
                raise UserError(
                    _("Parece que no tiene Cliente, No se puede crear la Ord. Venta.")
                )
            # Si algun producto ya tiene OV, las lineas nuevas van a esa OV
            orden_venta = r.line_final_ids.filtered("order_ven_id")[-1:].order_ven_id
            if not orden_venta:
                orden_venta = self.env["sale.order"].create(
                    {
                        "origin": r.name,
                        "partner_id": r.partner_id.id,
                        "date_order": fields.Datetime.now(),
                        # v10: requested_date -> v18: commitment_date
                        "commitment_date": r.fecha_entrega,
                        "company_id": wcia.id,
                        "fiscal_position_id": partner.property_account_position_id.id,
                        # v10 usaba el plazo de pago de proveedor del cliente
                        "payment_term_id": partner.property_supplier_payment_term_id.id,
                        "proyecto_id": r.id,
                        "client_order_ref": r.pedido_cliente,
                    }
                )
            for p in lineas:
                company_taxes = p.product_id.taxes_id.filtered(
                    lambda t: t.company_id.id == wcia.id
                )
                sale_line_obj.create(
                    {
                        "order_id": orden_venta.id,
                        "product_uom_qty": p.cantidad,
                        "product_id": p.product_id.id,
                        "product_uom": p.product_id.uom_po_id.id,
                        "price_unit": p.precio or 1,
                        "tax_id": [(6, 0, company_taxes.ids)],
                    }
                )
                p.write({"order_ven_id": orden_venta.id})

    # **** CREAR OF ****
    def action_crear_of(self, linea):
        production_obj = self.env["mrp.production"]
        for r in self:
            for p in linea:
                product = p.product_id
                walmacen = self.env["stock.warehouse"].search([], limit=1).id
                if not walmacen:
                    raise UserError(_("Configure correctamente el almacen."))
                picking_type = self.env["stock.picking.type"].search(
                    [("code", "=", "mrp_operation"), ("warehouse_id", "=", walmacen)],
                    limit=1,
                )
                bom = product.bom_ids[:1]
                val = {
                    "origin": r.name,
                    "product_id": product.id,
                    "product_uom_id": product.uom_id.id,
                    "product_qty": p.cantidad,
                    "bom_id": bom.id,
                    # v10: date_planned_start -> v18: date_start
                    "date_start": fields.Datetime.now(),
                    "proyecto_id": r.id,
                }
                if picking_type:
                    val["picking_type_id"] = picking_type.id
                # v10: ubicaciones de la categoria / tipo de producto
                for campo, destino in (
                    ("location_consumo_id", "location_src_id"),
                    ("location_pte_id", "location_dest_id"),
                ):
                    ubicacion = _campo(product.categ_id, campo) or _campo(
                        _campo(product, "product_type"), campo
                    )
                    if ubicacion:
                        val[destino] = ubicacion.id
                if "revision_producto" in production_obj._fields:
                    val["revision_producto"] = _campo(bom, "revision")
                orden_fabrica = production_obj.create(val)
                p.write({"order_fab_id": orden_fabrica.id})

    # **** CREAR SUBCON ****
    def action_crear_subcon(self, linea):
        for r in self:
            for p in linea:
                tmpl = p.product_id.product_tmpl_id
                sub_id = self.env["order.subcontrata"].create(
                    {
                        "state": "draft",
                        "product_id": p.product_id.id,
                        "cantidad": p.cantidad if p.cantidad > 0 else 1,
                        "location_id": tmpl.ubicacion_salida_id.id,
                        "location_entrada_id": tmpl.ubicacion_entrada_sub_id.id,
                        "date": fields.Datetime.now(),
                        "origen": r.name,
                        "proyecto_id": r.id,
                    }
                )
                sub_id.action_crear_linea()
                p.write({"order_sub_id": sub_id.id})

    def _marcar_producto_fabricado(self, product):
        """v10: al terminar la OF / subcontratacion de un producto final se
        marca como fabricado; si lo estan todos, el proyecto pasa a fabricado."""
        for proyecto in self:
            proyecto.line_final_ids.filtered(
                lambda r: r.product_id == product
            ).fabricado = True
            if all(proyecto.line_final_ids.mapped("fabricado")):
                proyecto.action_fabricado()

    def _ina_enviar_email(self, asunto, cuerpo_html, enviar_a):
        """Envia un email con el correo de Odoo.

        Migracion v18: v10 lo enviaba con smtplib contra office365 con usuario
        y contrasena en el codigo. Ahora se usa el servidor de correo saliente
        configurado en Odoo y el correo queda registrado en el registro.
        """
        self.ensure_one()
        destino = ",".join(e.strip() for e in (enviar_a or "").split(",") if e.strip())
        if not destino:
            return False
        mail = (
            self.env["mail.mail"]
            .sudo()
            .create(
                {
                    "subject": asunto,
                    "body_html": cuerpo_html,
                    "email_from": "informes@inael.com",
                    "email_to": destino,
                    "model": self._name,
                    "res_id": self.id,
                    "auto_delete": False,
                }
            )
        )
        mail.send()
        return mail

    def icon_email(self):
        self.ensure_one()
        if not self.estudio_cober:
            raise UserError(_("No esta marcado el estudio de cobertura."))
        cuerpo = Markup(
            "<h4>Estudio de cobertura</h4>Enviado por {}<br/><br/><br/><br/>"
        ).format((self.env.user.name or "").strip())
        self._ina_enviar_email(
            "Estudio de cobertura proyecto " + self.name.strip(),
            cuerpo,
            "sguzman@inael.com,ivalbuena@inael.com,toboso@inael.com,"
            "dmonteagudo@inael.com",
        )
        self.write({"mail_estudio_cober": True})
        self.message_post(body=_("Solicitado estudio cobertura "))
        return True


class ProyectoOrderCompras(models.Model):
    _name = "proyecto.order.compras"
    _description = "Proyectos compras criticas"

    @api.depends("suger_id", "proyecto_id.state")
    def _compute_suge_creada(self):
        for r in self:
            r.suger_creada = bool(r.suger_id) or r.proyecto_id.state in (
                "cancel",
                "close",
            )

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    product_id = fields.Many2one(
        "product.product",
        string="Producto",
        domain=[("purchase_ok", "=", True)],
        required=True,
    )
    product_qty = fields.Float(string="Cantidad", digits="Product Unit of Measure")
    order_id = fields.Many2one(
        "purchase.order", string="O.C.", readonly=True, copy=False
    )
    suger_id = fields.Many2one(
        "proyecto.sugerencia.critica.compra",
        string="Sugerencia",
        readonly=True,
        copy=False,
    )
    suger_creada = fields.Boolean(
        "Sugerencia creada", default=False, compute="_compute_suge_creada"
    )
    fecha_acti = fields.Datetime("Fecha activacion")

    def unlink(self):
        for compra in self:
            if compra.order_id and compra.order_id.state != "cancel":
                raise UserError(
                    _("No puedes borrar esta linea porque tiene Ord. Compra .")
                )
            compra.suger_id.unlink()  # borro sugerencia

        return super().unlink()


class ProyectoOrderFabrica(models.Model):
    _name = "proyecto.order.fabrica"
    _description = "Proyectos Fabricacion critica"

    @api.depends("suger_id", "proyecto_id.state")
    def _compute_suge_creada(self):
        for r in self:
            r.suger_creada = bool(r.suger_id) or r.proyecto_id.state in (
                "cancel",
                "close",
            )

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    product_id = fields.Many2one("product.product", string="Producto", required=True)
    product_qty = fields.Float(string="Cantidad", digits="Product Unit of Measure")
    order_id = fields.Many2one(
        "mrp.production", string="O.F.", readonly=True, copy=False
    )
    suger_id = fields.Many2one(
        "proyecto.sugerencia.critica.fabrica",
        string="Sugerencia",
        readonly=True,
        copy=False,
    )
    suger_creada = fields.Boolean(
        "Sugerencia creada", default=False, compute="_compute_suge_creada"
    )

    def unlink(self):
        for fab in self:
            if fab.order_id and fab.order_id.state != "cancel":
                raise UserError(
                    _("No puedes borrar esta linea porque tiene Ord. Fabricacion .")
                )
            fab.suger_id.unlink()  # borro sugerencia

        return super().unlink()


class ProyectoOrderOv(models.Model):
    _name = "proyecto.order.ov"
    _description = "Proyectos Ventas"

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    order_id = fields.Many2one("sale.order", string="Ord. Ventas")


class ProyectoOrderOf(models.Model):
    _name = "proyecto.order.of"
    _description = "Proyectos Fabrica"

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    order_id = fields.Many2one("mrp.production", string="Ord. Fabricacion")


class ProyectoOrderOs(models.Model):
    _name = "proyecto.order.os"
    _description = "Proyectos Subcon"

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    order_id = fields.Many2one("order.subcontrata", string="Ord. Subcontratacion")


class ProyectoOrderDatoscs(models.Model):
    _name = "proyecto.order.datoscs"
    _description = "Proyectos Datos CS Iberdrola"

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    product_id = fields.Many2one("product.product", string="Producto", required=True)
    marca = fields.Char()
    mac = fields.Char("MAC")
    num_serie = fields.Char("Num. Serie")
