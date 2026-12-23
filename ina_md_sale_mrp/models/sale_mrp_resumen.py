# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
# Lineas largas del codigo v10 (SQL):
# ruff: noqa: E501
from datetime import datetime, timedelta  # noqa: F401

from odoo import _, api, fields, models  # noqa: F401
from odoo.exceptions import UserError, ValidationError  # noqa: F401


class SaleMrpResumen(models.Model):
    _name = "sale.mrp.resumen"
    _description = "Sale Datos MRP resumen acumulado"

    product_id = fields.Many2one(
        "product.product",
        string="Producto",
    )
    ano = fields.Integer("Año")
    semana = fields.Integer("Sem")

    q_exis = fields.Float("Existencias", digits=(9, 2))
    q_ent = fields.Float("Entradas", digits=(9, 2))
    q_sal = fields.Float("Salidas", digits=(9, 2))
    q_mps = fields.Float("MPS Directo Neto", digits=(9, 2))
    q_uti = fields.Float("Cant. Utilizada", digits=(9, 2))
    q_ss = fields.Float("St.Seguridad", digits=(9, 2))
    q_nece = fields.Float("Necesidad", digits=(9, 2))

    q_por_ven = fields.Float(
        "Por ventas", digits=(9, 2), help="Necesidades en mod Ventas, padres incluidos"
    )
    q_por_mps = fields.Float(
        "Por Mps", digits=(9, 2), help="Necesidades en mod MPS, padres incluidos"
    )
    q_por_con = fields.Float(
        "Por Consumo",
        digits=(9, 2),
        help="Necesidades en mod Consumos, padres incluidos",
    )
    q_por_ss = fields.Float(
        "Por S_Seguridad",
        digits=(9, 2),
        help="Necesidades en mod Consumos, padres incluidos",
    )

    q_falta_com = fields.Float(
        "Faltas Compras",
        digits=(9, 2),
        help="por ventas+por mps+por cons+por sseg+salidas - exist (sin contar compras)",
    )

    def generar_mrp_resumen(self):
        hoy = datetime.now()
        int(hoy.strftime("%Y"))
        #       wsem_hoy=int(hoy.strftime("%W") )

        self.env.flush_all()
        self._cr.execute("DELETE FROM sale_mrp_resumen")  # borro la tabla
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_mrp_resumen_id_seq RESTART with 1")
        self.env.invalidate_all()

        #            where product_id in (3475,2249,21082) \
        sql = "select product_id prod, coalesce( sum(necesidad), 0) nece   \
             from sale_mrp \
             group by product_id \
             order by product_id "
        self.env.flush_all()
        self.env.cr.execute(sql)
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        sw = 0
        for r in res:
            sw += 1

            w_nec = w_exi = w_uti = w_ent = w_sal = w_ss = w_mps = 0

            w_por_ven = w_por_mps = w_por_con = w_por_ss = 0

            w_pro = r["prod"]
            w_nec = r["nece"]

            #   VARIOS DE Datos iniciales
            sql_1 = "select coalesce(stock_inicial,0)  exi, \
            coalesce( (compras_ptes + fabrica_ptes + subcon_ptes),0) ent, \
            coalesce( (ventas_ptes + consumos_of ),0) sal, \
            coalesce( (sin_des + com_des + sub_des + fab_des ),0 ) uti, \
            coalesce( (stock_seguridad), 0) ss\
             from sale_mrp_datos \
             where product_id=%s  limit 1 \
              "
            self.env.flush_all()
            self.env.cr.execute(sql_1, (w_pro,))
            self.env.invalidate_all()
            res1 = self.env.cr.dictfetchall()
            for s in res1:
                w_exi = s["exi"]
                w_uti = s["uti"]
                w_ent = s["ent"]
                w_sal = s["sal"]
                w_ss = s["ss"]

            # MPS calculo mps directo neto
            sql = "select coalesce( sum(cantidad_mps), 0) suma1   \
                from sale_mps   \
                where product_id =%s "
            self.env.flush_all()
            self.env.cr.execute(sql, (w_pro,))
            self.env.invalidate_all()
            resu = self.env.cr.dictfetchall()
            for s in resu:
                w_mps = float(s["suma1"])

            # POR modulo
            sql_1 = "select tipo,coalesce( sum(cantidad), 0) can from sale_mrp \
            where tipo in ('ventas','mps','consumos','sseguridad' ) \
            and product_id=%s \
            group by tipo \
            "
            self.env.flush_all()
            self.env.cr.execute(sql_1, (w_pro,))
            self.env.invalidate_all()
            res1 = self.env.cr.dictfetchall()
            for s in res1:
                w_tipo = s["tipo"]
                if w_tipo == "ventas":
                    w_por_ven = s["can"]
                elif w_tipo == "mps":
                    w_por_mps = s["can"]
                elif w_tipo == "consumos":
                    w_por_con = s["can"]
                elif w_tipo == "sseguridad":
                    w_por_ss = s["can"]

            w_falta = w_por_ven + w_por_mps + w_por_con + w_por_ss + w_sal - w_exi
            if w_falta < 0:
                w_falta = 0  # no tenemos falta

            sql_i = (
                "INSERT INTO sale_mrp_resumen(product_id, q_exis,q_ent,q_sal,q_mps,q_uti,q_ss,q_nece, q_por_ven,q_por_mps,q_por_con, q_por_ss, q_falta_com ) \
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s, %s,%s,%s,%s,%s ) \
            "
            )
            self.env.flush_all()
            self._cr.execute(
                sql_i,
                (
                    w_pro,
                    w_exi,
                    w_ent,
                    w_sal,
                    w_mps,
                    w_uti,
                    w_ss,
                    w_nec,
                    w_por_ven,
                    w_por_mps,
                    w_por_con,
                    w_por_ss,
                    w_falta,
                ),
            )
            self.env.invalidate_all()

        return True
