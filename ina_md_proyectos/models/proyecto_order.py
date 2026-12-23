# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# Migracion v18: solo se migran los objetos y campos nuevos (con sus computes
# y defaults). El resto del codigo v10 queda comentado.
import math
from datetime import datetime, timedelta

from odoo import api, fields, models

# --- Codigo v10 comentado (models/proyecto_order.py l.11-14) ---
# # para correo
# from smtplib import SMTP
# from email.MIMEMultipart import MIMEMultipart
# from email.MIMEText import MIMEText
# --- Fin codigo v10 comentado ---


class ProyectoOrder(models.Model):
    _name = "proyecto.order"
    _description = "Proyecto Orden"
    _inherit = ["mail.thread"]  # Para poner historia abajo
    _order = "id desc"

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
        string="Datos CS Iberdrola",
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

    # --- Codigo v10 comentado (models/proyecto_order.py l.219-258) ---
    #     #Esto lo que hace es que al marcar los Boolean se anada la fecha y cambie al estado ptecliente y al estado desarrollo
    #     @api.onchange('plano_envi','planos_acep','pendiete_comercial')
    #     def onchange_planos(self):
    #         if self.pendiete_comercial:
    #             self.state = 'ptecomercial'
    #         else:
    #             self.state = 'validado'
    #
    #         if self.plano_envi:
    #             self.fecha_envio = datetime.now()
    #             self.state = 'ptecliente'
    #         else:
    #             self.fecha_envio = False
    #
    #         if self.planos_acep:
    #             self.fecha_acept = datetime.now()
    #             self.state = 'desarrollo'
    #         else:
    #             self.fecha_acept = False
    #
    #     @api.onchange('zip_id')
    #     def onchange_zip_id(self):
    #         w_n = False
    #         if self.zip_id:
    #            w_n =self.zip_id.name +" " + self.zip_id.city +"\n"
    #            w_n+=self.zip_id.state_id.name +"\n"
    #            w_n+=self.zip_id.country_id.name +"\n"
    #         self.direc = w_n
    #
    #     @api.multi
    #     def write(self, vals):
    #         res = super(ProyectoOrder, self).write(vals)
    #         if vals.get('fecha_entrega'):
    #            sug_obj=self.env['proyecto.sugerencia.critica.compra']
    #            cond=[('proyecto_id','=',self.id)]
    #            sug_ids = sug_obj.search(cond)
    #            for r in sug_ids:
    #                r.write({'fecha_necesaria':self.fecha_entrega})
    #         return res
    #
    # --- Fin codigo v10 comentado ---

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code("proyecto.order")
        return super().create(vals_list)

    # --- Codigo v10 comentado (models/proyecto_order.py l.265-695) ---
    #     @api.multi
    #     def unlink(self):
    #         if self.state not in ('draft','cancel' ) :
    #             raise exceptions.Warning(
    #                     _("Solo se puede borrar en estado borrador." ))
    #
    #         return super(ProyectoOrder, self).unlink()
    #
    #     @api.multi
    #     def action_cancel(self):
    #
    # #       for r in self.line_compras_ids:
    # #           if r.order_id and r.order_id.state!='cancel' :
    # #              raise exceptions.Warning(
    # #                 _("Tiene Orden de Compra Critica, no se puede cancelar. Cancele la Orden primero. " ) )
    # #       for r in self.line_fabrica_ids:
    # #           if r.order_id and r.order_id.state!='cancel' :
    # #              raise exceptions.Warning(
    # #                 _("Tiene Orden de Fabrica Critica, no se puede cancelar.  Cancele la Orden primero." ) )
    # #
    # #       for r in self.line_final_ids:
    # #           if r.order_ven_id and r.order_ven_id.state!='cancel':
    # #              raise exceptions.Warning(
    # #                 _("Tiene Orden de Venta creada, no se puede cancelar.  Cancele la Orden primero." ) )
    # #           if r.order_fab_id and r.order_fab_id.state!='cancel':
    # #              raise exceptions.Warning(
    # #                 _("Tiene Orden de Fabrica creada, no se puede cancelar.  Cancele la Orden primero." ) )
    # #           if r.order_sub_id and r.order_sub_id.state!='cancel':
    # #              raise exceptions.Warning(
    # #                 _("Tiene Orden de Subcon creada, no se puede cancelar.  Cancele la Orden primero." ) )
    #
    #         self.write({'state': 'cancel'})
    #
    #     @api.multi
    #     def action_validar(self):
    #         if not self.asignado_id :
    #            raise exceptions.Warning(
    #                  _("Tienes que asignar una persona." ) )
    #         self.write({'state':'validado','fecha_cambio_estado':datetime.now() })
    #         return True
    #
    #     @api.multi
    #     def action_poner_borrador(self):
    #         self.write({'state': 'draft'})
    #
    #     @api.multi
    #     def action_abrir(self):
    #         self.write({'state':'desarrollo'})
    #         return True
    #
    #     @api.multi
    #     def action_close(self):
    #         self.write({'state':'close'})
    #
    #         sug_obj=self.env['proyecto.sugerencia.critica.compra']
    #         cond=[('proyecto_id','=',self.id)]
    #         sug_ids = sug_obj.search(cond)
    #         for r in sug_ids:
    #             r.unlink()
    #
    #         sug_obj=self.env['proyecto.sugerencia.critica.fabrica']
    #         cond=[('proyecto_id','=',self.id)]
    #         sug_ids = sug_obj.search(cond)
    #         for r in sug_ids:
    #             r.unlink()
    #
    # #       for c in self.line_compras_ids:
    # #          c.suger_id=False
    # #       for c in self.line_fabrica_ids:
    # #          c.suger_id=False
    #
    #         return True
    #     @api.multi
    #     def action_done(self):
    #         self.write({'state':'done'})
    #         return True
    #     @api.multi
    #     def action_fabricado(self):
    #         self.write({'state':'fabricado'})
    #         return True
    #     @api.multi
    #     def action_activo(self):
    #
    #         if not self.line_final_ids:
    #            raise exceptions.Warning(
    #               _("No tiene ningun producto final." ) )
    #
    #  # reviso que todos los productos sean vendibles
    #         for p in self.line_final_ids:
    #             if p.order_ven_id:
    #                self.write({'state':'activo'})
    #                return True
    #
    #         self.action_crear_ov()
    #
    #
    # #       for r in self.line_final_ids:
    # #           if r.product_id.tipo_comp_fab=="fabricado":
    # #              self.action_crear_of(r)
    # #           if r.product_id.tipo_comp_fab=="subcontratado":
    # #              self.action_crear_subcon(r)
    #
    #         self.write({'state':'activo'})
    #         return True
    #
    #     @api.multi
    #     def action_crea_sug_oc(self):
    #         sug_obj=self.env['proyecto.sugerencia.critica.compra']
    #         sug_obj.generar_suger(self.id)
    #         #for line in self.line_compras_ids:
    #         #    line.suger_creada = True
    #         return True
    #
    #     @api.multi
    #     def action_crea_sug_of(self):
    #         sug_obj=self.env['proyecto.sugerencia.critica.fabrica']
    #         sug_obj.generar_suger(self.id)
    #         return True
    #
    #     @api.multi
    #     def action_ver_suge_oc(self):
    #
    #         self.ensure_one()
    #         action = self.env.ref('ina_md_proyectos.action_proyecto_compra_critica')
    #
    #         return {
    #             'name': action.name,
    #             'help': action.help,
    #             'type': action.type,
    #             'view_type': action.view_type,
    #             'view_mode': action.view_mode,
    #             'target': action.target,
    #             'res_model': action.res_model,
    #             'domain': [ ('proyecto_id', '=', self.id)],
    #         }
    #     @api.multi
    #     def action_ver_suge_of(self):
    #
    #         self.ensure_one()
    #         action = self.env.ref('ina_md_proyectos.action_proyecto_fabric_critica')
    #
    #         return {
    #             'name': action.name,
    #             'help': action.help,
    #             'type': action.type,
    #             'view_type': action.view_type,
    #             'view_mode': action.view_mode,
    #             'target': action.target,
    #             'res_model': action.res_model,
    #             'domain': [ ('proyecto_id', '=', self.id)],
    #         }
    #     @api.multi
    #     def action_ver_ventas(self):
    #         self.ensure_one()
    #         action = self.env.ref('sale.action_orders')
    #
    #         return {
    #             'name': action.name,
    #             'help': action.help,
    #             'type': action.type,
    #             'view_type': action.view_type,
    #             'view_mode': action.view_mode,
    #             'target': action.target,
    #             'res_model': action.res_model,
    #             'context': "{}",
    #             'domain': [ ('proyecto_id', '=', self.id)],
    #         }
    #     @api.multi
    #     def action_ver_fabrica(self):
    #         self.ensure_one()
    #         action = self.env.ref('mrp.act_product_mrp_production')
    #
    #         return {
    #             'name': action.name,
    #             'help': action.help,
    #             'type': action.type,
    #             'view_type': action.view_type,
    #             'view_mode': action.view_mode,
    #             'target': action.target,
    #             'res_model': action.res_model,
    #             'context': "{}",
    #             'domain': [ ('proyecto_id', '=', self.id)],
    #         }
    #
    # # @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    # #**** CREAR OV **************************************************************************************************************************
    #
    #     @api.multi
    #     def action_crear_ov(self):
    #
    #         SaleOrder = self.env['sale.order']
    #         SaleOrderLine = self.env['sale.order.line']
    #
    #         hoy=fields.datetime.now()
    #
    #         w_ventas_creadas=False
    #  # reviso si algun producto tiene linea de venta creada para NO meter mas lineas en la OV
    #         for p in self.line_final_ids:
    #             if p.order_ven_id :
    #                orden_venta=p.order_ven_id
    #                w_ventas_creadas=True
    #
    #  # reviso que todos los productos sean vendibles
    #         for p in self.line_final_ids:
    #             if p.order_ven_id:
    #                continue
    #             if not p.product_id.sale_ok:
    #                raise exceptions.Warning(_( 'El producto %s No esta marcado como vendible. No se puede crear la Ord. Venta.' ) %(p.product_id.default_code) )
    #                return True
    #
    #         for r  in self :
    #             wcia = self.env.ref('base.main_company')
    #             if not self.partner_id:
    #                raise exceptions.Warning(_( 'Parece que no tiene Cliente, No se puede crear la Ord. Venta.' ))
    #                continue
    #
    # #           walmacen=self.env['stock.warehouse'].search([], limit=1).id
    # #           if not walmacen:
    # #               raise exceptions.Warning(_( 'Configure correctamente el almacen.' ))
    # #           picking_type_id = self.env['stock.picking.type'].search([
    # #               ('code', '=', 'outgoing'), ('warehouse_id', '=', walmacen)
    # #           ], limit=1)
    # #           if not picking_type_id:
    # #               picking_type_id = SaleOrder.sudo()._default_picking_type()
    #
    #             if not w_ventas_creadas:
    #                val = {
    #                'name': self.env['ir.sequence'].sudo().next_by_code('sale.order'),
    #                'origin': r.name,
    #                'partner_id': r.partner_id.id,
    # #              'picking_type_id': picking_type_id.id,
    #                'date_order': hoy,
    #                'requested_date':r.fecha_entrega,
    #                'company_id': wcia.id,
    #                'fiscal_position_id': r.partner_id.property_account_position_id.id,
    #                'payment_term_id': r.partner_id.property_supplier_payment_term_id.id,
    #                'proyecto_id': r.id,
    #                'client_order_ref':r.pedido_cliente,
    #                }
    #
    #             orden_venta = SaleOrder.create( val )
    #             orden_venta.warehouse_id = orden_venta.type_id.warehouse_id  # pongo el almacen
    #
    #             for p in self.line_final_ids:
    #                if p.order_ven_id:
    #                   continue
    #                taxes = p.product_id.taxes_id
    #                # fetch taxes by company
    #                company_taxes = [tax_rec.id for tax_rec in taxes if tax_rec.company_id.id == wcia.id]
    #                val = {
    #                 'order_id': orden_venta.id,
    #                 'product_uom_qty': p.cantidad,
    #                 'product_id': p.product_id and p.product_id.id or False,
    #                 'product_uom': p.product_id and p.product_id.uom_po_id.id ,
    #                 'price_unit': p.precio or 1,
    #                 'company_id': wcia.id,
    #                 'tax_id': [(6, 0, company_taxes)],
    #                }
    #
    #                SaleOrderLine.create(val)
    #                p.write( {'order_ven_id':orden_venta.id} )
    #
    # #              val={
    # #                 'proyecto_id':r.id,
    # #                 'order_id':orden_venta.id,
    # #              }
    # #           self.env['proyecto.order.ov'].create(val)
    #
    # # @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    # #**** CREAR OF **************************************************************************************************************************
    #
    #     @api.multi
    #     def action_crear_of(self, linea):
    #
    #         PurchaseOrderFab = self.env['mrp.production']
    #         hoy=fields.datetime.now()
    #         for r in self:
    #           for p in linea:
    #             wcia_id = self.env.ref('base.main_company')
    # #Creo la OF
    #             wubicacion_consumo=0
    #             if p.product_id.categ_id.location_consumo_id:
    #                wubicacion_consumo=p.product_id.categ_id.location_consumo_id.id
    #             elif p.product_id.product_type.location_consumo_id:
    #                wubicacion_consumo=p.product_id.product_type.location_consumo_id.id
    #
    #             wubicacion_destino=0
    #             if p.product_id.categ_id.location_pte_id:
    #                wubicacion_destino=p.product_id.categ_id.location_pte_id.id
    #             elif p.product_id.product_type.location_pte_id:
    #                wubicacion_destino=p.product_id.product_type.location_pte_id.id
    #
    #             walmacen=self.env['stock.warehouse'].search([], limit=1).id
    #             if not walmacen:
    #                 raise exceptions.Warning(_( 'Configure correctamente el almacen.' ))
    #
    #             picking_type_id = self.env['stock.picking.type'].search([
    #                 ('code', '=', 'mrp_operation'), ('warehouse_id', '=', walmacen)
    #             ], limit=1)
    #             if not picking_type_id:
    #                 picking_type_id = PurchaseOrderFab.sudo()._get_default_picking_type()
    #
    #             val = {
    #                 'name': self.env['ir.sequence'].sudo().next_by_code('mrp.production'),
    #                 'origin': self.name,
    #                 'picking_type_id': picking_type_id.id,
    #                 'product_id': p.product_id and p.product_id.id or False,
    #                 'product_uom_id': p.product_id.uom_id.id,
    #                 'product_qty': p.cantidad,
    #                 'bom_id': p.product_id.bom_ids.id,
    #                 'location_src_id': wubicacion_consumo,
    #                 'location_dest_id': wubicacion_destino,
    #                 'date_planned_start': hoy,
    #                 'revision_producto': p.product_id.bom_ids.revision,
    #                 'proyecto_id': r.id,
    #                 }
    #
    #             orden_fabrica = PurchaseOrderFab.create(val)
    #             p.write( {'order_fab_id':orden_fabrica.id} )
    #
    # #           val={
    # #              'proyecto_id':r.id,
    # #              'order_id':orden_fabrica.id,
    # #           }
    # #           self.env['proyecto.order.of'].create(val)
    #
    # # @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    # #**** CREAR SUBCON ***********************************************************************************************************************
    #
    #     @api.multi
    #     def action_crear_subcon(self, linea):
    #         hoy=fields.datetime.now()
    #         for r in self:
    #           for p in linea:
    #             wcia_id = self.env.ref('base.main_company')
    #             sub_obj = self.env['order.subcontrata']
    # # -----------------------------------------------------
    #             val = {
    #                   'state':'draft',
    #                   'product_id': p.product_id.id,
    #                   'cantidad': p.cantidad if p.cantidad>0 else 1,
    #                   'location_id': p.product_id.product_tmpl_id.ubicacion_salida_id.id if p.product_id.product_tmpl_id.ubicacion_salida_id else False,
    #                   'location_entrada_id': p.product_id.product_tmpl_id.ubicacion_entrada_sub_id.id if p.product_id.product_tmpl_id.ubicacion_entrada_sub_id else False,
    #                   'date': hoy,
    #                   'origen': self.name,
    #                   'proyecto_id': r.id,
    #             }
    #             sub_id=sub_obj.create( val )
    #             sub_id.action_crear_linea()
    #             p.write( {'order_sub_id':sub_id.id } )
    #
    # #           val={
    # #              'proyecto_id':r.id,
    # #              'order_id':sub_id.id,
    # #           }
    # #           self.env['proyecto.order.os'].create(val)
    #
    #
    #     @api.multi
    #     def icon_email(self):
    #
    #         if not self.estudio_cober:
    #            raise exceptions.Warning(
    #                  _("No esta marcado el estudio de cobertura." ) )
    #
    #         enviar_a =""
    #
    #         EnviarCorreo=SMTP(host="smtp.office365.com",port=587 )
    #         EnviarCorreo.starttls()
    #         EnviarCorreo.login("informes@inael.com","********" )
    #
    #         msg = MIMEMultipart()
    #
    #         asunto = u" Estudio de cobertura proyecto " +  self.name.strip()
    #         msg["Subject"] = asunto
    #
    #
    #         msg["From"] = "informes@inael.com"
    #
    # #       enviar_a ="jgutierrez@inael.com"+","      # comentar esto para que se envie bien
    #         enviar_a ="sguzman@inael.com,ivalbuena@inael.com,toboso@inael.com,dmonteagudo@inael.com,"+","
    #
    #         msg["To"] = enviar_a
    #
    #         mensaje = ""
    #         w_cp=""
    #         w_cp=u"Estudio de cobertura"   #  si ponemos "Mejora de diseño".decode('utf8')  --> tambien funciona
    #
    #         w_m = "<h4>"+ w_cp + "</h4>"
    #         mensaje += w_m
    #
    #         w_usuario=(self.env.user.name).strip()
    #
    #         mensaje += "Enviado por "+ w_usuario  + "<br>"
    #
    #         mensaje +="<br>"+"<br>"+"<br>"
    #
    #
    #         body = MIMEText(mensaje, 'html', _charset='utf-8' )
    #         msg.attach(body)
    #
    #         EnviarCorreo.sendmail(msg["From"], msg["To"].split(",") , msg.as_string())
    #
    #         EnviarCorreo.quit()
    #         EnviarCorreo.close()
    #
    #         val={
    #             'mail_estudio_cober':True,
    #             }
    #         self.write( val)
    #
    #         t_lineas=[]
    #         cuerpo="Solicitado estudio cobertura "
    #         mensaje={
    #                 'body':cuerpo,
    #                 'message_type':'comment',
    #                 'model':'proyecto.order',
    #                 'record_name':self.name,
    #                 }
    #         t_lineas +=[( 0, 0, mensaje )]
    #         self.write({ 'message_ids':t_lineas } )
    #
    #
    #         return True
    #
    #
    #
    #
    # #  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    #
    #
    # --- Fin codigo v10 comentado ---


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

    # --- Codigo v10 comentado (models/proyecto_order.py l.718-727) ---
    #     @api.multi
    #     def unlink(self):
    #         for compra in self:
    #             if compra.order_id and compra.order_id.state!='cancel' :
    #                 raise exceptions.Warning(
    #                     _("No puedes borrar esta linea porque tiene Ord. Compra ." ))
    #             compra.suger_id.unlink()  # borro sugerencia
    #
    #         return super(ProyectoOrderCompras, self).unlink()
    #
    # --- Fin codigo v10 comentado ---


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

    # --- Codigo v10 comentado (models/proyecto_order.py l.750-758) ---
    #     @api.multi
    #     def unlink(self):
    #         for fab in self:
    #             if fab.order_id and fab.order_id.state!='cancel' :
    #                 raise exceptions.Warning(
    #                     _("No puedes borrar esta linea porque tiene Ord. Fabricacion ." ))
    #             fab.suger_id.unlink()  # borro sugerencia
    #
    #         return super(ProyectoOrderFabrica, self).unlink()
    # --- Fin codigo v10 comentado ---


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
