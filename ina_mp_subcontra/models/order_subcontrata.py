# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class OrderSubcontrata(models.Model):
    _name = "order.subcontrata"
    _inherit = ["mail.thread"]  # Para poner historia abajo
    _description = "Orden de Subcontratacion"

    @api.model
    def _ina_crear_secuencia(self):
        """Crea la secuencia solo si no existe.

        En la BD migrada de v10 la secuencia ya existe (con un xml id con
        espacios); no se crea otra para no repetir numeracion.
        """
        secuencias = self.env["ir.sequence"].with_context(active_test=False)
        if not secuencias.search_count([("code", "=", "order.subcontrata")]):
            secuencias.sudo().create(
                {
                    "name": "Subcon Code",
                    "code": "order.subcontrata",
                    "padding": 4,
                    "use_date_range": True,
                    "prefix": "SU%(y)s",
                }
            )

    # v10: FIELDS_STATES = {'done': [('readonly', True)],
    #                       'cancel': [('readonly', True)]}
    # En v18 no existe el atributo "states" en los campos (se hace en vistas).

    @api.depends("listas_ids.stock_ok_linea")
    def _compute_stock_ok(self):
        for orden in self:
            orden.stock_ok = bool(orden.listas_ids) and all(
                orden.listas_ids.mapped("stock_ok_linea")
            )

    @api.depends("rutas_ids")
    def _compute_lineas_creadas(self):
        # Si tengo rutas pongo que ya estan creadas y aparece el boton de
        # confirmar
        for orden in self:
            orden.lineas_creadas = bool(orden.rutas_ids)

    @api.depends("listas_ids.product_id.standard_price", "recibido")
    def _compute_coste_material(self):
        for orden in self:
            orden.coste_material = sum(
                orden.recibido * linea.product_id.standard_price
                for linea in orden.listas_ids
            )

    @api.depends(
        "rutas_ids.recibido",
        "rutas_ids.deshecho",
        "rutas_ids.precio_partner",
        "rutas_ids.factor_subcon",
    )
    def _compute_coste_ruta(self):
        for orden in self:
            orden.coste_ruta = sum(
                (linea.recibido + linea.deshecho)
                * (linea.precio_partner * linea.factor_subcon)
                for linea in orden.rutas_ids
            )

    @api.depends("coste_material", "coste_ruta", "recibido")
    def _compute_coste_unitario(self):
        for orden in self:
            orden.coste_unitario = (
                (orden.coste_material + orden.coste_ruta) / orden.recibido
                if orden.recibido
                else 0.0
            )

    @api.depends("coste_unitario", "product_id")
    def _compute_recargo(self):
        # Los campos "recargo" (producto) y "recargo_su" (categoria) venian de
        # otro modulo v10; si no existen en v18 el recargo es 0.
        for orden in self:
            product = orden.product_id
            w_recargo = 0
            if "recargo" in product._fields and product.recargo:
                w_recargo = product.recargo
            elif (
                "recargo_su" in product.categ_id._fields and product.categ_id.recargo_su
            ):
                w_recargo = product.categ_id.recargo_su
            orden.coste_recargo = w_recargo * orden.coste_unitario / 100

    code = fields.Char(string="Num. Orden", required=True, default="/", readonly=True)
    state = fields.Selection(
        selection=[
            ("draft", "Borrador"),
            ("cancel", "Cancelado"),
            ("confirmado", "Confirmado"),
            ("parcial", "Recepcion Parcial"),
            ("done", "Recepcionado"),
        ],
        default="draft",
        string="Estado",
        copy=False,
        tracking=True,
    )
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Producto",
        domain=[("tipo_comp_fab", "=", "subcontratado")],
    )
    cantidad = fields.Float(digits="Product Unit of Measure", default=0, required=True)
    recibido = fields.Float(
        string="Qt. Recibida",
        digits="Product Unit of Measure",
        default=0,
        required=True,
        copy=False,
    )
    reci_total = fields.Float(
        string="Qt. Pendiente", digits="Product Unit of Measure", default=0
    )
    location_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubicacion Subc.Salida",
        required=True,
        domain=[("ubi_es_subcontrata", "=", True)],
    )
    location_entrada_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubicacion Subc.Entrada",
        required=True,
        domain=[("ubi_es_subcontrata", "=", True)],
    )
    date = fields.Datetime(string="Fecha", required=True, default=fields.Datetime.now)
    stock_real = fields.Float(
        related="product_id.qty_available",
        help="Stock Real",
        digits="Product Unit of Measure",
    )
    move_lines = fields.One2many(
        comodel_name="stock.move",
        inverse_name="subcontrata_id",
        string="Movimientos Stock",
    )
    rutas_ids = fields.One2many(
        comodel_name="order.subcontrata.ruta",
        inverse_name="subcontrata_id",
        string="Rutas Subcontratacion",
    )
    listas_ids = fields.One2many(
        comodel_name="order.subcontrata.lista",
        inverse_name="subcontrata_id",
        string="LdM Subcontratacion",
    )
    ruta_historia_ids = fields.One2many(
        comodel_name="order.subcontrata.ruta.historia",
        inverse_name="subcontrata_id",
        string="Historia Rutas ids",
    )
    lista_historia_ids = fields.One2many(
        comodel_name="order.subcontrata.lista.historia",
        inverse_name="subcontrata_id",
        string="Historia Listas ids",
    )
    lista_material_ids = fields.One2many(
        comodel_name="stock.move",
        inverse_name="lista_material_id",
        string="Lista Material",
        copy=False,
    )
    terminado_ids = fields.One2many(
        comodel_name="stock.move",
        inverse_name="subcontrata_id",
        string="Producto Fabricado",
        copy=False,
    )
    lineas_creadas = fields.Boolean(compute="_compute_lineas_creadas")
    origen = fields.Char()
    nota = fields.Text(string="Nota Orden", help="Nota orden de subcontratacion ")
    name = fields.Char(string="Nombre", related="code")
    agrupar_partner = fields.Boolean(
        string="Agrupar por Partner",
        default=False,
        help="Si agrupas por partner significa que cuando recepciones la primera "
        "ruta, se recepcionan todas las del mismo partner",
    )
    # Migracion v18: el modelo 'stock.transferencia' (modulo v10 externo) no
    # existe en v18. La columna transfer_id se conserva en BD sin usar.
    # transfer_id = fields.Many2one('stock.transferencia',
    #     string='Tranferencia Stock', copy=False,
    #     states={'done': [('readonly', True)], 'cancel': [('readonly', True)]}, )
    stock_ok = fields.Boolean(
        string="Existencias OK",
        help="Si esta marcado estan todas las existencias OK en la ubicacion de "
        "salida y puede ser confirmada",
        compute="_compute_stock_ok",
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner", string="Partner", readonly=True
    )
    plano = fields.Char(help="Plano en el momento de crear la orden")
    coste_material = fields.Float(compute="_compute_coste_material")
    coste_ruta = fields.Float(compute="_compute_coste_ruta")
    coste_unitario = fields.Float(
        compute="_compute_coste_unitario", digits="Product Price"
    )
    coste_recargo = fields.Float(
        string="Recargo", digits="Product Price", compute="_compute_recargo"
    )

    _sql_constraints = [
        (
            "order_subcontrata__unique_code",
            "UNIQUE (code)",
            "El codigo debe ser unico!",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("cantidad") == 0:  # dejo que ponga menor que 0
                raise UserError(_("La cantidad tiene que ser mayor que 0. "))
            if vals.get("code", "/") == "/":
                vals["code"] = self.env["ir.sequence"].next_by_code("order.subcontrata")
        return super().create(vals_list)

    def copy(self, default=None):
        # Una orden nueva de la secuencia por cada registro copiado
        new_orders = self.browse()
        for orden in self:
            vals = dict(default or {})
            vals["code"] = self.env["ir.sequence"].next_by_code("order.subcontrata")
            new_orders |= super(OrderSubcontrata, orden).copy(vals)
        return new_orders

    @api.onchange("product_id")
    def onchange_product_id(self):
        self.location_id = self.product_id.ubicacion_salida_id
        self.location_entrada_id = self.product_id.ubicacion_entrada_sub_id

    @api.ondelete(at_uninstall=False)
    def _unlink_except_orden(self):
        raise UserError(_("No se puede borrar una orden. Tienes que cancelar."))

    def _valores_ruta(self, r, w_secuen, secuencia):
        return {
            "subcontrata_id": self.id,
            "tarifa_sub_id": r.tarifa_sub_id.id,
            "precio_partner": r.tarifa_sub_id.precio_partner,
            "factor_subcon": r.factor_subcon,
            "ubicacion_destino_id": r.ubicacion_destino_id.id,
            "recibido": 0,
            "inicial": self.cantidad if w_secuen == 1 else 0,
            "deshecho": 0,
            "secuencia": secuencia,
            "dias_entrega": r.dias_entrega,
            "ver_desglose": r.ver_desglose,
            "uom_id": r.uom_id.id,
        }

    def action_crear_linea_antes(self):
        if self.rutas_ids or self.listas_ids:
            raise UserError(_("Ya tiene rutas / Listas Creadas "))
        ruta_obj = self.env["order.subcontrata.ruta"]
        w_secuen = 0
        for r in self.product_id.subcontrata_id:
            w_secuen += 1
            ruta_obj.create(self._valores_ruta(r, w_secuen, w_secuen))

    # v10 crear_ruta_BORRAR se deja comentado: usaba el campo
    # partner_subcontrata_id, que no existe en order.subcontrata.

    def crear_ruta(self, product_id, w_secuen):
        ruta_obj = self.env["order.subcontrata.ruta"]
        if not w_secuen:
            w_secuen = 1
        tarifa_obj = self.env["product.subcontrata.ruta"]
        cond = [
            ("product_id", "=", product_id.id),
            ("secuencia", "=", w_secuen),
            ("cant_minima", "<=", self.cantidad),
        ]
        tari_ids = tarifa_obj.search(
            cond + [("tarifa_activa", "=", True)], order="cant_minima DESC", limit=1
        )
        if not tari_ids:
            tari_ids = tarifa_obj.search(cond, order="cant_minima DESC", limit=1)
            if not tari_ids:
                raise UserError(
                    _(
                        "No se encuentra ruta, comprueba que existe  y la "
                        "cantidad sea correcta. "
                    )
                )
        for r in tari_ids:
            ruta_obj.create(self._valores_ruta(r, w_secuen, r.secuencia))
            if w_secuen == 1:
                self.write({"partner_id": r.tarifa_sub_id.partner_subcontrata_id.id})

    def action_crear_linea(self):
        if self.rutas_ids or self.listas_ids:
            raise UserError(_("Ya tiene rutas / Listas Creadas "))
        lista_obj = self.env["order.subcontrata.lista"]
        # RUTA (v10 lo sacaba con SQL, sin filtrar archivados)
        template = self.product_id.product_tmpl_id
        rutas = (
            self.env["product.subcontrata.ruta"]
            .with_context(active_test=False)
            .search([("product_id", "=", template.id)])
        )
        for w_secuen in sorted(set(rutas.mapped("secuencia"))):
            self.crear_ruta(template, w_secuen)
        # LISTA LdM
        bom = template.bom_ids[:1]
        cant_ldm_padre = bom.product_qty or 1
        for r in bom.bom_line_ids:
            bom_hijo = r.product_id.product_tmpl_id.bom_ids[:1]
            if bom_hijo.type == "phantom":
                cant_hijo = bom_hijo.product_qty or 1
                for f in bom_hijo.bom_line_ids:
                    # multiplico por la cantidad del fantasma padre
                    cant_lista = ((f.product_qty * self.cantidad) / cant_hijo) * (
                        r.product_qty
                    )
                    lista_obj.create(
                        {
                            "subcontrata_id": self.id,
                            "product_id": f.product_id.id,
                            "product_qty": cant_lista,
                            "cantidad_ldm": f.product_qty / cant_hijo,
                        }
                    )
            else:
                lista_obj.create(
                    {
                        "subcontrata_id": self.id,
                        "product_id": r.product_id.id,
                        "product_qty": (r.product_qty * self.cantidad) / cant_ldm_padre,
                        "cantidad_ldm": r.product_qty / cant_ldm_padre,
                    }
                )
        self._genera_transferencia()
        self._generate_moves()  # Genero los movimientos
        self.action_assign()  # Reservo la lista de material

    def action_assign(self):
        moves = self.mapped("lista_material_ids").filtered(
            lambda x: x.state in ("confirmed", "waiting", "assigned")
            and x.subcon_salida_inael
        )
        moves._action_assign()
        return True

    def action_renumerar(self, vals=None):
        for orden in self:
            for wse, r in enumerate(orden.rutas_ids, start=1):
                r.write({"secuencia": wse})

    def action_cancelar(self):
        if any(prep.recibido > 0 for prep in self):
            raise UserError(_("No puede cancelar cuando se ha recibido cantidades. "))
        for orden in self:
            orden.lista_material_ids.filtered(
                lambda x: x.state not in ("done", "cancel")
            )._action_cancel()
            # Cancelo el movimiento de productos terminados.
            orden.terminado_ids.filtered(
                lambda x: x.state not in ("done", "cancel")
            )._action_cancel()
            # cancelo la orden de transferencia agrupada (modulo v10 externo)
            if "transfer_id" in orden._fields and orden.transfer_id:
                orden.transfer_id.action_cancel()
        self.write({"state": "cancel"})

    def _actualizar_coste_producto(self, w_precio_medio):
        """Actualiza el coste del producto subcontratado (v10)."""
        product = self.product_id
        vals = {"standard_price": w_precio_medio}
        # ultimo_precio_compra y product.costes venian de modulos v10 que
        # pueden no estar instalados en v18.
        if "ultimo_precio_compra" in product._fields:
            vals["ultimo_precio_compra"] = w_precio_medio
        product.write(vals)
        if "product.costes" in self.env:
            coste_ids = self.env["product.costes"].search(
                [("product_id", "=", product.id)], limit=1
            )
            coste_ids.write(
                {
                    "precio_medio": w_precio_medio,
                    "coste_estandar": w_precio_medio,
                    "ultimo_precio_compra": 0,
                    "coste_sub_acum": 0,
                    "coste_mo": 0,
                    "subcon_1": 0,
                    "coste_recargo": 0,
                    "coste_mp_acum": 0,
                    "coste_recargo_acum": 0,
                    "coste_recargo_no_acum": 0,
                }
            )

    def action_cerrar(self):
        self._revertir_moves()
        self.write({"state": "done"})
        if self.coste_unitario and (self.cantidad - self.recibido) > 0:
            w_precio_medio1 = (self.coste_unitario * self.recibido) + (
                (self.stock_real - self.recibido) * self.product_id.standard_price
            )
            w_stock = self.stock_real or self.recibido
            if w_stock:
                w_precio_medio = w_precio_medio1 / w_stock
                self._actualizar_coste_producto(w_precio_medio + self.coste_recargo)

    def _revertir_moves(self):
        for orden in self:
            pendientes = orden.lista_material_ids.filtered(
                lambda x: x.state not in ("done", "cancel")
            )
            # Modifico la ubicacion destino y pongo la salida de la Orden
            pendientes.write({"location_dest_id": orden.location_id.id})
            pendientes._inael_action_done()
            # Busco el producto terminado, para cancelar lo que queda pendiente
            orden.terminado_ids.filtered(
                lambda x: x.state not in ("done", "cancel")
            )._action_cancel()

    def action_validar(self):
        for orden in self:
            if orden.state != "draft":
                raise UserError(
                    _("No puedes validar una orden que no este en modo Borrador.")
                )
            if "plano" in orden.product_id._fields:
                orden.plano = orden.product_id.plano
            ubicacion = orden.location_id
            orden.lista_material_ids.filtered(
                lambda x, ubicacion=ubicacion: x.state
                in ("confirmed", "waiting", "assigned")
                and x.location_id == ubicacion
            )._inael_action_done()
        self.write({"state": "confirmado"})

    def action_view_stock_moves(self):
        moves = self.mapped("terminado_ids") | self.mapped("lista_material_ids")
        # v10: stock.act_product_stock_move_open -> v18: stock.stock_move_action
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "stock.stock_move_action"
        )
        if moves:
            action["context"] = {"default_product_id": moves[0].product_id.id}
        action["domain"] = [("id", "in", moves.ids)]
        return action

    def _generate_moves(self):
        ubicacion = self.env["stock.location"].search(
            [("complete_name", "=ilike", "Virtual%subcon%")], limit=1
        )
        if not ubicacion:
            raise UserError(_("No existe la Ubicacion Virtual/Subcontratacion."))
        wubi_id = ubicacion.id
        wubi_entrada_id = self.location_entrada_id.id
        wubi_salida_id = self.location_id.id
        primera_ruta = self.rutas_ids.sorted("id")[:1]
        if not primera_ruta.ubicacion_destino_id:
            raise UserError(_("No existe la Ubicacion de Consumo de Materiales."))
        wubi_consumo_id = primera_ruta.ubicacion_destino_id.id
        for production in self:
            production._genera_final_moves(wubi_id, wubi_entrada_id)
            # El ultimo parametro es True si es el movimiento salida de Inael
            production._genera_lineas_moves(
                wubi_consumo_id, wubi_salida_id, False, True
            )
            production._genera_lineas_moves(wubi_id, wubi_consumo_id, False, False)
        return True

    def _genera_final_moves(self, wubi_id, wubi_entrada_id):
        move = self.env["stock.move"].create(
            {
                "name": self.code,
                "date": self.date,
                "product_id": self.product_id.id,
                "product_uom": self.product_id.uom_id.id,
                "product_uom_qty": self.cantidad,
                "location_id": wubi_id,
                "location_dest_id": wubi_entrada_id,
                "subcontrata_id": self.id,
                "origin": self.code,
                "price_unit": self.product_id.standard_price,
                "subcon_salida_inael": False,
            }
        )
        move._action_confirm(merge=False)
        return move

    def _genera_lineas_moves(
        self, wubi_consumo_id, wubi_salida_id, transferir, subcon_salida_inael
    ):
        move = self.env["stock.move"]
        for sw, lin in enumerate(self.listas_ids, start=1):
            move = self.env["stock.move"].create(
                {
                    "sequence": sw,
                    "name": self.code,
                    "date": self.date,
                    "product_id": lin.product_id.id,
                    "product_uom": lin.product_id.uom_id.id,
                    "product_uom_qty": lin.product_qty,
                    "location_id": wubi_salida_id,
                    "location_dest_id": wubi_consumo_id,
                    "subcontrata_id": self.id,
                    "lista_material_id": self.id,
                    "origin": self.code,
                    "cantidad_ldm": lin.cantidad_ldm,
                    "subcon_salida_inael": subcon_salida_inael,
                }
            )
            move._action_confirm(merge=False)
            if transferir:
                # si es para transferir de salida a ...., ejecuto el movimiento
                move._inael_action_done()
        return move

    def post_inventory(self):
        # v10: "Creo que no funciona aqui, funcionara el original de mrp".
        # La parte de consumed_quant_ids (quants v10) no existe en v18.
        for order in self:
            order.lista_material_ids.filtered(
                lambda x: x.state not in ("done", "cancel")
            )._inael_action_done()
            order.terminado_ids.filtered(
                lambda x: x.state not in ("done", "cancel")
            )._inael_action_done()
        for production in self:
            production.lista_material_ids.filtered(
                lambda x: x.state in ("confirmed", "waiting", "assigned")
            )._action_assign()
        return True

    def _genera_transferencia(self):
        # La ubicacion 1744 (sub_salida), se ha archivado
        ubica_salida = 1744
        # si la ubicacion origen no es sub_salida, no hacemos transfer.
        if self.location_id.id != ubica_salida:
            return
        # stock.transferencia es de un modulo v10 que no existe en v18.
        if "stock.transferencia" not in self.env or "transfer_id" not in self._fields:
            return
        orden_transfer = self.env["stock.transferencia"].create(
            {"name": "Subcon " + self.code, "location_dest_id": ubica_salida}
        )
        for linea in self.listas_ids:
            self.env["stock.transferencia.linea"].create(
                {
                    "transfer_id": orden_transfer.id,
                    "product_id": linea.product_id.id,
                    "cantidad": linea.product_qty,
                }
            )
        self.write({"transfer_id": orden_transfer.id})


class OrderSubcontrataRuta(models.Model):
    _name = "order.subcontrata.ruta"
    _description = "Rutas de Subcontratacion"
    _order = "secuencia"

    @api.depends("subcontrata_id.state", "pendiente")
    def _compute_poder_recepcionar(self):
        for ruta in self:
            # Si no queda nada para recepcionar, quito el camioncito
            ruta.recepcionar = (
                ruta.subcontrata_id.state in ("confirmado", "parcial")
                and ruta.pendiente != 0
            )

    @api.depends("subcontrata_id.lineas_creadas")
    def _compute_editar(self):
        for ruta in self:
            ruta.editar = not ruta.subcontrata_id.lineas_creadas

    @api.depends("recibido", "deshecho", "inicial", "secuencia")
    def _compute_pendiente(self):
        for ruta in self:
            primera = self.search(
                [("subcontrata_id", "=", ruta.subcontrata_id.id)],
                order="secuencia ASC",
                limit=1,
            )
            if ruta.id != primera.id:
                # Si no es la primera, miro la anterior y lo pongo como
                # inicial, y calculo lo pendiente (igual que en v10)
                anterior = self.search(
                    [
                        ("subcontrata_id", "=", ruta.subcontrata_id.id),
                        ("secuencia", "=", ruta.secuencia - 1),
                    ],
                    limit=1,
                )
                if ruta.inicial != anterior.recibido:
                    ruta.inicial = anterior.recibido
            ruta.pendiente = ruta.inicial - ruta.recibido - ruta.deshecho

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Subcontratacion", ondelete="cascade"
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
    )
    ubicacion_destino_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Destino",
        domain=[("ubi_es_subcontrata", "=", True)],
        help="Ubicacion destino de Subcontratacion.",
    )
    inicial = fields.Float(
        string="Qt. Inicial", digits="Product Unit of Measure", default=0
    )
    recibido = fields.Float(
        string="Qt. Recibida", digits="Product Unit of Measure", default=0
    )
    pendiente = fields.Float(
        string="Qt. Pendiente",
        digits="Product Unit of Measure",
        compute="_compute_pendiente",
    )
    deshecho = fields.Float(
        string="Qt. Deshecho", digits="Product Unit of Measure", default=0
    )
    secuencia = fields.Integer()
    recepcionar = fields.Boolean(
        string="Se puede recepcionar", compute="_compute_poder_recepcionar"
    )
    precio_partner = fields.Float(digits="Product Price")
    editar = fields.Boolean(compute="_compute_editar")
    impreso = fields.Boolean(default=False)
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Partner",
        related="tarifa_sub_id.partner_subcontrata_id",
        readonly=True,
        store=True,
    )
    dias_entrega = fields.Integer()
    date_plan = fields.Datetime(string="Fecha Planificada")
    ver_desglose = fields.Boolean(
        default=False,
        help="Permite ver el desglose de precios en la orden listada",
    )
    uom_id = fields.Many2one(comodel_name="uom.uom", string="Ud. en Factor")
    # v10 tenia _compute_nota pero no existian los campos nota / nota_si en
    # este modelo, por lo que el metodo no se usaba.
    state = fields.Selection(
        string="Estado",
        related="subcontrata_id.state",
    )


