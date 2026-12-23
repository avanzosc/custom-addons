# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
# Lineas largas del codigo v10 (SQL):
# ruff: noqa: E501
from datetime import datetime, timedelta  # noqa: F401

from odoo import _, api, fields, models  # noqa: F401
from odoo.exceptions import UserError, ValidationError  # noqa: F401


class SaleMrpSugerenciaCompraOrigen(models.Model):
    _name = "sale.mrp.sugerencia.compra.origen"
    _description = "Sugerencias Ventas MRP Compra Origen"
    _order = "product_id, ano, semana asc"

    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer(help="Semana origen de la necesidad")
    origen = fields.Char()
    fecha_necesaria = fields.Datetime(readonly=True, store=True)
    fecha_prevista = fields.Datetime(
        string="Fecha de Entrega",
        store=True,
        help="La fecha prevista se calcula para el lunes anterior a la fecha necesaria \n "
        "y se resta los dias de fabricacion que tiene la ficha, para adelantar la entrega \n"
        "siempre que el plazo este dentro de la fecha actual y de la necesaria",
    )
    fecha_actual = fields.Datetime(readonly=True)
    fecha_pedido = fields.Datetime(
        help="Fecha del Pedido, segun la Fecha de Entrega Agrupada.",
    )
    fecha_agrupada = fields.Datetime(
        string="Fecha de Entrega Agrupada",
        help="Fecha agrupada segun el periodo de agrupacion marcado en Categoria/Producto \n"
        "Para agrupar, considera desde el lunes de la fecha prevista y mira pedidos anteriores \n "
        "dentro de las semanas de agrupacion \n"
        "Si tiene 2 semanas, considera esa misma mas la anterior (x=semana-1)",
    )
    agrupar_en = fields.Integer("Agrupar en", help="Semanas para agrupar pedidos")
    agrupado = fields.Integer(default=0)
    urgente = fields.Boolean(default=False, store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Entrega", help="Dias de entrega")
    partner_id = fields.Many2one("res.partner", string="Partner")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    precio_unit = fields.Float(string="Precio", digits="Product Price")
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    state = fields.Selection(
        [
            ("pendiente", "Pendiente"),
            ("cancelado", "Cancelado"),
            ("realizado", "Realizado"),
        ],
        string="Estado",
        readonly=False,
        default="pendiente",
    )
    # Migracion v18: en v10 era Many2one a 'product.product.type' (modelo no
    # migrado). Se mantiene la columna como entero para conservar el dato
    # historico; las sugerencias nuevas lo graban vacio.
    product_type = fields.Integer(string="Linea Producto")
    #     product_type = fields.Many2one(comodel_name='product.product.type',
    #                                    string='Linea Producto')
    default_code = fields.Char("Referencia")
    stock_seguridad = fields.Float(
        "St.Segur", help="Stock de Seguridad", digits="Product Unit of Measure"
    )
    cobertura_meses = fields.Float(
        "Meses Cober",
        digits=(6, 1),
        help="Meses de Cobertura, calculado con consumo desde 01/10/2018",
    )
    cant_minima = fields.Float(
        "Q.Minima", digits="Product Unit of Measure", help="Cantidad minina de pedido"
    )
    product_id_origen = fields.Many2one(
        "product.product",
        string="Prod. Origen ",
        help="Producto Padre origen --> Linea Pedido de venta, MPS o St.Seguridad",
    )
    semana_entrega = fields.Integer(string="Sem.Entrega")

    stock_real = fields.Float(
        "Stock Real Neto",
    )
    ent_previs = fields.Float(
        "Entradas Previstas", related="product_id.incoming_qty", readonly=True
    )
    sal_previs = fields.Float(
        "Salidas  Previstas", related="product_id.outgoing_qty", readonly=True
    )
    stock_virtu = fields.Float(
        "Stock Previsto", related="product_id.virtual_available", readonly=True
    )
    responsable_compras = fields.Char("Responsable compras")
    requisition_id = fields.Many2one("purchase.requisition", string="Acuerdo Compras")
    tender_id = fields.Char(string="Tender")
    bloqueado = fields.Boolean()


class SaleMrpSugerenciaCompra(models.Model):
    _name = "sale.mrp.sugerencia.compra"
    _description = "Sugerencias Ventas MRP Compra"
    _order = "product_id, ano, semana asc"

    # --- Computes migrados a v18 ---
    def _compute_fecha_actual(self):
        ahora = fields.Datetime.now()
        for r in self:
            r.fecha_actual = ahora

    @api.depends("semana", "fecha_prevista", "fecha_necesaria")
    def _compute_urgente(self):
        for r in self:
            r.urgente = bool(
                r.fecha_prevista
                and r.fecha_necesaria
                and r.fecha_prevista >= r.fecha_necesaria
            )

    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer(help="Semana prevista de entrega")
    #   fecha_necesaria = fields.Datetime(string='Fecha Necesaria',compute='_compute_week', readonly=True,store=True)
    fecha_necesaria = fields.Datetime(
        readonly=True,
        store=True,
        help="Indica la fecha minima necesaria",
    )
    #   fecha_prevista = fields.Datetime(string='Fecha de Entrega Prevista',compute='_compute_week', readonly=True,store=True,
    fecha_prevista = fields.Datetime(
        string="Fecha de Entrega",
        store=True,
        help="La fecha prevista se calcula para el lunes anterior a la fecha necesaria \n "
        "siempre que el plazo este dentro de la fecha actual y de la necesaria",
    )
    fecha_actual = fields.Datetime(compute="_compute_fecha_actual", readonly=True)
    fecha_pedido = fields.Datetime(
        help="Fecha del Pedido, segun la Fecha de Entrega Agrupada.",
    )
    fecha_agrupada = fields.Datetime(
        string="Fecha de Entrega Agrupada",
        help="Fecha agrupada segun el periodo de agrupacion marcado en Categoria/Producto \n"
        "Para agrupar, considera desde el lunes de la fecha prevista y mira pedidos anteriores \n "
        "dentro de las semanas de agrupacion \n"
        "Si tiene 2 semanas, considera esa misma mas la anterior (x=semana-1)",
    )
    agrupar_en = fields.Integer("Agrupar en", help="Semanas para agrupar pedidos")
    agrupado = fields.Integer(default=0)
    urgente = fields.Boolean(compute="_compute_urgente", default=False, store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Entrega", help="Dias de entrega")
    partner_id = fields.Many2one("res.partner", string="Partner")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    precio_unit = fields.Float(string="Precio", digits="Product Price")
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    stock_real = fields.Float(
        "Stock Real Neto",
    )
    ent_previs = fields.Float(
        "Entradas Previstas", related="product_id.incoming_qty", readonly=True
    )
    sal_previs = fields.Float(
        "Salidas  Previstas", related="product_id.outgoing_qty", readonly=True
    )
    stock_virtu = fields.Float(
        "Stock Previsto", related="product_id.virtual_available", readonly=True
    )
    state = fields.Selection(
        [
            ("pendiente", "Pendiente"),
            ("cancelado", "Cancelado"),
            ("realizado", "Realizado"),
        ],
        string="Estado",
        readonly=False,
        default="pendiente",
    )
    # Migracion v18: en v10 era Many2one a 'product.product.type' (modelo no
    # migrado). Se mantiene la columna como entero para conservar el dato
    # historico; las sugerencias nuevas lo graban vacio.
    product_type = fields.Integer(string="Linea Producto")
    #     product_type = fields.Many2one(comodel_name='product.product.type',
    #                                    string='Linea Producto')
    default_code = fields.Char("Referencia")
    stock_seguridad = fields.Float(
        "St.Segur", help="Stock de Seguridad", digits="Product Unit of Measure"
    )
    cobertura_meses = fields.Float(
        "Meses Cober",
        digits=(6, 1),
        help="Meses de Cobertura, calculado con consumo desde 01/10/2018",
    )
    cant_minima = fields.Float(
        "Q.Minima", digits="Product Unit of Measure", help="Cantidad minina de pedido"
    )
    semana_entrega = fields.Integer(string="Sem.Entrega")
    responsable_compras = fields.Char("Responsable compras")
    requisition_id = fields.Many2one("purchase.requisition", string="Acuerdo Compras")
    tender_id = fields.Char(string="Tender")
    bloqueado = fields.Boolean()

    def calcular_sugerencia_compras(self):
        self.env.flush_all()
        self._cr.execute(
            "DELETE FROM sale_mrp_sugerencia_compra_origen"
        )  # borro la tabla de mrp.sugerido.compra
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "ALTER SEQUENCE sale_mrp_sugerencia_compra_origen_id_seq RESTART with 1"
        )
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "DELETE FROM sale_mrp_sugerencia_compra"
        )  # borro la tabla de mrp.sugerido.compra
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "ALTER SEQUENCE sale_mrp_sugerencia_compra_id_seq RESTART with 1"
        )
        self.env.invalidate_all()

        # print "Creando sugerencias de compra 1 .."
        self.crear_sugerencias_compra1()
        # print "Creando sugerencias de compra 2 .."
        self.crear_sugerencias_compra2()

    # creo las compras por origen (ventas, mps)
    def crear_sugerencias_compra1(self):  # noqa: C901
        # print "**Creando sugerencia compra...."

        sql = (
            "select product_id, ano , semana, necesidad nn, origen, categ_id, product_id_ov padre \
              from sale_mrp \
              where necesidad > 0 and tipo_producto='comprado' \
              order by product_id,ano,semana"
        )
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            w_cant = float(r["nn"])
            w_ano = r["ano"]
            w_sem = r["semana"]
            w_refer = r["product_id"]
            w_categ = r["categ_id"]
            w_origen = r["origen"]
            w_padre = r["padre"]

            # saco consumos donde destino sea 7 produccion 9 cliente o 1742 subcontratacion
            desde = datetime(2018, 10, 1, 12, 0, 0)
            datetime.now().strftime("%Y-%m-%d")
            difs = (datetime.now() - desde).total_seconds()
            difd = difs / 86400  # 86400 segundos que tiene un dia

            sql3 = "select coalesce( sum(a.product_uom_qty),0 ) w_co \
              from stock_move a\
              where a.location_dest_id in (7, 9, 1742)  \
              and a.state = 'done' and a.date>=%s  \
              and a.product_id = %s \
              "
            self.env.flush_all()
            self.env.cr.execute(sql3, (desde, w_refer))
            self.env.invalidate_all()
            res3 = self.env.cr.dictfetchall()
            w_consumo = 0
            hoy = datetime.now()
            for s in res3:
                w_consumo = float(s["w_co"])
                if w_consumo is None:
                    w_consumo = 0

            sqls = "select coalesce(sum(a.quantity),0) cant from stock_quant a \
                   , stock_location b \
                    where \
                     a.location_id=b.id \
                     and b.usage='internal' and b.incluir_stock=true and a.product_id=%s \
                 "
            self.env.flush_all()
            self.env.cr.execute(sqls, (w_refer,))
            self.env.invalidate_all()
            r_sto = self.env.cr.dictfetchall()
            w_stock_neto = 0
            for v in r_sto:
                w_stock_neto = v["cant"]
            #
            if w_stock_neto is None:
                w_stock_neto = 0

            #  Busco si tiene acuerdos
            sql_ac = (
                "select a.id from purchase_requisition a, purchase_requisition_line b \
                      where a.state in ('confirmed') \
                      and b.requisition_id = a.id \
                      and b.product_id=%s limit 1 "
            )
            self.env.flush_all()
            self.env.cr.execute(sql_ac, (w_refer,))
            self.env.invalidate_all()
            r_ac = self.env.cr.dictfetchall()
            w_requi = -1
            for rac in r_ac:
                w_requi = rac["id"]

            #  Busco si tiene tender
            sql_ac = (
                "select a.id,a.name tend from purchase_tender a, purchase_tender_line b \
                      where a.state in ('in_progress','adju') \
                      and b.tender_id = a.id \
                      and b.product_id=%s limit 1 "
            )
            # purchase_tender es del modulo ina_md_purchase_tender (no migrado)
            r_ac = []
            if "purchase.tender" in self.env:
                self.env.flush_all()
                self.env.cr.execute(sql_ac, (w_refer,))
                self.env.invalidate_all()
                r_ac = self.env.cr.dictfetchall()
            w_tende = -1
            for rac in r_ac:
                w_tende = rac["tend"]

            w_bloqueado = False
            # ina.purchase.product.bloq es de un modulo v10 no migrado
            bloq_obj = (
                self.env["ina.purchase.product.bloq"]
                if "ina.purchase.product.bloq" in self.env
                else None
            )
            for _refer in (
                bloq_obj.search([("product_id", "=", w_refer)])
                if bloq_obj is not None
                else []
            ):  # busco productos bloqueados.
                w_bloqueado = True

            for refer in self.env["product.product"].search([("id", "=", w_refer)]):
                w_default_code = refer.default_code
                # v18: product.price ya no existe (en v10 sin tarifa en contexto valia 0)
                w_precio = 0.0
                w_coste = refer.standard_price
                w_stock = refer.qty_available

                wcobertura = ((w_consumo * 365) / difd) / 12  # saco el consumo mensual
                if wcobertura > 0:
                    wcobertura = w_stock / wcobertura  # asi saco la cobertura en meses
                else:
                    wcobertura = 0

                w_ss = refer.stock_seguridad
                w_lista = self.prepara_sugerencia_compra(refer, w_cant)
                # get_agrupa_pedido() era de un modulo v10 no migrado
                w_agrupar = (
                    refer.get_agrupa_pedido()
                    if hasattr(refer, "get_agrupa_pedido")
                    else None
                )  # saco con la funcion que hemos definido el product.template
                if w_agrupar is None:
                    w_agrupar = 1
                for n in w_lista:
                    #          ##print "nnnnnn =%s" %n
                    w_prov = n["prov"]
                    w_resp = n["resp"]
                    w_dias = n["dias"]
                    w_precio = n["precio"]
                    w_can_min = n["can_min"]
                    #  ########## CALCULO DE FECHAS ******************************************
                    d = str(w_ano) + "-W" + str(w_sem)
                    necesa = datetime.strptime(d + "-1", "%Y-W%W-%w")
                    if (
                        (necesa - timedelta(w_dias + 1)) >= hoy
                    ):  # sumo 1 a los dias, porque quiero que venga el dia antes.
                        nec = necesa - timedelta(
                            1
                        )  # quito 1 porque tiene que estar el dia antes, en lunes
                        lun = datetime.strptime(
                            (str(nec.strftime("%Y")) + "-W" + str(nec.strftime("%W")))
                            + "-1",
                            "%Y-W%W-%w",
                        )  # saco el lunes de la fecha nec
                        previs = lun
                    else:
                        previs = hoy + timedelta(w_dias)

                    if refer.dias_fabricacion:
                        nueva_fecha = previs - timedelta(
                            refer.dias_fabricacion
                        )  # calculo nueva fecha descontando los dias de fabricacion
                        if nueva_fecha < hoy:
                            nueva_fecha = hoy + timedelta(
                                w_dias
                            )  # si  la nueva fecha es antes de hoy, no me vale.

                    w_sem_entrega = previs.isocalendar()[1]

                    w_f = str(hoy)

                    w_f = str(necesa)
                    wffen = w_f[8:10] + "/" + w_f[5:7] + "/" + w_f[0:4]

                    w_f = str(previs)
                    wffep = w_f[8:10] + "/" + w_f[5:7] + "/" + w_f[0:4]
                    if previs >= necesa:
                        w_urgente = True
                    else:
                        w_urgente = False

                    # v18: product.product ya no tiene product_type (modelo v10 no migrado)
                    w_product_type = None

                    w_estado = "pendiente"

                    #   NULLIF(%s,-1) graba el valor de %s, o null si es -1, que previamente ponemos con un if xxx is None: x = -1
                    sql = "INSERT INTO sale_mrp_sugerencia_compra_origen (default_code, product_id,ano,semana,cantidad,precio_unit, partner_id,dias,agrupar_en, \
                        category,agrupado,coste,fecha_necesaria,fecha_prevista,urgente,state,product_type, stock_seguridad, \
                        cobertura_meses, cant_minima, origen, product_id_origen,semana_entrega, responsable_compras, stock_real, requisition_id,\
                        tender_id,bloqueado ) \
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NULLIF(%s,-1),%s,%s ) "
                    self.env.flush_all()
                    self._cr.execute(
                        sql,
                        (
                            w_default_code,
                            r["product_id"],
                            w_ano,
                            w_sem,
                            w_cant,
                            w_precio,
                            w_prov,
                            w_dias,
                            w_agrupar,
                            w_categ,
                            0,
                            w_coste,
                            wffen,
                            wffep,
                            w_urgente,
                            w_estado,
                            w_product_type,
                            w_ss,
                            wcobertura,
                            w_can_min,
                            w_origen,
                            w_padre,
                            w_sem_entrega,
                            w_resp,
                            w_stock_neto,
                            w_requi,
                            w_tende,
                            w_bloqueado,
                        ),
                    )
                    self.env.invalidate_all()

    # Creo la tabla final de compras
    def crear_sugerencias_compra2(self):
        ################ AGRUPO LAS SUG. COMPRA -->  agrupo por semana #############################

        datetime.now()

        sql = (
            "select id, product_id, ano, semana, semana_entrega,fecha_prevista, agrupar_en  \
              from sale_mrp_sugerencia_compra_origen \
             order by product_id,ano,semana"
        )
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()

        sw_producto = 0
        sw_semana = 0
        sw_fecha = False
        for r in res:
            w_id = r["id"]
            w_ano = r["ano"]
            w_sem = r["semana"]
            w_sem_entrega = r["semana_entrega"]
            w_refer = r["product_id"]
            w_fecha = r["fecha_prevista"]
            w_agrupar = r["agrupar_en"]
            if w_agrupar is None:
                w_agrupar = 1

            if sw_producto == w_refer:
                calculo_semana = w_sem_entrega - sw_semana
                if w_agrupar < calculo_semana:
                    sw_semana = w_sem_entrega
                    sw_fecha = w_fecha
            else:
                sw_semana = w_sem_entrega
                sw_fecha = w_fecha

            sw_producto = w_refer

            sql_u = (
                "update sale_mrp_sugerencia_compra_origen set semana_entrega=%s,fecha_prevista=%s  \
             where id=%s "
            )
            self.env.flush_all()
            self._cr.execute(sql_u, (sw_semana, sw_fecha, w_id))
            self.env.invalidate_all()

        # Ahora agrupo por semana de agrupacion y misma referencia

        sql = "select product_id, ano, semana_entrega sem_ag, sum(cantidad) cant\
         from sale_mrp_sugerencia_compra_origen \
         group by product_id, ano, semana_entrega"
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        sw = 0
        for r in res:
            sw += 1
            w_cant = float(r["cant"])
            w_ano = r["ano"]
            w_refer = r["product_id"]
            w_sem_agru = r["sem_ag"]
            if w_cant is None:
                w_cant = 0

            sql2 = "select default_code dc, semana se, semana_entrega se_ent, precio_unit pu, partner_id pai, dias di, agrupar_en ae, \
              category ca, agrupado ag,coste co, fecha_necesaria fn, fecha_prevista fp, urgente ur,product_type pt, stock_seguridad ss, \
              cobertura_meses cm , cant_minima cmi, responsable_compras resp, stock_real sneto, requisition_id requi, tender_id tende, bloqueado bloq  \
              from sale_mrp_sugerencia_compra_origen where product_id = %s and semana_entrega= %s order by fecha_necesaria ASC limit 1"
            self.env.flush_all()
            self.env.cr.execute(sql2, (w_refer, w_sem_agru))
            self.env.invalidate_all()
            res2 = self.env.cr.dictfetchall()
            for s in res2:
                w_default_code = s["dc"]
                w_precio = s["pu"]
                w_prov = s["pai"]
                if w_prov is None:
                    w_prov = -1
                w_resp = s["resp"]
                w_dias = s["di"]
                w_agrupar = s["ae"]
                if w_agrupar is None:
                    w_agrupar = 1
                w_categ = s["ca"]
                w_agrupado = 1
                w_coste = s["co"]
                wffen = s["fn"]
                wffep = s["fp"]
                w_urgente = s["ur"]
                w_bloqueado = s["bloq"]
                w_product_type = s["pt"]
                w_ss = s["ss"]
                wcobertura = s["cm"]
                w_can_min = s["cmi"]
                w_sem = s["se"]
                w_sem_entrega = s["se_ent"]
                w_stock_neto = s["sneto"]
                w_requi = s["requi"]
                if w_requi is None:
                    w_requi = -1
                w_tende = s["tende"]
                if w_tende is None:
                    w_tende = False

            w_estado = "pendiente"
            #   NULLIF(%s,-1) graba el valor de %s, o null si es -1, que previamente ponemos con un if xxx is None: x = -1
            sql = "INSERT INTO sale_mrp_sugerencia_compra (default_code, product_id,ano,semana,cantidad,precio_unit, partner_id  ,dias ,agrupar_en, \
              category,agrupado,coste,fecha_necesaria,fecha_prevista,urgente,state,product_type, stock_seguridad, \
              cobertura_meses, cant_minima, semana_entrega, responsable_compras, stock_real, requisition_id, tender_id, bloqueado ) \
              VALUES (%s,%s,%s,%s,%s,%s,NULLIF(%s,-1),%s,%s,%s,%s,%s,%s,%s,%s,%s, %s, %s, %s, %s, %s, %s, %s,NULLIF(%s,-1),%s,%s ) "
            self.env.flush_all()
            self._cr.execute(
                sql,
                (
                    w_default_code,
                    w_refer,
                    w_ano,
                    w_sem,
                    w_cant,
                    w_precio,
                    w_prov,
                    w_dias,
                    w_agrupar,
                    w_categ,
                    w_agrupado,
                    w_coste,
                    wffen,
                    wffep,
                    w_urgente,
                    w_estado,
                    w_product_type,
                    w_ss,
                    wcobertura,
                    w_can_min,
                    w_sem_entrega,
                    w_resp,
                    w_stock_neto,
                    w_requi,
                    w_tende,
                    w_bloqueado,
                ),
            )
            self.env.invalidate_all()

    # Creo la tabla final de compras
    def crear_sugerencias_compra2_COPIAMALA(self):
        ################ AGRUPO LAS SUG. COMPRA -->  agrupo por semana #############################
        compras_obj = self.env["sale.mrp.sugerencia.compra.origen"]

        datetime.now()

        sql = (
            "select id, product_id, ano, semana, semana_entrega,fecha_prevista,dias, agrupar_en  \
              from sale_mrp_sugerencia_compra_origen \
              where agrupado=0 \
             order by product_id,ano,semana"
        )
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()

        sw = 0
        for r in res:
            sw += 1
            w_id = r["id"]
            w_ano = r["ano"]
            w_sem = r["semana"]
            w_sem_entrega = r["semana_entrega"]
            w_refer = r["product_id"]
            w_dias = r["dias"]
            w_agrupar = r["agrupar_en"]
            if w_agrupar is None:
                w_agrupar = 1

            w_sem_ini = w_sem_entrega - w_agrupar

            #           sql_2="select semana_entrega from sale_mrp_sugerencia_compra_origen \
            #             where semana_entrega=%s and product_id=%s and agrupado=1 " %(w_sem_ini, w_refer)
            #           self.env.cr.execute(sql)
            #           res2= self.env.cr.dictfetchall()
            #           w_sem_agrupa=w_sem_entrega
            #           for r2 in res2:
            #              w_sem_agrupa=r2['semana_entrega']

            #           consul_ids=compras_obj.search([('fecha_agrupada','>=',w_fec_ini.strftime("%Y-%m-%d") ),('product_id', '=', w_refer),('agrupado','=',1)], limit=1)
            consul_ids = compras_obj.search(
                [
                    ("semana_entrega", ">=", w_sem_ini),
                    ("product_id", "=", w_refer),
                    ("agrupado", "=", 1),
                ],
                limit=1,
            )

            if consul_ids:
                w_sem_agrupa = consul_ids.semana_entrega
            else:
                w_sem_agrupa = w_sem_entrega

            #           compras_ids=compras_obj.search([('id','=',w_id)], limit=1)
            #           val = {
            #            'semana_entrega':w_sem_agrupa,
            #            'agrupado':1,
            #           }
            #           compras_ids.write(val)

            sql_u = (
                "update sale_mrp_sugerencia_compra_origen set semana_entrega=%s, agrupado=1 \
             where id=%s "
            )
            self.env.flush_all()
            self._cr.execute(sql_u, (w_sem_agrupa, w_id))
            self.env.invalidate_all()

        # Ahora agrupo por semana de agrupacion y misma referencia

        sql = "select product_id, ano, semana_entrega sem_ag, sum(cantidad) cant\
         from sale_mrp_sugerencia_compra_origen \
         group by product_id, ano, semana_entrega"
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        sw = 0
        for r in res:
            sw += 1
            w_cant = float(r["cant"])
            w_ano = r["ano"]
            w_refer = r["product_id"]
            w_sem_agru = r["sem_ag"]
            if w_cant is None:
                w_cant = 0

            sql2 = "select default_code dc, semana se, semana_entrega se_ent, precio_unit pu, partner_id pai, dias di, agrupar_en ae, \
              category ca, agrupado ag,coste co, fecha_necesaria fn, fecha_prevista fp, urgente ur,product_type pt, stock_seguridad ss, \
              cobertura_meses cm , cant_minima cmi  \
              from sale_mrp_sugerencia_compra_origen where product_id = %s and semana_entrega= %s order by fecha_necesaria ASC limit 1"
            self.env.flush_all()
            self.env.cr.execute(sql2, (w_refer, w_sem_agru))
            self.env.invalidate_all()
            res2 = self.env.cr.dictfetchall()
            for s in res2:
                w_default_code = s["dc"]
                w_precio = s["pu"]
                w_prov = s["pai"]
                if w_prov is None:
                    w_prov = -1
                w_dias = s["di"]
                w_agrupar = s["ae"]
                if w_agrupar is None:
                    w_agrupar = 1
                w_categ = s["ca"]
                w_agrupado = 1
                w_coste = s["co"]
                wffen = s["fn"]
                wffep = s["fp"]
                w_urgente = s["ur"]
                w_product_type = s["pt"]
                w_ss = s["ss"]
                wcobertura = s["cm"]
                w_can_min = s["cmi"]
                w_sem = s["se"]
                w_sem_entrega = s["se_ent"]

            w_estado = "pendiente"
            #   NULLIF(%s,-1) graba el valor de %s, o null si es -1, que previamente ponemos con un if xxx is None: x = -1
            sql = "INSERT INTO sale_mrp_sugerencia_compra (default_code, product_id,ano,semana,cantidad,precio_unit, partner_id  ,dias ,agrupar_en, \
              category,agrupado,coste,fecha_necesaria,fecha_prevista,urgente,state,product_type, stock_seguridad, \
              cobertura_meses, cant_minima, semana_entrega ) \
              VALUES (%s,%s,%s,%s,%s,%s,NULLIF(%s,-1),%s,%s,%s,%s,%s,%s,%s,%s,%s, %s, %s, %s, %s, %s ) "
            self.env.flush_all()
            self._cr.execute(
                sql,
                (
                    w_default_code,
                    w_refer,
                    w_ano,
                    w_sem,
                    w_cant,
                    w_precio,
                    w_prov,
                    w_dias,
                    w_agrupar,
                    w_categ,
                    w_agrupado,
                    w_coste,
                    wffen,
                    wffep,
                    w_urgente,
                    w_estado,
                    w_product_type,
                    w_ss,
                    wcobertura,
                    w_can_min,
                    w_sem_entrega,
                ),
            )
            self.env.invalidate_all()

    # Creo la tabla final de compras
    def crear_sugerencias_compra2_COPIA(self):
        ################ AGRUPO LAS SUG. COMPRA -->  agrupo por semana #############################
        compras_obj = self.env["sale.mrp.sugerencia.compra.origen"]

        hoy = datetime.now()

        sql = "select id, product_id, ano, semana,fecha_prevista,dias, agrupar_en  \
              from sale_mrp_sugerencia_compra_origen \
              where agrupado=0 \
             order by product_id,ano,semana"
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()

        for r in res:
            w_id = r["id"]
            w_ano = r["ano"]
            w_sem = r["semana"]
            w_refer = r["product_id"]
            w_fecha = r["fecha_prevista"]
            w_dias = r["dias"]
            w_agrupar = r["agrupar_en"]
            if w_agrupar is None:
                w_agrupar = 1

            w_fec = fields.Datetime.to_datetime(
                w_fecha
            )  # Traduzco fecha a formato datetime

            waa = w_fec.strftime("%Y")
            wss = w_fec.strftime("%W")
            d = str(waa) + "-W" + str(wss)
            f_in = datetime.strptime(d + "-1", "%Y-W%W-%w")

            w_fec_ini = (
                f_in - timedelta((w_agrupar - 1) * 7)
            )  # como tengo la fecha del lunes de esa semana, resto 1 periodo a agrupar, para que se vaya a la semana anterior si tiene 2, o ...

            #           consul_ids=compras_obj.search([('ano','>=',wano),('semana','>=',wsem),('product_id', '=', w_pro),('agrupado','=',1)], limit=1)

            consul_ids = compras_obj.search(
                [
                    ("fecha_agrupada", ">=", w_fec_ini.strftime("%Y-%m-%d")),
                    ("product_id", "=", w_refer),
                    ("agrupado", "=", 1),
                ],
                limit=1,
            )

            if consul_ids:
                # print "     ----- encontrado agrupado %s ---" %(compras_ids)
                w_fec_agrupa = consul_ids.fecha_agrupada
            else:
                w_fec_agrupa = w_fecha

            w_fec = fields.Datetime.to_datetime(
                w_fec_agrupa
            )  # Traduzco fecha a formato datetime
            w_fec_pedido = w_fec - timedelta(w_dias)

            if w_fec_pedido < hoy:
                w_fec_pedido = hoy
                w_fec_agrupa = w_fec_pedido + timedelta(w_dias)

            compras_ids = compras_obj.search([("id", "=", w_id)], limit=1)

            val = {
                "fecha_agrupada": w_fec_agrupa,
                "fecha_pedido": w_fec_pedido,
                "agrupado": 1,
            }
            compras_ids.write(val)

        # Ahora agrupo por periodo de agrupacion y misma referencia

        sql = "select product_id, ano, fecha_agrupada fec_ag, sum(cantidad) cant\
         from sale_mrp_sugerencia_compra_origen \
         group by product_id, ano, fecha_agrupada"
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            w_cant = float(r["cant"])
            w_ano = r["ano"]
            w_refer = r["product_id"]
            w_fecha_agru = r["fec_ag"]
            if w_cant is None:
                w_cant = 0

            sql2 = "select default_code dc, semana se, precio_unit pu, partner_id pai, dias di, agrupar_en ae, \
              category ca, agrupado ag,coste co, fecha_necesaria fn, fecha_prevista fp, urgente ur,product_type pt, stock_seguridad ss, \
              cobertura_meses cm , cant_minima cmi  \
              from sale_mrp_sugerencia_compra_origen where product_id = %s and fecha_agrupada= %s order by fecha_necesaria ASC limit 1"
            self.env.flush_all()
            self.env.cr.execute(sql2, (w_refer, w_fecha_agru))
            self.env.invalidate_all()
            res2 = self.env.cr.dictfetchall()
            for s in res2:
                w_default_code = s["dc"]
                w_precio = s["pu"]
                w_prov = s["pai"]
                if w_prov is None:
                    w_prov = -1
                w_dias = s["di"]
                w_agrupar = s["ae"]
                if w_agrupar is None:
                    w_agrupar = 1
                w_categ = s["ca"]
                w_agrupado = 1
                w_coste = s["co"]
                wffen = s["fn"]
                wffep = s["fp"]
                w_urgente = s["ur"]
                w_product_type = s["pt"]
                w_ss = s["ss"]
                wcobertura = s["cm"]
                w_can_min = s["cmi"]

                w_fecha_0 = str(wffep)[:10]
                w_fecha_time = datetime.strptime(
                    w_fecha_0, "%Y-%m-%d"
                )  # Traduzco fecha a formato datetime

                #              w_sem=int(w_fecha_time.strftime("%W") )
                w_sem = w_fecha_time.isocalendar()[1]

            w_estado = "pendiente"
            #   NULLIF(%s,-1) graba el valor de %s, o null si es -1, que previamente ponemos con un if xxx is None: x = -1
            sql = "INSERT INTO sale_mrp_sugerencia_compra (default_code, product_id,ano,semana,cantidad,precio_unit, partner_id  ,dias ,agrupar_en, \
              category,agrupado,coste,fecha_necesaria,fecha_prevista,urgente,state,product_type, stock_seguridad, \
              cobertura_meses, cant_minima ) \
              VALUES (%s,%s,%s,%s,%s,%s,NULLIF(%s,-1),%s,%s,%s,%s,%s,%s,%s,%s,%s, %s, %s, %s, %s ) "
            self.env.flush_all()
            self._cr.execute(
                sql,
                (
                    w_default_code,
                    w_refer,
                    w_ano,
                    w_sem,
                    w_cant,
                    w_precio,
                    w_prov,
                    w_dias,
                    w_agrupar,
                    w_categ,
                    w_agrupado,
                    w_coste,
                    wffen,
                    wffep,
                    w_urgente,
                    w_estado,
                    w_product_type,
                    w_ss,
                    wcobertura,
                    w_can_min,
                ),
            )
            self.env.invalidate_all()

    def prepara_sugerencia_compra(self, refer, w_cant):
        resul = []
        res = {}

        # saco el precio mas bajo, independientemente de la cantidad
        prov_id = False
        w_responsable_compras = " "
        w_can_min = w_dias = 0
        w_precio = 9999999.99
        hoy = fields.Date.today()
        for supplier in refer.seller_ids:
            if (
                supplier.date_start and supplier.date_start > hoy
            ):  # si fecha fin < hoy, sigue con otro
                continue
            if (
                supplier.date_end and supplier.date_end < hoy
            ):  # si fecha fin < hoy, sigue con otro
                continue
            if w_precio > supplier.price and supplier.price:
                w_precio = supplier.price
                prov_id = supplier.id
                w_dias = supplier.delay
                if not w_dias or w_dias <= 0 or w_dias is None:
                    w_dias = 1  # pongo por defecto 1 si no tiene nada el prov
                w_can_min = supplier.min_qty if supplier.min_qty else 1
                w_name = supplier.partner_id.id
                # v18: responsable_compras venia de un modulo v10 no migrado
                if (
                    "responsable_compras" in supplier.partner_id._fields
                    and supplier.partner_id.responsable_compras
                ):
                    w_responsable_compras = supplier.partner_id.responsable_compras.name
                else:
                    w_responsable_compras = " "

        #  @@@@@ LO SIGUIENTE SUSTITUYE A LO ANTERIOR   ---> 15-7-2020 Dejo que saque el precio menor, independientemente de la cantidad

        #       sw = 0
        #       prov_ids = sorted ( refer.seller_ids, key=lambda x: x.sequence)
        #       for supplier in prov_ids:
        #           if w_cant < supplier.min_qty:
        #              continue
        #           if sw==0:
        #              sw += 1
        #              w_precio=supplier.price
        #              prov_id = supplier.id
        #              w_dias=supplier.delay
        #              if not w_dias or w_dias<=0 or w_dias==None:
        #                 w_dias=1  # pongo por defecto 1 si no tiene nada el prov
        #              w_can_min = supplier.min_qty if supplier.min_qty else 1
        #              w_name = supplier.partner_id.id
        #           if w_precio > supplier.price and supplier.price:
        #              w_precio=supplier.price
        #              prov_id = supplier.id
        #              w_dias=supplier.delay
        #              if not w_dias or w_dias<=0 or w_dias==None:
        #                 w_dias=1  # pongo por defecto 1 si no tiene nada el prov
        #              w_can_min = supplier.min_qty if supplier.min_qty else 1
        #              w_name = supplier.partner_id.id

        if prov_id:
            res["prov"] = w_name
            res["resp"] = w_responsable_compras
            res["dias"] = w_dias
            res["precio"] = w_precio
            res["can_min"] = w_can_min
            resul.append(res)
        else:
            res["prov"] = None  # v18: SQL parametrizado, None -> NULL
            res["resp"] = " "
            res["dias"] = 0
            res["precio"] = 0
            res["can_min"] = 0
            resul.append(res)

        return resul
