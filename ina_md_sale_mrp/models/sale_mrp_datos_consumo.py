# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
# Lineas largas del codigo v10 (SQL):
# ruff: noqa: E501
from datetime import datetime, timedelta  # noqa: F401

from odoo import _, api, fields, models  # noqa: F401
from odoo.exceptions import UserError, ValidationError  # noqa: F401


class SaleMrpDatosConsumo(models.Model):
    _name = "sale.mrp.datos.consumo"
    _description = "Sale Datos consumo MRP"

    product_id = fields.Many2one("product.product", "Producto")
    consumos_of = fields.Float(
        "Consumos Total Ptes",
        help="Consumos pendientes en las LdM de las Ordenes de Fabricacion o Subcontratacion que estan haciendose o estan por hacer",
        digits="Product Unit of Measure",
    )
    lineas_ids = fields.One2many(
        "sale.mrp.datos.consumo.lineas", "mrp_id", string="OFs donde se consume"
    )

    def generar_vista_consumos(self):
        self.env.flush_all()
        self._cr.execute("DELETE FROM sale_mrp_datos_consumo_lineas")  # borro la tabla
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute(
            "ALTER SEQUENCE sale_mrp_datos_consumo_lineas_id_seq RESTART with 1"
        )
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("DELETE FROM sale_mrp_datos_consumo")  # borro la tabla
        self.env.flush_all()
        self.env.invalidate_all()
        self._cr.execute("ALTER SEQUENCE sale_mrp_datos_consumo_id_seq RESTART with 1")
        self.env.invalidate_all()

        estados = ["done", "cancel"]
        ubicacion = self.env["stock.location"]
        w_fabrica_consumo = ubicacion.search(
            [("usage", "=", "production")], limit=1
        ).id  # location_dest_id  7  CONSUM#  CONSUMOS en OF Saco las consumos pendientes en la O.Fab. desde stock_move
        sql = "select product_id prod ,  \
              coalesce(sum(product_uom_qty), 0) suma1,\
              coalesce(sum(quantity), 0) suma2   \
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
            w_ref = r["prod"]
            s1 = float(r["suma1"])
            s2 = r["suma2"]
            if s2 is None:
                s2 = 0
            w_cant = s1 - float(s2)

            sql = "INSERT INTO sale_mrp_datos_consumo (product_id,consumos_of) VALUES (%s,%s ) RETURNING id "
            self.env.flush_all()
            self._cr.execute(sql, (w_ref, w_cant))
            self.env.invalidate_all()
            wid = self._cr.fetchone()[0]
            if wid:
                self.generar_consumos_lineas(wid, w_ref)

    def generar_consumos_lineas(self, wid, wref):
        hoy = datetime.now()
        wano_hoy = int(hoy.strftime("%Y"))
        wsem_hoy = hoy.isocalendar()[1]
        wmes_hoy = int(hoy.strftime("%m"))
        wa = wano_hoy
        ws = wsem_hoy
        wm = wmes_hoy

        estados = ["done", "cancel"]
        ubicacion = self.env["stock.location"]
        w_fabrica_consumo = ubicacion.search(
            [("usage", "=", "production")], limit=1
        ).id  # location_dest_id  7  CONSUM#  CONSUMOS en OF Saco las consumos pendientes en la O.Fab. desde stock_move

        sql = "select origin ori ,  \
              coalesce(product_uom_qty, 0) prev,\
              coalesce(quantity, 0 ) consu,  \
              extract(year  from date) ano, \
              extract(month from date) mes, \
              extract(week  from date) sem,  \
              raw_material_production_id pur_id \
              from stock_move   \
              where (location_dest_id=%s or location_dest_id=1742)  \
               and product_id=%s \
              and state not in %s   \
              "
        self.env.flush_all()
        self.env.cr.execute(sql, (w_fabrica_consumo, wref, tuple(estados)))
        self.env.invalidate_all()
        res = self.env.cr.dictfetchall()
        for r in res:
            w_ori = r["ori"]
            s1 = r["prev"]
            s2 = r["consu"]
            wa = r["ano"]
            wm = r["mes"]
            ws = r["sem"]
            w_purid = r["pur_id"]
            if wa < wano_hoy:
                wa = wano_hoy
                ws = wsem_hoy
                wm = wmes_hoy
            if wa == wano_hoy and ws < wsem_hoy:
                ws = wsem_hoy
                wm = wmes_hoy
            if wa == wano_hoy and wm < wmes_hoy:
                ws = wsem_hoy
                wm = wmes_hoy

            if s1 is None:
                s1 = 0
            if s2 is None:
                s2 = 0

            w_cant = s1 - s2

            w_prod_padre = -1

            if w_purid is None:
                w_purid = -1
            else:
                sql3 = "select product_id prod from mrp_production where id=%s "
                self.env.flush_all()
                self.env.cr.execute(sql3, (w_purid,))
                self.env.invalidate_all()
                res3 = self.env.cr.dictfetchall()
                for pp in res3:
                    w_prod_padre = pp["prod"]

            sql_i = (
                "INSERT INTO sale_mrp_datos_consumo_lineas (mrp_id, origen, cantidad, ano, semana, production_id, product_id )  \
              VALUES (%s, %s, %s, %s, %s, NULLIF(%s, -1 ), NULLIF(%s, -1)  ) \
              "
            )
            self.env.flush_all()
            self._cr.execute(sql_i, (wid, w_ori, w_cant, wa, ws, w_purid, w_prod_padre))
            self.env.invalidate_all()


class SaleMrpDatosConsumoLineas(models.Model):
    _name = "sale.mrp.datos.consumo.lineas"
    _description = "OFs donde se consume"

    mrp_id = fields.Many2one(
        "sale.mrp.datos.consumo", string="OFs donde se consume", ondelete="cascade"
    )
    origen = fields.Char()
    cantidad = fields.Float("Q. Prevista", digits="Product Unit of Measure")
    ano = fields.Integer(string="Año")
    semana = fields.Integer()
    production_id = fields.Many2one("mrp.production", "Ord. Produccion", readonly=True)
    product_id = fields.Many2one("product.product", "Producto Padre")
