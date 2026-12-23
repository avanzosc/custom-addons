# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
# Lineas largas del codigo v10 (SQL):
# ruff: noqa: E501
import math
from datetime import datetime, timedelta  # noqa: F401

from odoo import _, api, fields, models  # noqa: F401
from odoo.exceptions import UserError, ValidationError  # noqa: F401


class SaleMrpSugerenciaCorteOrigen(models.Model):
    _name = "sale.mrp.sugerencia.corte.origen"
    _description = "Sugerencias Ventas MRP corte Origen"
    _order = "product_id, ano, semana asc"

    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer()
    origen = fields.Char()
    fecha_necesaria = fields.Datetime(
        readonly=True,
        store=True,
        help="Fecha necesaria para cumplir la necesidad",
    )
    fecha_prevista = fields.Datetime(
        string="Fecha de Fin Prevista",
        readonly=True,
        store=True,
        help="Fecha prevista de terminacion",
    )
    fecha_inicio = fields.Datetime(
        readonly=True,
        store=True,
        help="Fecha de Inicio = Fecha necesaria - dias (-1 dia de seguridad) ",
    )
    fecha_actual = fields.Datetime(readonly=True)
    fecha_agrupada = fields.Datetime(
        string="Fecha de Inicio Agrupada",
        help="Fecha agrupada segun el periodo de agrupacion marcado en Categoria/Producto \n"
        "Para agrupar, considera desde el lunes de la fecha de inicio y mira ordenes anteriores \n "
        "dentro de las semanas de agrupacion \n"
        "Si tiene 2 semanas, considera esa misma mas la anterior (x=semana-1)",
    )
    agrupar_en = fields.Integer("Agrupar en", help="Semanas para agrupar ordenes")
    agrupado = fields.Integer(default=0)

    urgente = fields.Boolean(default=False, store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Fabricacion", help="Dias de entrega")
    # Migracion v18: campo comentado, el modelo 'mrp.routing' no existe en v18.
    #     ruta_id=fields.Many2one('mrp.routing',string="Ruta")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    stock_real = fields.Float(
        "Stock Real", related="product_id.qty_available", readonly=True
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
    product_id_origen = fields.Many2one(
        "product.product",
        string="Prod. Origen ",
        help="Producto Padre origen --> Linea Pedido de venta, MPS o St.Seguridad",
    )
    mp_id = fields.Many2one("product.product", "Mat. Prima")
    peso = fields.Float(digits=(9, 2))
    peso_total = fields.Float(digits=(9, 2))


class SaleMrpSugerenciaCorte(models.Model):
    _name = "sale.mrp.sugerencia.corte"
    _description = "Sugerencias Ventas MRP corte"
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
    semana = fields.Integer()
    fecha_necesaria = fields.Datetime(
        readonly=True,
        store=True,
        help="Fecha necesaria para cumplir la necesidad",
    )
    fecha_prevista = fields.Datetime(
        string="Fecha de Fin Prevista",
        readonly=True,
        store=True,
        help="Fecha prevista de terminacion",
    )
    fecha_inicio = fields.Datetime(
        readonly=True,
        store=True,
        help="Fecha de Inicio = Fecha necesaria - dias (-1 dia de seguridad) ",
    )
    fecha_actual = fields.Datetime(compute="_compute_fecha_actual", readonly=True)
    fecha_agrupada = fields.Datetime(
        string="Fecha de Inicio Agrupada",
        help="Fecha agrupada segun el periodo de agrupacion marcado en Categoria/Producto \n"
        "Para agrupar, considera desde el lunes de la fecha de inicio y mira ordenes anteriores \n "
        "dentro de las semanas de agrupacion \n"
        "Si tiene 2 semanas, considera esa misma mas la anterior (x=semana-1)",
    )
    agrupar_en = fields.Integer("Agrupar en", help="Semanas para agrupar ordenes")
    agrupado = fields.Integer(default=0)

    urgente = fields.Boolean(compute="_compute_urgente", default=False, store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Fabricacion", help="Dias de entrega")
    # Migracion v18: campo comentado, el modelo 'mrp.routing' no existe en v18.
    #     ruta_id=fields.Many2one('mrp.routing',string="Ruta")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    stock_real = fields.Float(
        "Stock Real", related="product_id.qty_available", readonly=True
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
    mp_id = fields.Many2one("product.product", "Mat. Prima")
    peso = fields.Float(digits=(9, 2))
    peso_total = fields.Float(digits=(9, 2))

    def calcular_sugerencia_corte(self):
        ################ SUGERENCIAS DE corte    #############################
        self.env.flush_all()
        self._cr.execute(
            "DELETE FROM sale_mrp_sugerencia_corte_origen"
        )  # borro la tabla de mrp.sugerido.corte
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "ALTER SEQUENCE sale_mrp_sugerencia_corte_origen_id_seq RESTART with 1"
        )
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "DELETE FROM sale_mrp_sugerencia_corte"
        )  # borro la tabla de mrp.sugerido.corte
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "ALTER SEQUENCE sale_mrp_sugerencia_corte_id_seq RESTART with 1"
        )
        self.env.invalidate_all()

        # print "**Creando sugerencia corte...."
        self.crear_sugerencias_corte1()
        self.crear_sugerencias_corte2()

    def crear_sugerencias_corte1(self):
        sql = (
            "select product_id, ano , semana, necesidad nn, origen, categ_id, product_id_ov padre \
              from sale_mrp \
              where necesidad > 0 and tipo_producto='corte' \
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

            for refer in self.env["product.product"].search([("id", "=", w_refer)]):
                w_default_code = refer.default_code
                w_peso = refer.weight
                w_tiempo = 0
                w_ruta = (
                    0  # v10: refer.bom_ids.routing_id.id (mrp.routing no existe en v18)
                )
                if not w_ruta:
                    w_ruta = 0
                # get_agrupa_pedido() era de un modulo v10 no migrado
                w_agrupar = (
                    refer.get_agrupa_pedido()
                    if hasattr(refer, "get_agrupa_pedido")
                    else None
                )  # saco con la funcion que hemos definido el product.template
                if w_agrupar is None:
                    w_agrupar = 1

                for ruta in refer.bom_ids.operation_ids:
                    w_tiempo += ruta.time_cycle

                compon_ids = (
                    refer.bom_ids.bom_line_ids
                )  # Saco la materia prima --> la chapa
                mat_prima_id = -1
                for com in compon_ids:
                    if com.product_id.categ_id.id == 51:
                        continue
                    mat_prima_id = com.product_id.id
                w_dias = math.ceil(((w_tiempo * 60) / 3600 * w_cant) / 8)

                #  ########## CALCULO DE FECHAS ******************************************
                #              d=str(w_ano)+"-W"+str(w_sem-1)   # restando -1 se saca la semana exacta
                d = str(w_ano) + "-W" + str(w_sem)
                necesa = datetime.strptime(
                    d + "-1", "%Y-W%W-%w"
                )  # saco el lunes de la semana
                hoy = datetime.now()
                w_fecha_agrupada = (
                    necesa  # la fecha agrupada es la fecha necesaria que es el lunes
                )
                w_fec = w_fecha_agrupada
                previs = w_fec - timedelta(
                    1
                )  # La fecha final de la OF sera la fecha agrupada - 1, el dia antes
                vie = datetime.strptime(
                    (str(previs.strftime("%Y")) + "-W" + str(previs.strftime("%W")))
                    + "-5",
                    "%Y-W%W-%w",
                )  # saco el viernes de la fecha prevista
                previs = vie
                inicio = (
                    previs - timedelta(w_dias)
                )  # calculo el viernes de la fecha final, y resto los dias que tarda, asi saco la fecha inicial

                #              inicio=necesa-timedelta(w_dias)-timedelta(1)
                #              previs=w_fec+timedelta(w_dias)

                w_f = str(hoy)
                w_f = str(necesa)
                wffen = w_f[8:10] + "/" + w_f[5:7] + "/" + w_f[0:4]
                w_f = str(previs)
                wffep = w_f[8:10] + "/" + w_f[5:7] + "/" + w_f[0:4]
                w_f = str(inicio)
                wffei = w_f[8:10] + "/" + w_f[5:7] + "/" + w_f[0:4]
                if previs >= necesa:
                    w_urgente = True
                else:
                    w_urgente = False

                # v18: product.product ya no tiene product_type (modelo v10 no migrado)
                w_product_type = None

                # vals = {
                #'product_id':r['product_id'] ,
                #'ano' :r['ano'] ,
                #'semana':r['semana'] ,
                #'cantidad':w_cant,
                #'ruta_id':w_ruta,from odoo
                #'dias':w_dias,
                #'agrupar_en':w_agrupar,
                # }  %(r['product_id' ],w_ano,w_sem,w_cant,w_precio, w_prov, w_dias, w_agrupar, w_categ,w_coste, w_fecha_actual,w_fecha_necesaria,w_fecha_prevista, w_urgente  )
                # corte_obj.create(vals)
                w_estado = "pendiente"
                # sql="INSERT INTO mrp_sugerencia_corte (product_id,ano,semana,cantidad,ruta_id, dias,agrupar_en, \
                # category,agrupado,fecha_necesaria,fecha_prevista,fecha_inicio,urgente,state) \
                # VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'%s','%s','%s',%s,'%s' ) "  %(r['product_id' ],w_ano,w_sem,w_cant,w_ruta,  w_dias, w_agrupar, w_categ,0, wffen,wffep,wffei, w_urgente,w_estado)
                w_peso_total = w_cant * w_peso
                sql = "INSERT INTO sale_mrp_sugerencia_corte_origen (default_code,product_id,ano,semana,cantidad,dias,agrupar_en, \
                       category,agrupado,fecha_necesaria,fecha_prevista,fecha_inicio,urgente,state, product_type, origen, product_id_origen, mp_id, peso, peso_total) \
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s, %s, %s, %s, NULLIF(%s, -1), %s, %s ) "

                self.env.flush_all()
                self._cr.execute(
                    sql,
                    (
                        w_default_code,
                        r["product_id"],
                        w_ano,
                        w_sem,
                        w_cant,
                        w_dias,
                        w_agrupar,
                        w_categ,
                        0,
                        wffen,
                        wffep,
                        wffei,
                        w_urgente,
                        w_estado,
                        w_product_type,
                        w_origen,
                        w_padre,
                        mat_prima_id,
                        w_peso,
                        w_peso_total,
                    ),
                )
                self.env.invalidate_all()

    def crear_sugerencias_corte2(self):
        ################ AGRUPO LAS SUG. corteCION --> pongo la fecha de agrupado #############################
        hoy = datetime.now()

        corte_obj = self.env["sale.mrp.sugerencia.corte.origen"]

        sql = "select id, product_id, ano, semana,fecha_inicio,dias, agrupar_en  \
              from sale_mrp_sugerencia_corte_origen  \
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
            w_fecha = r["fecha_inicio"]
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
            w_fec_ini = f_in - timedelta(
                (w_agrupar - 1) * 7
            )  # como tengo la fecha del lunes de esa semana, resto 1 perio
            # print "*********atras en ***** Ref:%s-agru:%s fecha:%s   *****" %(w_refer,w_agrupar,w_fec_ini)

            #           consul_ids=compras_obj.search([('ano','>=',wano),('semana','>=',wsem),('product_id', '=', w_pro),('agrupado','=',1)], limit=1)

            consul_ids = corte_obj.search(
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
            #           w_fec_pedido=w_fec-timedelta(w_dias)
            w_fec_pedido = w_fec

            if w_fec_pedido < hoy:
                w_fec_pedido = hoy
                #              w_fec_agrupa=w_fec_pedido+timedelta(w_dias)
                w_fec_agrupa = w_fec_pedido

            corte_ids = corte_obj.search([("id", "=", w_id)], limit=1)

            val = {
                "fecha_agrupada": w_fec_agrupa,
                "agrupado": 1,
            }
            corte_ids.write(val)

        # Ahora agrupo por periodo de agrupacion y misma referencia

        sql = "select product_id, ano, fecha_agrupada fec_ag, sum(cantidad) cant\
         from sale_mrp_sugerencia_corte_origen \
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

            sql2 = "select default_code dc, semana se, dias di, agrupar_en ae, \
              category ca, agrupado ag, fecha_necesaria fn, fecha_prevista fp, fecha_inicio fi, urgente ur,product_type pt, mp_id, peso \
              from sale_mrp_sugerencia_corte_origen where product_id = %s and fecha_agrupada= %s order by fecha_necesaria ASC limit 1"
            self.env.flush_all()
            self.env.cr.execute(sql2, (w_refer, w_fecha_agru))
            self.env.invalidate_all()
            res2 = self.env.cr.dictfetchall()
            for s in res2:
                w_default_code = s["dc"]
                w_dias = s["di"]
                w_agrupar = s["ae"]
                if w_agrupar is None:
                    w_agrupar = 1
                w_categ = s["ca"]
                w_agrupado = 1
                wffen = s["fn"]
                wffep = s["fp"]
                wffei = s["fi"]
                w_urgente = s["ur"]
                w_product_type = s["pt"]
                w_mp_id = s["mp_id"]
                w_peso = s["peso"]

                w_fecha_0 = str(wffen)[:10]
                w_fecha_time = datetime.strptime(
                    w_fecha_0, "%Y-%m-%d"
                )  # Traduzco fecha a formato datetime

                #              w_sem=int(w_fecha_time.strftime("%W") )
                w_sem = w_fecha_time.isocalendar()[1]
                if w_mp_id is None:
                    w_mp_id = -1

            w_estado = "pendiente"
            w_peso_total = w_cant * w_peso
            #   NULLIF(%s,-1) graba el valor de %s, o null si es -1, que previamente ponemos con un if xxx is None: x = -1
            sql = "INSERT INTO sale_mrp_sugerencia_corte (default_code, product_id, ano, semana, cantidad, dias ,agrupar_en, \
              category, agrupado,  fecha_necesaria, fecha_prevista, fecha_inicio, fecha_agrupada, urgente, state, product_type, mp_id, peso, peso_total) \
              VALUES (%s, %s, %s, %s, %s, %s, NULLIF(%s,-1), %s, %s, %s, %s, %s, %s, %s, %s, %s, NULLIF(%s,-1), %s, %s ) "
            self.env.flush_all()
            self._cr.execute(
                sql,
                (
                    w_default_code,
                    w_refer,
                    w_ano,
                    w_sem,
                    w_cant,
                    w_dias,
                    w_agrupar,
                    w_categ,
                    w_agrupado,
                    wffen,
                    wffep,
                    wffei,
                    w_fecha_agru,
                    w_urgente,
                    w_estado,
                    w_product_type,
                    w_mp_id,
                    w_peso,
                    w_peso_total,
                ),
            )
            self.env.invalidate_all()