class OrderSubcontrataLista(models.Model):
    _name = "order.subcontrata.lista"
    _description = "LdM de Subcontratacion"

    @api.depends("subcontrata_id.lineas_creadas")
    def _compute_editar(self):
        for lista in self:
            lista.editar = not lista.subcontrata_id.lineas_creadas

    @api.depends(
        "stock_real", "product_id", "product_qty", "subcontrata_id.location_id"
    )
    def _compute_stock_ok_linea(self):
        quant_obj = self.env["stock.quant"]
        for linea in self:
            quants = quant_obj.search(
                [
                    ("location_id", "=", linea.subcontrata_id.location_id.id),
                    ("product_id", "=", linea.product_id.id),
                ]
            )
            stock = sum(quants.mapped("quantity"))
            linea.stock_linea = stock
            linea.stock_ok_linea = stock >= linea.product_qty

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Subcontratacion", ondelete="cascade"
    )
    product_id = fields.Many2one(
        comodel_name="product.product", string="Producto", required=True
    )
    product_qty = fields.Float(
        string="Cantidad",
        default=1.0,
        digits="Product Unit of Measure",
        required=True,
    )
    cantidad_ldm = fields.Float(
        string="Cantidad en LdM", digits="Product Unit of Measure"
    )
    editar = fields.Boolean(compute="_compute_editar")
    stock_ok_linea = fields.Boolean(
        string="Existencias OK",
        help="Si esta marcado estan todas las existencias OK para ser transferidas",
        compute="_compute_stock_ok_linea",
    )
    stock_linea = fields.Float(
        string="Stock en Salida ",
        compute="_compute_stock_ok_linea",
        digits="Product Unit of Measure",
    )
    stock_real = fields.Float(
        related="product_id.qty_available",
        help="Stock Real",
        digits="Product Unit of Measure",
    )
    state = fields.Selection(
        string="Estado",
        related="subcontrata_id.state",
    )
