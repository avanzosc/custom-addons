# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
import csv

from odoo import fields, models


class WizImportSaleMps(models.TransientModel):
    _name = "wiz.import.sale.mps"
    _description = "Wiz Importar MPS"

    borrar = fields.Boolean("Borrar el MPS actual", default=False)

    def boton_crear_mps(self):
        if self.borrar:
            self.env.flush_all()
            self._cr.execute("DELETE FROM sale_mps_lineas")  # borro la tabla
            self.env.flush_all()
            self.env.invalidate_all()
            self._cr.execute("DELETE FROM sale_mps")  # borro la tabla
            self.env.flush_all()
            self.env.invalidate_all()
            self._cr.execute("ALTER SEQUENCE sale_mps_lineas_id_seq RESTART with 1")
            self.env.flush_all()
            self.env.invalidate_all()
            self._cr.execute("ALTER SEQUENCE sale_mps_id_seq RESTART with 1")
            self.env.invalidate_all()

        mps_obj = self.env["sale.mps"]  # seller_ids
        product_obj = self.env["product.product"]  # seller_ids

        #     ifile  = open('/home/jant/Descargas/importar_mps.csv', "rb")
        # py3: el csv se abre en modo texto (v10 "rb")
        ifile = open(
            "/media/in/comun/odoo/planificacion/importar_mps.csv",
            encoding="utf-8",
            newline="",
        )
        reader = csv.DictReader(ifile, delimiter=";")

        sw = 0
        for row in reader:
            sw += 1
            id_pro = row["referencia"]
            id_can = str(row["cantidad"])
            id_ano = row["ano"]
            id_sem = row["semana"]
            w_rep0 = row["repetir"]
            w_net0 = row["netear"]

            w_rep = w_net = False
            if w_rep0 == "1":
                w_rep = True
            if w_net0 == "1":
                w_net = True

            w_can0 = id_can.replace(",", ".").strip()
            w_cantidad = float(w_can0)

            condicion = [("default_code", "=", id_pro)]
            refe = product_obj.search(condicion, limit=1)
            if refe:
                val = {
                    "product_id": refe.id,
                    "ano": id_ano,
                    "semana": id_sem,
                    "cantidad": w_cantidad,
                    "repetir": w_rep,
                    "netea_mps": w_net,
                }
                mps_obj.create(val)
        ifile.close()


# ******************************************************************************************************************************
