# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
# Lineas largas del codigo v10 (SQL):
# ruff: noqa: E501
import threading
from datetime import datetime, timedelta  # noqa: F401

from odoo import _, api, fields, models  # noqa: F401
from odoo.exceptions import UserError, ValidationError  # noqa: F401

# v10 guardaba el estado del calculo en atributos del registro
# (self.posicion, self.padre, ...). En v18 los registros no admiten
# atributos nuevos: se guardan por hilo de ejecucion.
_ESTADO_MRP = threading.local()


def _estado_mrp(nombre, defecto=0):
    def getter(self):
        return getattr(_ESTADO_MRP, nombre, defecto)

    def setter(self, valor):
        setattr(_ESTADO_MRP, nombre, valor)

    return property(getter, setter)


class SaleMrp(models.Model):
    _name = "sale.mrp"
    _description = "MRP Multinivel de Ventas"

    posicion = _estado_mrp("posicion")
    padre = _estado_mrp("padre")
    cant_padre = _estado_mrp("cant_padre")
    ov_name = _estado_mrp("ov_name", "")
    wano = _estado_mrp("wano")
    wsemana = _estado_mrp("wsemana")

    tipo = fields.Char("Mod")
    origen = fields.Char()
    parent_id = fields.Integer("id Padre")
    nivel = fields.Integer("Niv")
    default_code = fields.Char(string="Referencia")
    product_id = fields.Many2one(
        "product.product",
        string="Producto",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Cliente",
    )
    ano = fields.Integer("Año")
    semana = fields.Integer("Sem")
    cantidad = fields.Float(digits="Product Unit of Measure", help="Cantidad en OV")
    cantidad_ldm = fields.Float("Q en LdM", digits="Product Unit of Measure")

    cantidad_st = fields.Float(
        "Q Exi", digits="Product Unit of Measure", help="Cantidad Exist. utilizada"
    )
    cantidad_oc = fields.Float(
        "Q OCs", digits="Product Unit of Measure", help="Cantidad OCs utilizada "
    )
    cantidad_of = fields.Float(
        "Q OFs", digits="Product Unit of Measure", help="Cantidad OFs utilizada "
    )
    cantidad_su = fields.Float(
        "Q Sub", digits="Product Unit of Measure", help="Cantidad Sub utilizada "
    )

    necesidad = fields.Float(digits="Product Unit of Measure", help="Necesidad Neta")

    categ_id = fields.Many2one("product.category", string="Categoria")
    fecha_confirmada = fields.Datetime()
    tipo_producto = fields.Char()
    product_id_ov = fields.Many2one(
        "product.product",
        string="Prod. Origen ",
        help="Producto Padre origen --> Linea Pedido de venta, MPS o St.Seguridad",
    )

    can_exis = fields.Float(
        "Q Exis",
        digits="Product Unit of Measure",
        help="Q Total Existencias Netas en Ubicacion a incluir",
    )
    can_ocs = fields.Float(
        "Q Tot OC",
        digits="Product Unit of Measure",
        help="Q Total en OC's pte de recibir",
    )
    can_ovs = fields.Float(
        "Q Tot OV",
        digits="Product Unit of Measure",
        help="Q Total en OV's pte de entregar",
    )
    can_mps = fields.Float(
        "Q Tot MPS",
        digits="Product Unit of Measure",
        help="Q Total en MPS del producto origen",
    )
    can_neto_ovta = fields.Float(
        "Q Neto OV",
        digits="Product Unit of Measure",
        help="Q Total Neto = Neto de Exist - Q Tot OV",
    )
    can_neto_mps = fields.Float(
        "Q Neto MPS",
        digits="Product Unit of Measure",
        help="Q Total Neto MPS = Neto de Exist - Q Tot MPS",
    )
    pte_compra = fields.Float(digits="Product Unit of Measure")
    neto_ex = fields.Float(
        "Nec Ex",
        digits="Product Unit of Measure",
        help="Nec Ex = Qty - Q exist Utilizada",
    )
    consumo_ini_des = fields.Float(
        "Consumo Inicial Descont. Exist",
        digits="Product Unit of Measure",
        help="Consumo Inicial descontado de Existencias",
    )
    can_tot_hijos = fields.Float(
        "Q Tot Hijos",
        digits="Product Unit of Measure",
        help="Q Total de los hijos, ( Suma de Qty en OV de nivel >0) ",
    )

    def get_hijos(self, object, level=1):  # noqa: C901  # tenia level=0
        result = []

        def _get_rec(object, level, wcant_2, wcant_3):  # noqa: C901
            for l in object:
                self.posicion += 1
                if self.posicion == 1:
                    res = {}
                    res["posic"] = self.posicion
                    res["nivel"] = 0.0
                    res["parent_id"] = self.padre
                    res["default_code"] = ""
                    res["name"] = ""
                    res["product_id"] = 0
                    res["cantidad_ldm"] = 0
                    #                  res['cantidad'] = 0
                    res["tipo"] = ""
                    wnecesario = wcant_2
                    res["necesa"] = wnecesario
                    res["categ"] = 0

                    sql = (
                        "select id,coalesce(compras_ptes - com_des, 0) cp, coalesce(subcon_ptes - sub_des, 0) sp, coalesce(fabrica_ptes - fab_des, 0) fp, coalesce(stock_inicial - sin_des, 0) ep\
                   from sale_mrp_datos where product_id=%s limit 1 "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(sql, (self.padre,), (self.padre,))
                    self.env.invalidate_all()
                    resul = self.env.cr.dictfetchall()
                    wid = wep = wcp = wsp = wfp = 0
                    wepd = wcpd = wspd = wfpd = 0
                    for r in resul:
                        wid = r["id"]
                        wep = float(r["ep"])  # existencias
                        wcp = float(r["cp"])  # compras
                        wsp = float(r["sp"])  # subcon
                        wfp = float(r["fp"])  # o.fabricacion
                    wresto = float(wnecesario)
                    w_insertar = False
                    if wep > 0 and wresto > 0:
                        w_insertar = True
                        if wep <= wresto:
                            wepd = wep
                            wresto -= wep
                        else:
                            wepd = wresto
                            wresto = 0
                    if wcp > 0 and wresto > 0:
                        w_insertar = True
                        if wcp <= wresto:
                            wcpd = wcp
                            wresto -= wcp
                        else:
                            wcpd = wresto
                            wresto = 0
                    if wsp > 0 and wresto > 0:
                        w_insertar = True
                        if wsp <= wresto:
                            wspd = wsp
                            wresto -= wsp
                        else:
                            wspd = wresto
                            wresto = 0
                    if wfp > 0 and wresto > 0:
                        w_insertar = True
                        if wfp <= wresto:
                            wfpd = wfp
                            wresto -= wfp
                        else:
                            wfpd = wresto
                            wresto = 0

                    #  grabo lo descontado en la tabla de datos
                    if wid and w_insertar:
                        sql_u = (
                            "UPDATE sale_mrp_datos set sin_des = sin_des + %s, com_des = com_des + %s,\
                       sub_des = sub_des + %s, fab_des = fab_des + %s where id = %s"
                        )
                        self.env.flush_all()
                        self.env.cr.execute(
                            sql_u,
                            (wepd, wcpd, wspd, wfpd, wid),
                            (wepd, wcpd, wspd, wfpd, wid),
                        )
                        self.env.invalidate_all()

                    # inserto la partida descontada
                    if wid and w_insertar:
                        sql_i = (
                            "INSERT into sale_mrp_datos_lineas (mrp_id, origen, exist, compras, subcon, fabrica, ano, semana )\
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s ) "
                        )
                        self.env.flush_all()
                        self.env.cr.execute(
                            sql_i,
                            (
                                wid,
                                self.ov_name,
                                wepd,
                                wcpd,
                                wspd,
                                wfpd,
                                self.wano,
                                self.wsemana,
                            ),
                            (
                                wid,
                                self.ov_name,
                                wepd,
                                wcpd,
                                wspd,
                                wfpd,
                                self.wano,
                                self.wsemana,
                            ),
                        )
                        self.env.invalidate_all()

                    wnec_neta = float(wresto)
                    wnecesario = wcant_2 = (
                        wnec_neta  # pongo a wnecesario lo que tiene wnec_neta, para que lo pase como padre
                    )

                    res["neta"] = wnec_neta
                    res["exi"] = wepd
                    res["com"] = wcpd
                    res["sub"] = wspd
                    res["fab"] = wfpd

                    #                  w_cantidad = self.cant_padre
                    #                  q_padre = w_cantidad
                    result.append(res)
                    self.posicion += 1

                res = {}
                res["posic"] = self.posicion
                res["nivel"] = level
                res["parent_id"] = l.bom_id.product_id.id
                res["default_code"] = l.product_id.default_code
                res["name"] = l.product_id.name
                res["product_id"] = l.product_id.id
                res["categ"] = l.product_id.categ_id.id
                cant_ldm = l.bom_id.product_qty if l.bom_id.product_qty else 1
                w_cantidad = l.product_qty / cant_ldm
                wnecesario = l.product_qty * wcant_2 / cant_ldm
                #               wnecesario  = l.product_qty * wcant_3 / cant_ldm  # pongo asi, porque quiero que la cantidad = la necesidad neta del padre
                res["necesa"] = wnecesario

                res["cantidad_ldm"] = w_cantidad
                res["tipo"] = l.product_id.tipo_comp_fab
                #               res['cantidad'] = w_cantidad * q_padre

                datos = self.resta_datos(l.product_id.id, wnecesario)

                wnec_neta = datos[0]
                wepd = datos[1]
                wcpd = datos[2]
                wspd = datos[3]
                wfpd = datos[4]

                res["neta"] = wnec_neta
                #               wnec_neta = float(wresto)

                res["exi"] = wepd
                res["com"] = wcpd
                res["sub"] = wspd
                res["fab"] = wfpd

                result.append(res)
                # if l.child_line_ids:
                if l.child_line_ids:
                    if level < 9:
                        level += 1
                    wnecesario = wnec_neta  # pongo a wnecesario lo que tiene wnec_neta, para que lo pase como padre
                    _get_rec(l.child_line_ids, level, wnecesario, wnec_neta)
                    if level > 1 and level < 9:  # antes tenia level>0 and level<9
                        level -= 1
            return result

        children = _get_rec(object, level, self.cant_padre, 0)

        return children

    def resta_datos(self, w_prod_id, wnecesario):
        # 1 -----------------------------------------------
        datos = []
        sql = (
            "select id, coalesce(compras_ptes - com_des, 0) cp, coalesce(subcon_ptes - sub_des, 0) sp, coalesce(fabrica_ptes - fab_des, 0) fp, coalesce(stock_inicial - sin_des, 0) ep\
        from sale_mrp_datos   where product_id=%s limit 1 "
        )
        self.env.flush_all()
        self.env.cr.execute(sql, (w_prod_id,))
        self.env.invalidate_all()
        resul = self.env.cr.dictfetchall()
        wid = wep = wcp = wsp = wfp = 0
        wepd = wcpd = wspd = wfpd = 0
        for r in resul:
            wid = r["id"]
            wep = float(r["ep"])  # existencias
            wcp = float(r["cp"])  # compras
            wsp = float(r["sp"])  # subcon
            wfp = float(r["fp"])  # o.fabricacion
        wresto = wnecesario
        w_insertar = False
        if wep > 0 and wresto > 0:
            w_insertar = True
            if wep <= wresto:
                wepd = wep
                wresto -= wep
            else:
                wepd = wresto
                wresto = 0
        if wcp > 0 and wresto > 0:
            w_insertar = True
            if wcp <= wresto:
                wcpd = wcp
                wresto -= wcp
            else:
                wcpd = wresto
                wresto = 0
        if wsp > 0 and wresto > 0:
            w_insertar = True
            if wsp <= wresto:
                wspd = wsp
                wresto -= wsp
            else:
                wspd = wresto
                wresto = 0
        if wfp > 0 and wresto > 0:
            w_insertar = True
            if wfp <= wresto:
                wfpd = wfp
                wresto -= wfp  # pongo a wnecesario lo que tiene wnec_neta, para que lo pase como padre

            else:
                wfpd = wresto
                wresto = 0

        wnec_neta = float(wresto) if wresto else 0

        datos.append(wnec_neta)
        datos.append(wepd)
        datos.append(wcpd)
        datos.append(wspd)
        datos.append(wfpd)

        #  grabo lo descontado en la tabla de datos
        if wid and w_insertar:
            sql_u = (
                "UPDATE sale_mrp_datos set sin_des = sin_des + %s, com_des = com_des + %s, sub_des = sub_des + %s,\
            fab_des = fab_des + %s where id = %s"
            )
            self.env.flush_all()
            self.env.cr.execute(sql_u, (wepd, wcpd, wspd, wfpd, wid))
            self.env.invalidate_all()
        # inserto la partida descontada
        if wid and w_insertar:
            sql_i = (
                "INSERT into sale_mrp_datos_lineas (mrp_id, origen, exist, compras, subcon, fabrica, ano, semana )\
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s ) "
            )
            self.env.flush_all()
            self.env.cr.execute(
                sql_i,
                (wid, self.ov_name, wepd, wcpd, wspd, wfpd, self.wano, self.wsemana),
            )
            self.env.invalidate_all()
        # 2 -----------------------------------------------
        return datos

    def generar_sale_mrp(self, tipo, incluir_mps, incluir_ssegur):
        # Lo siguiente ya no hace falta porque el que manda es el mps de mrp ventas 19/01/2021
        #       self.crear_mps_de_fabrica()  # Generamos el mps de ventas copiando el mps del mrp de fabricacion.

        self.env.flush_all()
        self._cr.execute("DELETE FROM sale_mrp")  # borro la tabla
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_mrp_id_seq RESTART with 1")
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("DELETE FROM sale_mps_lineas")  # borro la tabla
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_mps_lineas_id_seq RESTART with 1")
        self.env.invalidate_all()
        sql_9 = "UPDATE sale_mps set cantidad_ventas = 0, cantidad_mps = cantidad "  # reinicio el campo cantidad_ventas y cantidad_mps
        self.env.flush_all()
        self.env.cr.execute(sql_9)
        self.env.invalidate_all()

        # print "   Creando datos"
        self.crear_temporal()
        # print "   Final Creando datos"

        # print "   Generando Consumos"
        self.generar_consumos()

        # print "   Generando Ventas..."
        self.generar_ventas(tipo)

        if incluir_mps:
            # print "   Generando MPS"
            self.generar_mps()

        #       if incluir_ssegur:
        #          print "   Generando S. Seguridad "
        #          self.generar_s_seguridad()

        # print "   Calculando Hijos..."
        self.calcular_total_hijos()

        return False

    def crear_mps_de_fabrica(self):
        return True
        # v10: metodo desactivado (ya devolvia True al principio); codigo
        # original sin ejecutar:

        # self._cr.execute("DELETE FROM sale_mps_lineas")  # borro la tabla
        # self._cr.execute("DELETE FROM sale_mps")  # borro la tabla
        # self._cr.execute("ALTER SEQUENCE sale_mps_lineas_id_seq RESTART with 1")
        # self._cr.execute("ALTER SEQUENCE sale_mps_id_seq RESTART with 1")

        # # mrp.mps es de Odoo Enterprise (v10 ya no lo usaba: return True arriba)
        # mps_obj = self.env["mrp.mps"]
        # mps_f_obj = self.env["sale.mps"]
        # cond = [("id", ">=", "0")]
        # regis = mps_obj.search(cond)
        # for r in regis:
        # vals = {
        # "product_id": r.product_id.id,
        # "ano": r.ano,
        # "semana": r.semana,
        # "cantidad": r.cantidad,
        # "repetir": r.repetir,
        # "netea_mps": r.netea_mps,
        # }

        # mps_f_obj.create(vals)  # grabo en mps el mps del mrp de fabricacion

    def generar_ventas(self, tipo):
        hoy = datetime.now()
        wano_hoy = int(hoy.strftime("%Y"))
        #       wsem_hoy=int(hoy.strftime("%W") ) + 1
        wsem_hoy = hoy.isocalendar()[1]

        sale_obj = self.env["sale.order.line"]

        #       cond = [('order_id.state','=','sale'), ('product_tmpl_id.categ_id.type','!=','service' ), ('order_id.name','in',('OV190899','OV190167') ) ]

        if tipo == 2:  # Hemos seleccionado todos para calcular todas las ventas
            cond = [
                ("order_id.state", "=", "sale"),
                ("product_template_id.type", "!=", "service"),
            ]
            refer = (
                sale_obj.search(cond, order="fecha_confirmada ASC")
                .filtered(lambda r: r.qty_delivered < r.product_uom_qty)
                .sorted(key=lambda x: x.fecha_confirmada)
            )

        else:  # solo calcula la OV seleccionada
            active_ids = self.env.context.get("active_ids", [])
            cond = [
                ("order_id.state", "=", "sale"),
                ("product_template_id.type", "!=", "service"),
                ("order_id.id", "in", active_ids),
            ]
            #          refer = sale_obj.browse(self.env.context.get('active_ids'))
            refer = (
                sale_obj.search(cond, order="fecha_confirmada ASC")
                .filtered(lambda r: r.qty_delivered < r.product_uom_qty)
                .sorted(key=lambda x: x.fecha_confirmada)
            )

        for r in refer:
            # LEER la multinivel de un producto
            self.posicion = 0
            self.ov_name = r.order_id.name
            self.cant_padre = r.product_uom_qty - r.qty_delivered
            self.padre = r.product_id.id

            w_fec0 = (
                r.order_id.fecha_confirmada
                if r.order_id.fecha_confirmada
                else r.order_id.commitment_date
            )
            w_fecha_confirmada = w_fec0
            w_fec1 = fields.Datetime.from_string(w_fec0)
            int(w_fec1.strftime("%m"))
            w_ano = int(w_fec1.strftime("%Y"))
            #           w_sem = int(w_fec1.strftime("%W") ) + 1
            #           w_sem = w_fec1.isocalendar()[1]
            w_ano, w_sem, _dia = w_fec1.isocalendar()
            if w_ano < wano_hoy:
                w_ano = wano_hoy
                w_sem = wsem_hoy
            if w_ano == wano_hoy and w_sem < wsem_hoy:
                w_sem = wsem_hoy
            self.wano = w_ano
            self.wsemana = w_sem

            hijos = self.get_hijos(r.product_id.bom_ids.bom_line_ids)
            sw = 0

            if hijos:
                for linea in hijos:
                    if sw == 0:  # el primero [0] es el padre
                        sw = 1
                        wniv = 0
                        wdef = r.product_id.default_code
                        #                  wnam =linea['name']
                        wpar = r.product_id.id
                        wpro = r.product_id.id
                        wc1 = r.product_uom_qty - r.qty_delivered
                        wc2 = 1
                        wtip = r.product_id.tipo_comp_fab
                        wcat = r.product_id.categ_id.id
                    else:
                        wniv = linea["nivel"]
                        wdef = linea["default_code"]
                        #                  wnam =linea['name']
                        wpar = linea["parent_id"]
                        wpro = linea["product_id"]
                        wc1 = linea["necesa"]
                        wc2 = linea["cantidad_ldm"]
                        wtip = linea["tipo"]
                        wcat = linea["categ"]

                    wneto = linea["neta"]  # comun para todos
                    wexis = linea["exi"]
                    wcompra = linea["com"]
                    wsubcon = linea["sub"]
                    wfabri = linea["fab"]

                    if wpar is None or not wpar:
                        wpar = 0

                    sql = (
                        "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                      coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini\
                      from sale_mrp_datos   where product_id=%s limit 1 "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(sql, (wpro,))
                    self.env.invalidate_all()
                    resul = self.env.cr.dictfetchall()
                    wep = wcp = wvp = wmp = wcon_ini = 0
                    for s in resul:
                        wep = float(s["ep"])  # existencias
                        wcp = float(s["cp"])  # compras
                        float(s["sp"])  # subcon
                        float(s["fp"])  # o.fabricacion
                        wvp = float(s["vp"])  # ventas
                        wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                    sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                    self.env.flush_all()
                    self.env.cr.execute(sql, (self.padre,))
                    self.env.invalidate_all()
                    resu = self.env.cr.dictfetchall()
                    for s in resu:
                        wmp = float(s["suma1"])

                    wcan_exis = wep
                    wcan_ocs = wcp
                    wcan_ovs = wvp
                    wcan_mps = wmp
                    wcan_neto_ovta = wep - wvp
                    wcan_neto_mps = wep - wmp
                    wpte_compra = wep + wcp - wvp
                    wnet_ex = wc1 - wexis
                    if wnet_ex < 0:
                        wnet_ex = 0

                    sql_i = (
                        "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, partner_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, fecha_confirmada, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos   ) \
                    VALUES ('ventas',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s ) "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(
                        sql_i,
                        (
                            r.order_id.name,
                            wniv,
                            wpar,
                            wdef,
                            wpro,
                            r.order_id.partner_id.id,
                            wc1,
                            wc2,
                            w_ano,
                            w_sem,
                            wcat,
                            wneto,
                            wexis,
                            wcompra,
                            wsubcon,
                            wfabri,
                            w_fecha_confirmada,
                            wtip,
                            self.padre,
                            wcan_exis,
                            wcan_ocs,
                            wcan_ovs,
                            wcan_mps,
                            wcan_neto_ovta,
                            wcan_neto_mps,
                            wpte_compra,
                            wnet_ex,
                            wcon_ini,
                            0,
                        ),
                    )
                    self.env.invalidate_all()
            else:
                wniv = 0
                wdef = r.product_id.default_code
                wpar = r.product_id.id
                wpro = r.product_id.id
                wc1 = r.product_uom_qty - r.qty_delivered
                wc2 = 1
                wtip = r.product_id.tipo_comp_fab
                wcat = r.product_id.categ_id.id

                datos = self.resta_datos(
                    r.product_id.id, (r.product_uom_qty - r.qty_delivered)
                )

                wneto = datos[0]
                wexis = datos[1]
                wcompra = datos[2]
                wsubcon = datos[3]
                wfabri = datos[4]

                if wpar is None or not wpar:
                    wpar = 0

                sql = (
                    "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                      coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini \
                      from sale_mrp_datos   where product_id=%s limit 1 "
                )
                self.env.flush_all()
                self.env.cr.execute(sql, (wpro,))
                self.env.invalidate_all()
                resul = self.env.cr.dictfetchall()
                wep = wcp = wvp = wmp = wcon_ini = 0
                for s in resul:
                    wep = float(s["ep"])  # existencias
                    wcp = float(s["cp"])  # compras
                    float(s["sp"])  # subcon
                    float(s["fp"])  # o.fabricacion
                    wvp = float(s["vp"])  # ventas
                    wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                self.env.flush_all()
                self.env.cr.execute(sql, (self.padre,))
                self.env.invalidate_all()
                resu = self.env.cr.dictfetchall()
                for s in resu:
                    wmp = float(s["suma1"])

                wcan_exis = wep
                wcan_ocs = wcp
                wcan_ovs = wvp
                wcan_mps = wmp
                wcan_neto_ovta = wep - wvp
                wcan_neto_mps = wep - wmp
                wpte_compra = wep + wcp - wvp
                wnet_ex = wc1 - wexis
                if wnet_ex < 0:
                    wnet_ex = 0

                sql_i = (
                    "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, partner_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, fecha_confirmada, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos  ) \
                    VALUES ('ventas',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s ) "
                )
                self.env.flush_all()
                self.env.cr.execute(
                    sql_i,
                    (
                        r.order_id.name,
                        wniv,
                        wpar,
                        wdef,
                        wpro,
                        r.order_id.partner_id.id,
                        wc1,
                        wc2,
                        w_ano,
                        w_sem,
                        wcat,
                        wneto,
                        wexis,
                        wcompra,
                        wsubcon,
                        wfabri,
                        w_fecha_confirmada,
                        wtip,
                        self.padre,
                        wcan_exis,
                        wcan_ocs,
                        wcan_ovs,
                        wcan_mps,
                        wcan_neto_ovta,
                        wcan_neto_mps,
                        wpte_compra,
                        wnet_ex,
                        wcon_ini,
                        0,
                    ),
                )
                self.env.invalidate_all()

        return True

    def generar_mps(self):
        hoy = datetime.now()
        wano_hoy = int(hoy.strftime("%Y"))
        #       wsem_hoy=int(hoy.strftime("%W") ) + 1
        wsem_hoy = hoy.isocalendar()[1]

        sale_obj = self.env["sale.mps"]

        cond = [("id", ">=", 0), ("cantidad_mps", ">", 0)]
        refer = sale_obj.search(cond).sorted(key=lambda x: x.fecha_mps)

        for r in refer:
            # LEER las ventas multinivel de un producto
            #           sql_v="select coalesce( sum(necesidad), 0) cant from sale_mrp where ano=%s and semana=%s and product_id=%s" %(r.ano, r.semana, r.product_id.id )

            w_semana = (
                r.semana if r.semana >= wsem_hoy else wsem_hoy
            )  # semana actual o superior si no pongo la actual.

            sql_v = "select coalesce( sum(cantidad), 0) cant from sale_mrp where ano=%s and semana=%s and product_id=%s"
            self.env.flush_all()
            self.env.cr.execute(sql_v, (r.ano, w_semana, r.product_id.id))
            self.env.invalidate_all()
            res_v = self.env.cr.dictfetchall()
            wvta = 0
            for v in res_v:
                wvta = float(v["cant"])  # necesidad

            if (
                not r.netea_mps
            ):  # Si no tengo marcado netear MPS no contemplo las ventas.
                wvta = 0

            val = {"cantidad_mps": r.cantidad - wvta, "cantidad_ventas": wvta}
            r.write(val)  # grabo en mps la cantidad de ventas de ese periodo

            if wvta:
                sql_v = (
                    "select origen, coalesce(cantidad, 0) cant from sale_mrp where ano=%s and\
               semana=%s and product_id=%s order by origen"
                )
                self.env.flush_all()
                self.env.cr.execute(sql_v, (r.ano, w_semana, r.product_id.id))
                self.env.invalidate_all()
                res_v = self.env.cr.dictfetchall()
                for v in res_v:
                    wvta = float(v["cant"])  # necesidad
                    wori = v["origen"]

                    sql_i = "INSERT into sale_mps_lineas (mps_id, origen, ventas )\
                   VALUES (%s, %s, %s ) "
                    self.env.flush_all()
                    self.env.cr.execute(sql_i, (r.id, wori, wvta))
                    self.env.invalidate_all()

            if r.cantidad_mps <= 0:
                continue

            self.posicion = 0
            self.ov_name = "MPS" + str(r.id)
            self.cant_padre = r.cantidad_mps
            self.padre = r.product_id.id

            w_fec0 = r.fecha_mps
            w_fecha_confirmada = w_fec0
            w_fec1 = fields.Datetime.from_string(w_fec0)
            int(w_fec1.strftime("%m"))
            w_ano = int(w_fec1.strftime("%Y"))
            #          w_sem = int(w_fec1.strftime("%W") ) + 1
            w_sem = w_fec1.isocalendar()[1]
            if w_ano < wano_hoy:
                w_ano = wano_hoy
                w_sem = wsem_hoy
            if w_ano == wano_hoy and w_sem < wsem_hoy:
                w_sem = wsem_hoy
            self.wano = w_ano
            self.wsemana = w_sem

            hijos = self.get_hijos(r.product_id.bom_ids.bom_line_ids)
            sw = 0

            for linea in hijos:
                if sw == 0:  # el primero [0] es el padre
                    sw = 1
                    wniv = 0
                    wdef = r.product_id.default_code
                    #               wnam =linea['name']
                    wpar = r.product_id.id
                    wpro = r.product_id.id
                    wc1 = r.cantidad_mps
                    wc2 = 1
                    wtip = r.product_id.tipo_comp_fab
                    wcat = r.product_id.categ_id.id
                else:
                    wniv = linea["nivel"]
                    wdef = linea["default_code"]
                    #               wnam =linea['name']
                    wpar = linea["parent_id"]
                    wpro = linea["product_id"]
                    wc1 = linea["necesa"]
                    wc2 = linea["cantidad_ldm"]
                    wtip = linea["tipo"]
                    wcat = linea["categ"]

                wneto = linea["neta"]  # comun para todos
                wexis = linea["exi"]
                wcompra = linea["com"]
                wsubcon = linea["sub"]
                wfabri = linea["fab"]

                if wpar is None or not wpar:
                    wpar = 0

                sql = (
                    "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                      coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini \
                      from sale_mrp_datos   where product_id=%s limit 1 "
                )
                self.env.flush_all()
                self.env.cr.execute(sql, (wpro,))
                self.env.invalidate_all()
                resul = self.env.cr.dictfetchall()
                wep = wcp = wvp = wmp = wcon_ini = 0
                for s in resul:
                    wep = float(s["ep"])  # existencias
                    wcp = float(s["cp"])  # compras
                    float(s["sp"])  # subcon
                    float(s["fp"])  # o.fabricacion
                    wvp = float(s["vp"])  # ventas
                    wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                self.env.flush_all()
                self.env.cr.execute(sql, (self.padre,))
                self.env.invalidate_all()
                resu = self.env.cr.dictfetchall()
                for s in resu:
                    wmp = float(s["suma1"])

                wcan_exis = wep
                wcan_ocs = wcp
                wcan_ovs = wvp
                wcan_mps = wmp
                wcan_neto_ovta = wep - wvp
                wcan_neto_mps = wep - wmp
                wpte_compra = wep + wcp - wvp
                wnet_ex = wc1 - wexis
                if wnet_ex < 0:
                    wnet_ex = 0

                sql_i = (
                    "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, fecha_confirmada, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos   ) \
                    VALUES ('mps',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s ) "
                )
                self.env.flush_all()
                self.env.cr.execute(
                    sql_i,
                    (
                        self.ov_name,
                        wniv,
                        wpar,
                        wdef,
                        wpro,
                        wc1,
                        wc2,
                        w_ano,
                        w_sem,
                        wcat,
                        wneto,
                        wexis,
                        wcompra,
                        wsubcon,
                        wfabri,
                        w_fecha_confirmada,
                        wtip,
                        self.padre,
                        wcan_exis,
                        wcan_ocs,
                        wcan_ovs,
                        wcan_mps,
                        wcan_neto_ovta,
                        wcan_neto_mps,
                        wpte_compra,
                        wnet_ex,
                        wcon_ini,
                        0,
                    ),
                )
                self.env.invalidate_all()

        return True

    def generar_s_seguridad(self):
        hoy = datetime.now()
        wano_hoy = int(hoy.strftime("%Y"))
        #       wsem_hoy=int(hoy.strftime("%W") ) + 1
        wsem_hoy = hoy.isocalendar()[1]

        sale_obj = self.env["sale.mrp.datos"]

        #       cond = [('order_id.state','=','sale'), ('product_tmpl_id.categ_id.type','!=','service' ), ('order_id.name','in',('OV190899','OV190167') ) ]
        cond = [("stock_seguridad", ">", "0")]

        refer = sale_obj.search(cond)
        for r in refer:
            # LEER la multinivel de un producto
            self.posicion = 0
            #           self.ov_name = "SS"+str(veces)
            self.ov_name = "SS" + str(r.id)
            self.cant_padre = r.stock_seguridad
            self.padre = r.product_id.id

            w_ano = wano_hoy
            w_sem = wsem_hoy
            self.wano = w_ano
            self.wsemana = w_sem

            hijos = self.get_hijos(r.product_id.bom_ids.bom_line_ids)
            sw = 0
            if hijos:
                for linea in hijos:
                    if sw == 0:  # el primero [0] es el padre
                        sw = 1
                        wniv = 0
                        wdef = r.product_id.default_code
                        #                     wnam =linea['name']
                        wpar = r.product_id.id
                        wpro = r.product_id.id
                        wc1 = r.stock_seguridad
                        wc2 = 1
                        wtip = r.product_id.tipo_comp_fab
                        wcat = r.product_id.categ_id.id
                    else:
                        wniv = linea["nivel"]
                        wdef = linea["default_code"]
                        #                     wnam =linea['name']
                        wpar = linea["parent_id"]
                        wpro = linea["product_id"]
                        wc1 = linea["necesa"]
                        wc2 = linea["cantidad_ldm"]
                        wtip = linea["tipo"]
                        wcat = linea["categ"]

                    wneto = linea["neta"]  # comun para todos
                    wexis = linea["exi"]
                    wcompra = linea["com"]
                    wsubcon = linea["sub"]
                    wfabri = linea["fab"]

                    if wpar is None or not wpar:
                        wpar = 0

                    sql = (
                        "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                      coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini\
                      from sale_mrp_datos   where product_id=%s limit 1 "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(sql, (wpro,))
                    self.env.invalidate_all()
                    resul = self.env.cr.dictfetchall()
                    wep = wcp = wvp = wmp = wcon_ini = 0
                    for s in resul:
                        wep = float(s["ep"])  # existencias
                        wcp = float(s["cp"])  # compras
                        float(s["sp"])  # subcon
                        float(s["fp"])  # o.fabricacion
                        wvp = float(s["vp"])  # ventas
                        wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                    sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                    self.env.flush_all()
                    self.env.cr.execute(sql, (self.padre,))
                    self.env.invalidate_all()
                    resu = self.env.cr.dictfetchall()
                    for s in resu:
                        wmp = float(s["suma1"])

                    wcan_exis = wep
                    wcan_ocs = wcp
                    wcan_ovs = wvp
                    wcan_mps = wmp
                    wcan_neto_ovta = wep - wvp
                    wcan_neto_mps = wep - wmp
                    wpte_compra = wep + wcp - wvp
                    wnet_ex = wc1 - wexis
                    if wnet_ex < 0:
                        wnet_ex = 0

                    sql_i = (
                        "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos   ) \
                    VALUES ('sseguridad',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s ) "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(
                        sql_i,
                        (
                            self.ov_name,
                            wniv,
                            wpar,
                            wdef,
                            wpro,
                            wc1,
                            wc2,
                            w_ano,
                            w_sem,
                            wcat,
                            wneto,
                            wexis,
                            wcompra,
                            wsubcon,
                            wfabri,
                            wtip,
                            self.padre,
                            wcan_exis,
                            wcan_ocs,
                            wcan_ovs,
                            wcan_mps,
                            wcan_neto_ovta,
                            wcan_neto_mps,
                            wpte_compra,
                            wnet_ex,
                            wcon_ini,
                            0,
                        ),
                    )
                    self.env.invalidate_all()

            else:
                wniv = 0
                wdef = r.product_id.default_code
                #              wnam =linea['name']
                wpar = r.product_id.id
                wpro = r.product_id.id
                wtip = r.product_id.tipo_comp_fab
                wcat = r.product_id.categ_id.id

                wc1 = r.stock_seguridad
                wc2 = 1
                wexis = 0
                wcompra = 0
                wsubcon = 0
                wfabri = 0

                wresto = (
                    r.stock_inicial
                    + r.compras_ptes
                    + r.subcon_ptes
                    + r.fabrica_ptes
                    - r.sin_des
                    - r.com_des
                    - r.sub_des
                    - r.fab_des
                )
                wneto = 0
                if wresto < r.stock_seguridad:
                    wneto = r.stock_seguridad - wresto

                if wpar is None or not wpar:
                    wpar = 0

                w_ano = wano_hoy
                w_sem = wsem_hoy

                sql = (
                    "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                    coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini \
                    from sale_mrp_datos   where product_id=%s limit 1 "
                )
                self.env.flush_all()
                self.env.cr.execute(sql, (wpro,))
                self.env.invalidate_all()
                resul = self.env.cr.dictfetchall()
                wep = wcp = wvp = wmp = wcon_ini = 0
                for s in resul:
                    wep = float(s["ep"])  # existencias
                    wcp = float(s["cp"])  # compras
                    float(s["sp"])  # subcon
                    float(s["fp"])  # o.fabricacion
                    wvp = float(s["vp"])  # ventas
                    wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                self.env.flush_all()
                self.env.cr.execute(sql, (self.padre,))
                self.env.invalidate_all()
                resu = self.env.cr.dictfetchall()
                for s in resu:
                    wmp = float(s["suma1"])

                wcan_exis = wep
                wcan_ocs = wcp
                wcan_ovs = wvp
                wcan_mps = wmp
                wcan_neto_ovta = wep - wvp
                wcan_neto_mps = wep - wmp
                wpte_compra = wep + wcp - wvp
                wnet_ex = wc1 - wexis
                if wnet_ex < 0:
                    wnet_ex = 0

                sql_i = (
                    "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos   ) \
                    VALUES ('sseguridad',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s ) "
                )
                self.env.flush_all()
                self.env.cr.execute(
                    sql_i,
                    (
                        self.ov_name,
                        wniv,
                        wpar,
                        wdef,
                        wpro,
                        wc1,
                        wc2,
                        w_ano,
                        w_sem,
                        wcat,
                        wneto,
                        wexis,
                        wcompra,
                        wsubcon,
                        wfabri,
                        wtip,
                        self.padre,
                        wcan_exis,
                        wcan_ocs,
                        wcan_ovs,
                        wcan_mps,
                        wcan_neto_ovta,
                        wcan_neto_mps,
                        wpte_compra,
                        wnet_ex,
                        wcon_ini,
                        0,
                    ),
                )
                self.env.invalidate_all()

                self.resta_consumo(wpro, wc1, 0)  # resta el stock de seguridad

        return True

    def generar_consumos(self):
        hoy = datetime.now()
        wano_hoy = int(hoy.strftime("%Y"))
        #       wsem_hoy=int(hoy.strftime("%W") ) + 1
        wsem_hoy = hoy.isocalendar()[1]

        sale_obj = self.env["sale.mrp.datos"]

        #       cond = [('order_id.state','=','sale'), ('product_tmpl_id.categ_id.type','!=','service' ), ('order_id.name','in',('OV190899','OV190167') ) ]
        cond = [("consumos_of", ">", "0")]

        refer = sale_obj.search(
            cond,
        ).filtered(lambda r: r.consumos_of > r.con_des)
        for r in refer:
            # LEER la multinivel de un producto
            self.posicion = 0
            self.ov_name = "CONS" + str(r.id)
            self.cant_padre = r.consumos_of - r.con_des
            self.padre = r.product_id.id

            w_ano = wano_hoy
            w_sem = wsem_hoy
            self.wano = w_ano
            self.wsemana = w_sem

            hijos = self.get_hijos(r.product_id.bom_ids.bom_line_ids)
            sw = 0
            if hijos:
                for linea in hijos:
                    if sw == 0:  # el primero [0] es el padre
                        sw = 1
                        wniv = 0
                        wdef = r.product_id.default_code
                        #                     wnam =linea['name']
                        wpar = r.product_id.id
                        wpro = r.product_id.id
                        wc1 = r.consumos_of - r.con_des
                        wc2 = 1
                        wtip = r.product_id.tipo_comp_fab
                        wcat = r.product_id.categ_id.id
                    else:
                        wniv = linea["nivel"]
                        wdef = linea["default_code"]
                        #                     wnam =linea['name']
                        wpar = linea["parent_id"]
                        wpro = linea["product_id"]
                        wc1 = linea["necesa"]
                        wc2 = linea["cantidad_ldm"]
                        wtip = linea["tipo"]
                        wcat = linea["categ"]

                    wneto = linea["neta"]  # comun para todos
                    wexis = linea["exi"]
                    wcompra = linea["com"]
                    wsubcon = linea["sub"]
                    wfabri = linea["fab"]

                    if wpar is None or not wpar:
                        wpar = 0

                    w_ano = wano_hoy
                    w_sem = wsem_hoy

                    sql = (
                        "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                      coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini \
                      from sale_mrp_datos   where product_id=%s limit 1 "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(sql, (wpro,))
                    self.env.invalidate_all()
                    resul = self.env.cr.dictfetchall()
                    wep = wcp = wvp = wmp = wcon_ini = 0
                    for s in resul:
                        wep = float(s["ep"])  # existencias
                        wcp = float(s["cp"])  # compras
                        float(s["sp"])  # subcon
                        float(s["fp"])  # o.fabricacion
                        wvp = float(s["vp"])  # ventas
                        wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                    sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                    self.env.flush_all()
                    self.env.cr.execute(sql, (self.padre,))
                    self.env.invalidate_all()
                    resu = self.env.cr.dictfetchall()
                    for s in resu:
                        wmp = float(s["suma1"])

                    wcan_exis = wep
                    wcan_ocs = wcp
                    wcan_ovs = wvp
                    wcan_mps = wmp
                    wcan_neto_ovta = wep - wvp
                    wcan_neto_mps = wep - wmp
                    wpte_compra = wep + wcp - wvp
                    wnet_ex = wc1 - wexis
                    if wnet_ex < 0:
                        wnet_ex = 0

                    sql_i = (
                        "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos   ) \
                    VALUES ('consumos',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s ) "
                    )
                    self.env.flush_all()
                    self.env.cr.execute(
                        sql_i,
                        (
                            self.ov_name,
                            wniv,
                            wpar,
                            wdef,
                            wpro,
                            wc1,
                            wc2,
                            w_ano,
                            w_sem,
                            wcat,
                            wneto,
                            wexis,
                            wcompra,
                            wsubcon,
                            wfabri,
                            wtip,
                            self.padre,
                            wcan_exis,
                            wcan_ocs,
                            wcan_ovs,
                            wcan_mps,
                            wcan_neto_ovta,
                            wcan_neto_mps,
                            wpte_compra,
                            wnet_ex,
                            wcon_ini,
                            0,
                        ),
                    )
                    self.env.invalidate_all()

            else:
                wniv = 0
                wdef = r.product_id.default_code
                #              wnam =linea['name']
                wpar = r.product_id.id
                wpro = r.product_id.id
                wtip = r.product_id.tipo_comp_fab
                wcat = r.product_id.categ_id.id

                wc1 = r.consumos_of - r.con_des
                wc2 = 1
                wexis = 0
                wcompra = 0
                wsubcon = 0
                wfabri = 0

                wresto = (
                    r.stock_inicial
                    + r.compras_ptes
                    + r.subcon_ptes
                    + r.fabrica_ptes
                    - r.sin_des
                    - r.com_des
                    - r.sub_des
                    - r.fab_des
                )
                wneto = 0
                if wresto < (r.consumos_of - r.con_des):
                    wneto = (r.consumos_of - r.con_des) - wresto

                #              if wneto>=0:   # si no necesito, sigo con otra.
                #                 continue

                if wpar is None or not wpar:
                    wpar = 0

                w_ano = wano_hoy
                w_sem = wsem_hoy

                sql = (
                    "select id, coalesce(compras_ptes, 0) cp, coalesce(subcon_ptes, 0) sp, coalesce(fabrica_ptes, 0) fp, coalesce(stock_inicial, 0) ep,\
                      coalesce(ventas_ptes, 0) vp, coalesce(mps, 0) mp, coalesce(consumo_ini_des, 0) con_ini \
                      from sale_mrp_datos   where product_id=%s limit 1 "
                )
                self.env.flush_all()
                self.env.cr.execute(sql, (wpro,))
                self.env.invalidate_all()
                resul = self.env.cr.dictfetchall()
                wep = wcp = wvp = wmp = wcon_ini = 0
                for s in resul:
                    wep = float(s["ep"])  # existencias
                    wcp = float(s["cp"])  # compras
                    float(s["sp"])  # subcon
                    float(s["fp"])  # o.fabricacion
                    wvp = float(s["vp"])  # ventas
                    wcon_ini = float(s["con_ini"])  # consumo_inicial_descontado

                sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                        from sale_mps   \
                        where product_id =%s "
                self.env.flush_all()
                self.env.cr.execute(sql, (self.padre,))
                self.env.invalidate_all()
                resu = self.env.cr.dictfetchall()
                for s in resu:
                    wmp = float(s["suma1"])

                wcan_exis = wep
                wcan_ocs = wcp
                wcan_ovs = wvp
                wcan_mps = wmp
                wcan_neto_ovta = wep - wvp
                wcan_neto_mps = wep - wmp
                wpte_compra = wep + wcp - wvp
                wnet_ex = wc1 - wexis
                if wnet_ex < 0:
                    wnet_ex = 0

                sql_i = (
                    "INSERT into sale_mrp (tipo, origen, nivel, parent_id, default_code, product_id, cantidad, cantidad_ldm, \
                    ano, semana, categ_id, necesidad, cantidad_st, cantidad_oc, cantidad_su, cantidad_of, tipo_producto, product_id_ov,\
                    can_exis, can_ocs, can_ovs, can_mps, can_neto_ovta, can_neto_mps, pte_compra, neto_ex, consumo_ini_des, can_tot_hijos   ) \
                    VALUES ('consumos',%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, \
                      %s,  %s,  %s,  %s,  %s,  %s,  %s,  %s, %s, %s )  "
                )

                self.env.flush_all()
                self.env.cr.execute(
                    sql_i,
                    (
                        self.ov_name,
                        wniv,
                        wpar,
                        wdef,
                        wpro,
                        wc1,
                        wc2,
                        w_ano,
                        w_sem,
                        wcat,
                        wneto,
                        wexis,
                        wcompra,
                        wsubcon,
                        wfabri,
                        wtip,
                        self.padre,
                        wcan_exis,
                        wcan_ocs,
                        wcan_ovs,
                        wcan_mps,
                        wcan_neto_ovta,
                        wcan_neto_mps,
                        wpte_compra,
                        wnet_ex,
                        wcon_ini,
                        0,
                    ),
                )
                self.env.invalidate_all()

        return True

    def crear_temporal(self):  # noqa: C901
        self.env.flush_all()
        self._cr.execute("DELETE FROM sale_mrp_datos")
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_mrp_datos_id_seq RESTART with 1")
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("DELETE FROM sale_mrp_datos_lineas")
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_mrp_datos_lineas_id_seq RESTART with 1")
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("DELETE FROM sale_temporal")
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_temporal_id_seq RESTART with 1")
        self.env.invalidate_all()

        hoy = datetime.now()
        wano_hoy = int(hoy.strftime("%Y"))
        #       wsem_hoy=int(hoy.strftime("%W") )
        wsem_hoy = hoy.isocalendar()[1]

        estados = ["done", "cancel"]
        ubicacion = self.env["stock.location"]
        w_compras = self.env.ref("stock.stock_location_suppliers").id  # location_id 8
        w_subcon = 1742
        w_ventas = self.env.ref(
            "stock.stock_location_customers"
        ).id  # location_dest_id  9

        w_fabrica_consumo = ubicacion.search(
            [("usage", "=", "production")], limit=1
        ).id  # location_dest_id  7  CONSUMO  y sera cant= product_uom_qty - quantity
        w_fabrica_of = ubicacion.search(
            [("usage", "=", "production")], limit=1
        ).id  # location_id  7 ORDEN FABRICA

        #  VENTAS Saco las ventas pendientes de entrega
        sql = "select product_id, sum(product_uom_qty) suma1   \
              from stock_move   \
              where location_dest_id=%s   \
              and state not in %s   \
              group by product_id   \
              "
        # AND product_id=24930 \
        self.env.flush_all()
        self.env.cr.execute(sql, (w_ventas, tuple(estados)))
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            w_cant = float(r["suma1"])
            # wa=r['ano']
            # ws=r['semana']
            wa = wano_hoy
            ws = wsem_hoy
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy

            sql = "INSERT INTO sale_temporal (product_id,ano,semana,ventas_ptes) VALUES (%s,%s,%s,%s ) "
            self.env.flush_all()
            self._cr.execute(sql, (r["product_id"], wa, ws, w_cant))
            self.env.invalidate_all()

        #  COMPRAS  Saco las compras pendientes desde stock_move
        sql = "select product_id, sum(product_uom_qty) suma1   \
              from stock_move   \
              where location_id=%s   \
              and state not in %s   \
              group by product_id   \
              "

        self.env.flush_all()
        self.env.cr.execute(sql, (w_compras, tuple(estados)))
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            w_cant = float(r["suma1"])
            # wa=r['ano']
            # ws=r['semana']
            wa = wano_hoy
            ws = wsem_hoy
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy

            sql = "INSERT INTO sale_temporal (product_id,ano,semana,compras_ptes) VALUES (%s,%s,%s,%s ) "
            self.env.flush_all()
            self._cr.execute(sql, (r["product_id"], wa, ws, w_cant))
            self.env.invalidate_all()

        #  SUBCONT  Saco las compras pendientes desde stock_move
        sql = "select product_id, sum(product_uom_qty) suma1   \
              from stock_move   \
              where location_id= %s \
              and state not in %s   \
              group by product_id   \
              order by product_id  "

        self.env.flush_all()
        self.env.cr.execute(sql, (w_subcon, tuple(estados)))
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            w_cant = float(r["suma1"])
            # wa=r['ano']
            # ws=r['semana']
            wa = wano_hoy
            ws = wsem_hoy
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy

            sql = "INSERT INTO sale_temporal (product_id,ano,semana,subcon_ptes) VALUES (%s,%s,%s,%s ) "
            self.env.flush_all()
            self._cr.execute(sql, (r["product_id"], wa, ws, w_cant))
            self.env.invalidate_all()

        #  CONSUMOS en OF Saco las consumos pendientes en la O.Fab. desde stock_move
        sql = "select product_id ,  \
              sum(product_uom_qty) suma1,sum(quantity) suma2   \
              from stock_move   \
              where (location_dest_id=%s or location_dest_id=1742)  \
              and state not in %s   \
              group by product_id   \
              "

        self.env.flush_all()
        self.env.cr.execute(sql, (w_fabrica_consumo, tuple(estados)))
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            # wa=r['ano']
            # ws=r['semana']
            wa = wano_hoy
            ws = wsem_hoy
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy

            s1 = float(r["suma1"])
            s2 = r["suma2"]
            if s2 is None:
                s2 = 0
            w_cant = s1 - float(s2)

            sql = "INSERT INTO sale_temporal (product_id,ano,semana,consumos_of) VALUES (%s,%s,%s,%s ) "
            self.env.flush_all()
            self._cr.execute(sql, (r["product_id"], wa, ws, w_cant))
            self.env.invalidate_all()

        #  FABRICA  Saco las O.F. que estan pendientes de hacer desde stock_move
        sql = "select product_id,\
              sum(product_uom_qty) suma1  \
              from stock_move   \
              where location_id=%s   \
              and state not in %s   \
              group by product_id   \
              "

        self.env.flush_all()
        self.env.cr.execute(sql, (w_fabrica_of, tuple(estados)))
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            # wa=r['ano']
            # ws=r['semana']
            wa = wano_hoy
            ws = wsem_hoy
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy

            w_cant = float(r["suma1"])

            sql = "INSERT INTO sale_temporal (product_id,ano,semana,fabrica_ptes) VALUES (%s,%s,%s,%s ) "
            self.env.flush_all()
            self._cr.execute(sql, (r["product_id"], wa, ws, w_cant))
            self.env.invalidate_all()

        ###################################################################
        # ***  MPS *******************************
        sql = "select product_id,   \
                 coalesce( sum(cantidad_mps), 0) suma1   \
                 from sale_mps   \
                 group by product_id,ano,semana   \
                 "
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            # wa=r['ano']
            # ws=r['semana']
            wa = wano_hoy
            ws = wsem_hoy
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy

            w_cant = float(r["suma1"])

            sql = "INSERT INTO sale_temporal (product_id,ano,semana,mps) VALUES (%s,%s,%s,%s ) "
            self.env.flush_all()
            self._cr.execute(sql, (r["product_id"], wa, ws, w_cant))
            self.env.invalidate_all()

            # vals = {
            #'product_id':r['product_id'] ,
            #'ano' :wa,
            #'semana':ws,
            #'mps':w_cant
            # }
            # temporal_obj.create(vals)

        # Total DEL STOCK_INICIAL y Stock seguridad Pongo en la semana la minima y año tambien, el stock inicial, que es el stock actual real, lo saco de las referencias utilizadas en el mrp
        wa = wano_hoy
        ws = wsem_hoy

        sql2 = "select a.product_id prod, sum(a.quantity) cant from stock_quant a \
                   , stock_location b \
                    where \
                     a.location_id=b.id \
                     and b.usage='internal' and b.incluir_stock=true group by prod \
                 "
        self.env.flush_all()
        self.env.cr.execute(sql2)
        self.env.invalidate_all()
        res_sto = self.env.cr.dictfetchall()
        w_stock = 0
        for refer in res_sto:
            w_ref = refer["prod"]
            w_stock = refer["cant"]
            if not w_stock or w_stock is None:
                w_stock = 0

            sql2 = "select b.stock_seguridad ss \
                from product_product a, product_template b \
                where a.id=%s \
                  and b.id=a.product_tmpl_id \
             "
            self.env.flush_all()
            self.env.cr.execute(sql2, (w_ref,))
            self.env.invalidate_all()
            res_sto = self.env.cr.dictfetchall()
            w_ss = 0
            for refer in res_sto:
                w_ss = refer["ss"]
                if not w_ss or w_ss is None:
                    w_ss = 0

            sql = (
                "INSERT INTO sale_temporal (product_id,ano,semana,stock_inicial,stock_seguridad ) \
                 VALUES (%s,%s,%s,%s,%s ) "
            )
            self.env.flush_all()
            self._cr.execute(sql, (w_ref, wa, ws, w_stock, w_ss))
            self.env.invalidate_all()

        ######  crear datos finales ######  NO AGRUPO POR ANO, SEMANA    #########################################
        sql = "select product_id, \
              coalesce(sum(stock_inicial),0) si, \
              coalesce(sum(compras_ptes), 0) cp, \
              coalesce(sum(consumos_of), 0) cf, \
              coalesce(sum(fabrica_ptes), 0) fa, \
              coalesce(sum(stock_seguridad), 0) ss, \
              coalesce(sum(ventas_ptes), 0) ve, \
              coalesce(sum(mps), 0) mps, \
              coalesce(sum(subcon_ptes), 0) sub\
              from sale_temporal \
              group by product_id \
              order by product_id"

        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()

        sw = 0
        for r in res:
            w_si = float(r["si"])
            w_cp = float(r["cp"])
            w_cf = float(r["cf"])
            w_fa = float(r["fa"])
            w_ss = float(r["ss"])
            w_ve = float(r["ve"])
            w_mps = float(r["mps"])
            w_sub = float(r["sub"])

            w_pro = r["product_id"]

            sw += 1
            w_name = str(sw)
            sql = (
                "INSERT INTO sale_mrp_datos (name,product_id, stock_inicial, compras_ptes, consumos_of,  \
                   fabrica_ptes, stock_seguridad, ventas_ptes, mps, subcon_ptes, sin_des, com_des, sub_des, fab_des, con_des) \
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 0, 0, 0, 0, 0 ) "
            )

            self.env.flush_all()
            self._cr.execute(
                sql,
                (
                    w_name,
                    r["product_id"],
                    w_si,
                    w_cp,
                    w_cf,
                    w_fa,
                    w_ss,
                    w_ve,
                    w_mps,
                    w_sub,
                ),
            )
            self.env.invalidate_all()

        ### VEO quien tiene consumo, para asignarlo a Exist, OC, OF, subcont.
        sql = "select product_id, \
              coalesce(consumos_of, 0) cof\
              from sale_mrp_datos \
              where consumos_of>0\
             "
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()

        sw = 0
        for r in res:
            w_cof = float(r["cof"])

            w_pro = r["product_id"]

            self.ov_name = "Consumo inicial"

            hoy = datetime.now()
            wano_hoy = int(hoy.strftime("%Y"))
            #           wsem_hoy=int(hoy.strftime("%W") ) + 1
            wsem_hoy = hoy.isocalendar()[1]

            self.wano = wano_hoy
            self.wsemana = wsem_hoy

            self.resta_consumo(w_pro, w_cof, 1)

    def resta_consumo(self, w_prod_id, wnecesario, wtipo):
        # 1 -----------------------------------------------
        datos = []
        sql = (
            "select id, coalesce(compras_ptes - com_des, 0) cp, coalesce(subcon_ptes - sub_des, 0) sp, coalesce(fabrica_ptes - fab_des, 0) fp, coalesce(stock_inicial - sin_des, 0) ep\
        from sale_mrp_datos   where product_id=%s limit 1 "
        )
        self.env.flush_all()
        self.env.cr.execute(sql, (w_prod_id,))
        self.env.invalidate_all()
        resul = self.env.cr.dictfetchall()
        wid = wep = wcp = wsp = wfp = 0
        wepd = wcpd = wspd = wfpd = 0
        for r in resul:
            wid = r["id"]
            wep = float(r["ep"])  # existenciasbilbao
            wcp = float(r["cp"])  # compras
            wsp = float(r["sp"])  # subcon
            wfp = float(r["fp"])  # o.fabricacion
        wresto = wnecesario
        w_insertar = False
        if wep > 0 and wresto > 0:
            w_insertar = True
            if wep <= wresto:
                wepd = wep
                wresto -= wep
            else:
                wepd = wresto
                wresto = 0
        if wcp > 0 and wresto > 0:
            w_insertar = True
            if wcp <= wresto:
                wcpd = wcp
                wresto -= wcp
            else:
                wcpd = wresto
                wresto = 0
        if wsp > 0 and wresto > 0:
            w_insertar = True
            if wsp <= wresto:
                wspd = wsp
                wresto -= wsp
            else:
                wspd = wresto
                wresto = 0
        if wfp > 0 and wresto > 0:
            w_insertar = True
            if wfp <= wresto:
                wfpd = wfp
                wresto -= wfp  # pongo a wnecesario lo que tiene wnec_neta, para que lo pase como padre
            else:
                wfpd = wresto
                wresto = 0

        wnec_neta = float(wresto) if wresto else 0

        datos.append(wnec_neta)
        datos.append(wepd)
        datos.append(wcpd)
        datos.append(wspd)
        datos.append(wfpd)

        #  grabo lo descontado en la tabla de datos
        if (
            wid and w_insertar and wtipo == 1
        ):  # inserto si wtipo trae 1 que es cuando es consumo y no stock_seguridad
            sql_u = (
                "UPDATE sale_mrp_datos set consumo_ini_des=%s, sin_des = sin_des + %s, com_des = com_des + %s, sub_des = sub_des + %s,\
            fab_des = fab_des + %s, con_des = con_des + %s where id = %s"
            )
            self.env.flush_all()
            self.env.cr.execute(
                sql_u, (wepd, wepd, wcpd, wspd, wfpd, wnecesario - wresto, wid)
            )
            self.env.invalidate_all()
        elif (
            wid and w_insertar and wtipo == 0
        ):  # inserto si wtipo trae 1 que es cuando es consumo y no stock_seguridad
            sql_u = (
                "UPDATE sale_mrp_datos set sin_des = sin_des + %s, com_des = com_des + %s, sub_des = sub_des + %s,\
            fab_des = fab_des + %s  where id = %s"
            )
            self.env.flush_all()
            self.env.cr.execute(sql_u, (wepd, wcpd, wspd, wfpd, wid))
            self.env.invalidate_all()
        #
        # inserto la partida descontada
        if wid and w_insertar:
            sql_i = (
                "INSERT into sale_mrp_datos_lineas (mrp_id, origen, exist, compras, subcon, fabrica, ano, semana )\
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s ) "
            )
            self.env.flush_all()
            self.env.cr.execute(
                sql_i,
                (wid, self.ov_name, wepd, wcpd, wspd, wfpd, self.wano, self.wsemana),
            )
            self.env.invalidate_all()
        # 2 -----------------------------------------------
        return datos

    def calcular_total_hijos(self):
        sql = (
            "select a.tipo modulo, a.product_id pid, coalesce( sum(a.cantidad), 0) qv, coalesce( sum(a.can_mps), 0) qm, \
            coalesce( sum(a.necesidad), 0) qn \
            from sale_mrp a,  product_product b, product_template c, product_category d \
            where b.id=a.product_id and c.id=b.product_tmpl_id and d.id= c.categ_id \
            and d.parent_id in (2,7) and a.nivel>0 \
            group by modulo, pid "
        )

        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        resul = self.env.cr.dictfetchall()
        for r in resul:
            wpid = r["pid"]
            wqv = float(r["qv"])
            wnec = r["qn"]
            wmod = r["modulo"]

            wqq = wqv
            if wmod == "ventas":
                wqq = wqv
            elif wmod == "mps":
                #              wqq=wmps
                wqq = wqv
            else:
                wqq = wnec

            sql_9 = "UPDATE sale_mrp set can_tot_hijos = can_tot_hijos + %s \
                        where product_id=%s and tipo=%s "
            self.env.flush_all()
            self.env.cr.execute(sql_9, (wqq, wpid, wmod))
            self.env.invalidate_all()
