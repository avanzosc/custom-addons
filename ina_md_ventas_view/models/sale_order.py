# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.depends("fecha_confirmada")
    def _compute_semana(self):
        for r in self:
            r.semana = r.fecha_confirmada.isocalendar()[1] if r.fecha_confirmada else 0

    # v10: requested_date (de sale_order_dates) es en v18 commitment_date
    # ("Fecha de entrega") del modulo sale; la BD migrada ya tiene ahi los
    # datos. Todo el codigo usa commitment_date.
    plazo_entrega = fields.Char(
        "Plazo de Entrega", help="Plazo de entrega, principalmente para ofertas"
    )
    fecha_confirmada = fields.Datetime(
        "Fecha Planificada",
        tracking=True,
        default=lambda self: fields.Date.context_today(self),
    )
    notificado_email_clien = fields.Boolean(
        "Enviado email a cliente",
        default=False,
        help="Cuando se modifica la fecha confirmada, se quitara el check",
    )
    fecha_envio_email = fields.Datetime("F. Email", copy=False)
    responsable_ventas = fields.Boolean(
        "Es Responsable de Ventas",
        default=lambda s: s._default_responsable_ventas(),
    )
    objetivo = fields.Char()
    fecha_albaran = fields.Datetime(copy=False)
    seguir_ov = fields.Boolean("Seguir OV", default=False)
    email_cliente = fields.Char()
    email_confir = fields.Boolean(
        "email Confirmar", default=False, help="Envio email Confirmacion OV"
    )
    email_actu2 = fields.Boolean(
        "email Act. 2", default=False, help="Envio email Actualizacion 2 meses"
    )
    email_actu1 = fields.Boolean(
        "email Act. 1", default=False, help="Envio email Actualizacion 1 mes"
    )
    persona_cliente = fields.Char("Persona de contacto")

    # email_contacto apunta al modelo partner.contacto, que lo crea el modulo
    # ina_mc_partner_contactos (no migrado a v18). Se deja comentado; el codigo
    # que lo usa comprueba antes si el campo existe.
    #     email_contacto = fields.Many2one('partner.contacto', string='Email Contacto' )
    semana = fields.Integer(compute="_compute_semana")

    def _default_responsable_ventas(self):
        return self.env.user.has_group("sales_team.group_sale_salesman_all_leads")

    @api.onchange("partner_shipping_id", "partner_id")
    def _onchange_ina_partner_shipping_user(self):
        # v10: comercial del agente de la direccion de entrega (sale_commission).
        partner = self.partner_shipping_id
        campo = next((c for c in ("agent_ids", "agents") if c in partner._fields), None)
        if not campo or self.partner_id == partner:
            return
        for agente in partner[campo][:1]:
            self.user_id = agente.user_id or self.env.user

    @api.onchange("fecha_confirmada")
    def onchange_fecha_confirmada(self):
        self.notificado_email_clien = False

    @api.onchange("client_order_ref")
    def onchange_client_order_ref(self):
        if self.client_order_ref:
            existe = self.search(
                [
                    ("client_order_ref", "=", self.client_order_ref),
                    ("partner_id", "=", self.partner_id.id),
                    ("id", "!=", self._origin.id or 0),
                ],
                limit=1,
            )
            if existe:
                raise UserError(
                    _(
                        "Parece que este pedido ya existe para este cliente en "
                        "la orden %s",
                        existe.name,
                    )
                )

    @api.model_create_multi
    def create(self, vals_list):
        hoy = fields.Datetime.to_datetime(fields.Date.context_today(self))
        for vals in vals_list:
            fecha = fields.Datetime.to_datetime(vals.get("commitment_date"))
            if not fecha or fecha < hoy:
                vals["commitment_date"] = fecha = hoy
            vals["fecha_confirmada"] = fecha
        return super().create(vals_list)

    def write(self, vals):
        if vals.get("fecha_confirmada"):
            for order in self.filtered("procurement_group_id"):
                self.env["stock.move"].search(
                    [
                        ("group_id", "=", order.procurement_group_id.id),
                        ("state", "not in", ("done", "cancel")),
                    ]
                ).write({"date": vals["fecha_confirmada"]})
        if vals.get("commitment_date"):
            nueva = fields.Datetime.to_datetime(vals["commitment_date"])
            pedidos = self.filtered(
                lambda o: o.fecha_confirmada and nueva > o.fecha_confirmada
            )
            if pedidos and "fecha_confirmada" not in vals:
                super(SaleOrder, pedidos).write({"fecha_confirmada": nueva})
        return super().write(vals)

    def button_seguir_ov(self):
        for r in self:
            r.seguir_ov = True

    def button_crear_inci(self):
        for r in self:
            if self.env["sale.order.incidencia"].search_count([("name", "=", r.id)]):
                raise UserError(_("Ya ha sido creada la incidencia "))
            self.env["sale.order.incidencia"].create({"name": r.id})

    def action_confirm(self):
        hoy = fields.Date.context_today(self)
        for ov in self:
            if (
                not ov.fecha_confirmada
                or not ov.commitment_date
                or ov.fecha_confirmada.date() < hoy
                or ov.commitment_date.date() < hoy
            ):
                raise UserError(_("Comprueba las fechas de entrega, no son correctas "))
            if "email_contacto" in ov._fields and not ov.email_contacto:
                raise UserError(_("Es obligatorio tener Email de contacto "))
        return super().action_confirm()


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    @api.depends("order_id.fecha_confirmada", "pendiente_ov")
    def _compute_retraso_ov(self):
        now = fields.Datetime.now()
        for r in self:
            r.retraso_ov = bool(
                r.fecha_confirmada and r.fecha_confirmada < now and r.pendiente_ov
            )

    # v10: estado 'done' (bloqueado) -> en v18 es el campo locked.
    @api.depends("product_uom_qty", "qty_delivered", "estado", "order_id.locked")
    def _compute_pendiente_ov(self):
        for r in self:
            # v10 comparaba con product_qty; en v18 sale.order.line no tiene
            # ese campo, se usa product_uom_qty.
            r.pendiente_ov = bool(
                r.qty_delivered < r.product_uom_qty
                and r.order_id.state != "cancel"
                and not r.order_id.locked
            )

    @api.depends("product_uom_qty", "qty_delivered", "estado", "order_id.locked")
    def _compute_parciales_ov(self):
        for r in self:
            r.parciales_ov = bool(
                r.qty_delivered > 0
                and r.qty_delivered < r.product_uom_qty
                and r.order_id.state != "cancel"
                and not r.order_id.locked
            )

    @api.depends("product_uom_qty", "qty_delivered", "discount", "price_unit", "tax_id")
    def _compute_amount_pendiente(self):
        """Subtotal (sin impuestos) de la cantidad pendiente de entregar."""
        for line in self:
            price = line.price_unit * (1 - (line.discount or 0.0) / 100.0)
            pendiente = line.product_uom_qty - line.qty_delivered
            taxes = line.tax_id.compute_all(
                price,
                line.order_id.currency_id,
                pendiente,
                product=line.product_id,
                partner=line.order_id.partner_shipping_id,
            )
            line.price_subtotal_pendiente = taxes["total_excluded"]

    fecha_confirmada = fields.Datetime(
        "Fecha Confirmada", related="order_id.fecha_confirmada", store=True
    )
    # v10: related="order_id.requested_date" -> en v18 commitment_date.
    fecha_prevista = fields.Datetime(
        "Fecha Prevista", related="order_id.commitment_date", store=True
    )
    retraso_ov = fields.Boolean("Retrasado", compute="_compute_retraso_ov", store=True)
    pendiente_ov = fields.Boolean(
        "Pendiente", compute="_compute_pendiente_ov", store=True
    )
    default_code = fields.Char("Referencia", related="product_id.default_code")
    estado = fields.Selection(string="Estado", related="order_id.state", store=True)
    parciales_ov = fields.Boolean(
        "Parciales", compute="_compute_parciales_ov", store=True
    )
    unidad_embalaje = fields.Integer(
        "Unidad de Embalaje", related="product_id.unidad_embalaje"
    )
    price_subtotal_pendiente = fields.Monetary(
        compute="_compute_amount_pendiente",
        string="Subtotal Pte.",
        readonly=True,
        store=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Las lineas de seccion / nota no tienen precio.
            if not vals.get("display_type") and vals.get("price_unit") == 0:
                raise UserError(_("El precio unitario no puede ser 0."))
        return super().create(vals_list)

    def write(self, vals):
        if "price_unit" in vals and vals.get("price_unit") == 0:
            if self.filtered(lambda line: not line.display_type):
                raise UserError(_("El precio unitario no puede ser 0."))
        return super().write(vals)

    def boton_archiva_ov(self):
        # v10 pasaba el pedido a estado 'done'; en v18 es bloquear (locked).
        for r in self:
            order = r.order_id
            if order.locked or order.state == "cancel":
                continue
            if order.invoice_status == "to invoice":
                raise UserError(
                    _("No puedes Archivar un pedido pendiente de Facturar.")
                )
            order.action_lock()
            order.picking_ids.filtered(
                lambda p: p.state not in ("done", "cancel")
            ).action_cancel()

    def _crear_revision_ov(self, order):
        # v10: sale.revision venia de ina_md_ventas_nueva_revision (no
        # migrado); solo se crea la revision si el modelo existe.
        if "sale.revision" not in self.env or "revision" not in order._fields:
            return
        self.env["sale.revision"].create(
            {
                "sale_link_id": order.id,
                "name": order.name,
                "quotation_date": order.date_order,
                "revision": order.revision,
                "amount_untaxed": order.amount_untaxed,
                "amount_tax": order.amount_tax,
                "amount_total": order.amount_total,
                "currency_id": order.currency_id.id,
                "revision_date": fields.Datetime.now(),
                "sale_revision_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": i.product_id.id,
                            "sale_revision_id": order.revision,
                            "product_uom_qty": i.product_uom_qty,
                            "product_uom": i.product_uom.id,
                            "unit_price": i.price_unit,
                            "subtotal": i.price_subtotal,
                            "discount": i.discount,
                        },
                    )
                    for i in order.order_line
                ],
            }
        )
        order.write({"revision": order.revision + 1})

    def boton_borra_ov(self):
        if len(self) > 1:
            raise ValidationError(_("Debe marcar solamente 1 linea"))
        line = self
        order = line.order_id
        if line.qty_delivered > 0:
            raise UserError(_("Esta linea tiene cantidad recibida, no se puede borrar"))
        if not line.move_ids:  # NO tiene movimientos de stock
            self._crear_revision_ov(order)
            # v10 borraba la linea por SQL (el ORM no deja borrar lineas de
            # pedidos confirmados).
            self.env.flush_all()
            self.env.cr.execute("DELETE FROM sale_order_line WHERE id = %s", (line.id,))
            self.env.invalidate_all()
            return True
        if order.locked:
            raise UserError(_("Ya esta archivada la %s", order.name))
        if order.state == "cancel":
            raise UserError(_("Esta cancelada la %s ", order.name))
        if line.move_ids.filtered(lambda m: m.state == "done"):
            raise UserError(
                _(
                    "No puedes Borrar esta linea, Tiene movimientos de "
                    "existencias en estado Hecho ."
                )
            )
        self._crear_revision_ov(order)
        line.move_ids.filtered(lambda m: m.state != "cancel")._action_cancel()
        line.sudo().write({"product_uom_qty": 0, "name": "*** ANULADO ***"})
        return True

    # v10: procesar_ov y _prepare_stock_moves eran copias del codigo de
    # compras/subcontratacion (usan recibido, deshecho, procurement_ids, ...
    # que no existen en lineas de venta) y no se llamaban desde ningun sitio.
    # No se migran.
