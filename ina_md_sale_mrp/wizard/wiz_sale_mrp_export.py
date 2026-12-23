# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501, E741
import os
import shlex
import subprocess

# para excel
import xlsxwriter

from odoo import fields, models


class WizSaleMrpExport(models.TransientModel):
    _name = "wiz.sale.mrp.export"
    _description = "Exportar MRP / Ventas"

    calculo_general = fields.Boolean(default=True)

    def exporta_mrp(self):
        # @@@o@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@22
        destino = "/home/jant/bin/xls_informes/"

        # plantilla+="pVen-R.xlsx"
        fichero = "mrp_ventas.xlsx"  # cambiar nombre de salida
        destino += fichero

        # ******************* INICIO EXCEL *********************************

        libro = xlsxwriter.Workbook(destino)  # define el libro y hoja de excel
        hoja = libro.add_worksheet()
        # hoja.set_landscape()  #orientacion de la hoja HORIZONTAL

        # --- FORMATOS Utilizados para las celdas ------------------------------
        formato_libre = libro.add_format()
        formato_libre.set_font_size(10)
        formato_libre.set_align("left")
        formato_libre.set_border(1)

        formato_libre_centro = libro.add_format()
        formato_libre_centro.set_font_size(10)
        formato_libre_centro.set_align("center")
        formato_libre_centro.set_border(1)

        formato = libro.add_format()
        formato.set_border(1)
        formato.set_font_size(10)

        formato_numerico = libro.add_format()
        formato_numerico.set_num_format("#,##0.00")
        formato_numerico.set_border(1)
        formato_numerico.set_font_size(10)

        formato_entero = libro.add_format()
        formato_entero.set_num_format("#,##0")
        formato_entero.set_border(1)
        formato_entero.set_align("center")
        formato_entero.set_font_size(10)

        formato_fecha = libro.add_format()
        formato_fecha.set_num_format("yyyy-mm-dd")
        formato_fecha.set_border(1)
        formato_fecha.set_font_size(10)

        formato_bold = libro.add_format()
        formato_bold.set_border(1)
        formato_bold.set_bold()
        formato_bold.set_font_size(10)

        formato_bold_numerico = libro.add_format()
        formato_bold_numerico.set_num_format("#,##0.00")
        formato_bold_numerico.set_border(1)
        formato_bold_numerico.set_bold()
        formato_bold_numerico.set_font_size(10)

        formato_14 = libro.add_format()
        formato_14.set_bold()
        formato_14.set_font_size(14)

        formato_titulo = libro.add_format()
        formato_titulo.set_align("center")
        formato_titulo.set_align("vjustify")
        # formato_titulo.set_align('vcenter')
        formato_titulo.set_border(1)
        formato_titulo.set_font_size(10)
        formato_titulo.set_bold()
        formato_titulo.set_bg_color("#D0E7ED")

        formato_pie1 = libro.add_format()
        formato_pie1.set_align("justify")
        formato_pie1.set_align("vcenter")
        formato_pie1.set_border(1)
        formato_pie1.set_bold()
        formato_pie1.set_bg_color("#D4D9DB")

        formato_pie2 = libro.add_format()
        formato_pie2.set_align("right")
        formato_pie2.set_align("vcenter")
        formato_pie2.set_border(1)
        formato_pie2.set_bold()
        formato_pie2.set_font_size(10)
        formato_pie2.set_bg_color("#D4D9DB")

        formato_pie2_num = libro.add_format()
        formato_pie2_num.set_align("right")
        formato_pie2_num.set_align("vcenter")
        formato_pie2_num.set_border(1)
        formato_pie2_num.set_bold()
        formato_pie2_num.set_font_size(10)
        formato_pie2_num.set_num_format("#,##0.00")
        formato_pie2_num.set_bg_color("#E6E6E6")

        # --- CABECERA -----------------------------------------
        # ****************************--- ANCHOS DE COLUMNAS
        #
        hoja.set_column("A:A", 5)
        hoja.set_column("B:B", 7)
        hoja.set_column("C:C", 3)
        hoja.set_column("D:E", 10)
        hoja.set_column("F:H", 15)
        hoja.set_column("I:K", 8)
        hoja.set_column("L:L", 4)
        hoja.set_column("M:Z", 8)

        hoja.set_row(0, 25)  # set_row pone la altura de la fila

        hoja.write(0, 0, "Mod", formato_titulo)
        hoja.write(0, 1, "Origen", formato_titulo)
        hoja.write(0, 2, "Niv", formato_titulo)
        hoja.write(0, 3, "Referencia", formato_titulo)
        hoja.write(0, 4, "Producto", formato_titulo)
        hoja.write(0, 5, "Referencia Origen", formato_titulo)
        hoja.write(0, 6, "Producto Origen", formato_titulo)
        hoja.write(0, 7, "Cliente", formato_titulo)
        hoja.write(0, 8, "Categoria", formato_titulo)
        hoja.write(0, 9, "Tipo Producto", formato_titulo)
        hoja.write(0, 10, "Fecha Confirmada", formato_titulo)
        hoja.write(0, 11, "Sem", formato_titulo)
        hoja.write(0, 12, "Q en LDM", formato_titulo)
        hoja.write(0, 13, "Ex Tot Netas", formato_titulo)
        hoja.write(0, 14, "Total en OCs", formato_titulo)
        hoja.write(0, 15, "Total en OVs", formato_titulo)
        hoja.write(0, 16, "Total en MPS", formato_titulo)
        hoja.write(0, 17, "Q Tot Hijos", formato_titulo)
        hoja.write(0, 18, "Q Neto ovta", formato_titulo)
        hoja.write(0, 19, "Q Neto MPS", formato_titulo)
        hoja.write(0, 20, "Pte Compra", formato_titulo)
        hoja.write(0, 21, "Q. en OV", formato_titulo)
        hoja.write(0, 22, "Cons. Exi", formato_titulo)
        hoja.write(0, 23, "Cons. Ocs", formato_titulo)
        hoja.write(0, 24, "Cons. Sub", formato_titulo)
        hoja.write(0, 25, "Cons. Ofs", formato_titulo)
        hoja.write(0, 26, "Neto Exi", formato_titulo)
        hoja.write(0, 27, "Necesidad", formato_titulo)

        mrp_obj = self.env["sale.mrp"]
        cond = [("id", ">", 0)]
        mrp_ids = mrp_obj.search(cond)

        line = 0
        for d in mrp_ids:
            wref1 = d.default_code or ""

            wdes1 = d.product_id.name or ""

            wref2 = d.product_id_ov.default_code or ""

            wdes2 = d.product_id_ov.name or ""

            wpar1 = ""
            if d.partner_id:
                wpar1 = d.partner_id.name or ""

            line += 1

            if d.fecha_confirmada:
                w_fec_confi = d.fecha_confirmada.strftime(
                    "%d/%m/%Y"
                )  # v18: datetime, no texto
            else:
                w_fec_confi = ""

            hoja.write(line, 0, d.tipo, formato_libre)
            hoja.write(line, 1, d.origen, formato_libre)
            hoja.write(line, 2, str(d.nivel), formato_libre_centro)
            hoja.write(line, 3, wref1, formato_libre)
            hoja.write(line, 4, wdes1, formato_libre)
            hoja.write(line, 5, wref2, formato_libre)

            hoja.write(line, 6, wdes2, formato_libre)
            hoja.write(line, 7, wpar1, formato_libre)
            hoja.write(line, 8, d.categ_id.name, formato_libre)
            hoja.write(line, 9, d.tipo_producto, formato_libre)
            hoja.write(line, 10, w_fec_confi, formato_fecha)
            hoja.write(line, 11, str(d.semana), formato_libre_centro)

            hoja.write(line, 12, d.cantidad_ldm, formato_numerico)
            hoja.write(line, 13, d.can_exis, formato_numerico)
            hoja.write(line, 14, d.can_ocs, formato_numerico)
            hoja.write(line, 15, d.can_ovs, formato_numerico)
            hoja.write(line, 16, d.can_mps, formato_numerico)
            hoja.write(line, 17, d.can_tot_hijos, formato_numerico)
            hoja.write(line, 18, d.can_neto_ovta, formato_numerico)
            hoja.write(line, 19, d.can_neto_mps, formato_numerico)
            hoja.write(line, 20, d.pte_compra, formato_numerico)
            hoja.write(line, 21, d.cantidad, formato_numerico)
            hoja.write(line, 22, d.cantidad_st, formato_numerico)
            hoja.write(line, 23, d.cantidad_oc, formato_numerico)
            hoja.write(line, 24, d.cantidad_su, formato_numerico)
            hoja.write(line, 25, d.cantidad_of, formato_numerico)
            hoja.write(line, 26, d.neto_ex, formato_numerico)
            hoja.write(line, 27, d.necesidad, formato_numerico)

        libro.close()
        # ******************* PARA GUARDAR EN comun/odoo/informes *******

        destino2 = "/media/in/Comun/odoo/planificacion/"

        # veo si existe el dir en comun
        if not os.path.exists(destino2):
            os.mkdir(destino2)

        # Ejecuto el comando de copia
        comando = "cp " + (destino) + " " + destino2
        arg = shlex.split(comando)
        subprocess.call(arg)

        return True


# ******************************************************************************************************************************
