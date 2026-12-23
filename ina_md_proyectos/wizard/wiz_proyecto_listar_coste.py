# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import base64
import io
import os
import re

import pytz
from reportlab.lib.colors import black, lightgrey, red
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from odoo import _, api, fields, models
from odoo.exceptions import UserError

LOGO = "/opt/logos/Hoja_Inael.png"


class WizProyectoListarCoste(models.TransientModel):
    _name = "wiz.proyecto.listar.coste"
    _description = "Listar Coste Proyecto"

    tipo_coste = fields.Selection(
        [("primernivel", "primer nivel"), ("multinivel", "multinivel")],
        string="Tipo de coste",
        required=True,
        default="primernivel",
    )
    name = fields.Char("File Name", readonly=True)
    data = fields.Binary("File", readonly=True)
    state = fields.Selection([("choose", "choose"), ("get", "get")], default="choose")
    tiempos = fields.Boolean(
        "Calcular con tiempos reales",
        default=False,
        help="Si no se marca, se pondran tiempos estimados en el calculo real",
    )

    @api.model
    def _dirty_check(self):
        if len(self.env.context.get("active_ids") or []) > 1:
            raise UserError(_("Tienes que seleccionar solamente 1 proyecto "))

    @api.model
    def default_get(self, fields_list):
        # v10 hacia la comprobacion en fields_view_get
        self._dirty_check()
        return super().default_get(fields_list)

    def _puntuacion(self, cadena):
        reemplazo = {",": ".", ".": ","}
        nuevo = re.compile("({})".format("|".join(map(re.escape, reemplazo.keys()))))
        return nuevo.sub(
            lambda x: str(reemplazo[x.string[x.start() : x.end()]]), cadena
        )

    def _importe(self, valor):
        return self._puntuacion(f"{valor:,.2f}")

    def export_pdf(self):
        self.ensure_one()
        # v10 escribia el PDF en /tmp/coste_proyec_<usuario>.pdf
        self.write(
            {
                "state": "get",
                "data": base64.b64encode(self.generar_pdf()),
                "name": "coste_proyecto.pdf",
            }
        )
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "view_mode": "form",
            "res_id": self.id,
            "views": [(False, "form")],
            "target": "new",
        }

    def _logo(self, fichero):
        if os.path.exists(LOGO):
            fichero.drawImage(ImageReader(LOGO), 0, 0, width=593, height=843)

    @api.model
    def _coste_estandar(self, product):
        # v10: product_tmpl_id.costes_id.coste_estandar (modelo product.costes,
        # no migrado a v18). Si no existe se usa el coste del producto.
        tmpl = product.product_tmpl_id
        if "costes_id" in tmpl._fields:
            return tmpl.costes_id.coste_estandar or 0
        return product.standard_price or 0

    def _cabecera_columnas(self, fichero, linea, cols):
        fichero.setFont("Helvetica", 7)
        fichero.setFillColor(red)
        fichero.drawString(5 * mm, linea * mm, "Referencia")
        fichero.drawString(35 * mm, linea * mm, "Descripción")
        fichero.drawString(134 * mm, linea * mm, "Cantidad")
        fichero.drawString(150 * mm, linea * mm, "Coste Estandar")
        fichero.drawString(170 * mm, linea * mm, "Importe Coste")
        linea -= 3
        linea2 = linea + 6
        fichero.setFillColor(black)
        fichero.setLineWidth(1)
        fichero.line(4 * mm, linea * mm, 190 * mm, linea * mm)
        for x in cols:
            fichero.line(x * mm, linea2 * mm, x * mm, linea * mm)
        return linea

    def generar_pdf(self):
        salida = io.BytesIO()
        fichero = Canvas(salida)
        self._logo(fichero)
        fichero.setLineWidth(1)
        w_coste_total = 0
        linea = 264
        for p in self.env["proyecto.order"].browse(self.env.context.get("active_ids")):
            linea = 264
            fichero.setFillColor(black)
            fichero.setFont("Helvetica-Bold", 12)
            fichero.drawString(
                6 * mm, linea * mm, "Coste del proyecto " + p.name.strip()
            )
            fec = fields.Datetime.now().astimezone(pytz.timezone("Europe/Madrid"))
            fichero.setFont("Helvetica-Bold", 7)
            fichero.drawString(145 * mm, linea * mm, fec.strftime("%d/%m/%Y"))
            linea -= 8
            fichero.line(4 * mm, linea * mm, 190 * mm, linea * mm)
            linea -= 3
            linea = self._cabecera_columnas(fichero, linea, (4, 34, 129, 146, 169, 190))
            for f in p.line_final_ids:
                linea -= 4
                codigo = f.product_id.default_code or ""
                fichero.setFont("Helvetica", 4 if len(codigo) > 16 else 6)
                fichero.drawString(6 * mm, linea * mm, codigo)
                fichero.setFont("Helvetica", 6)
                fichero.drawString(35 * mm, linea * mm, (f.product_id.name or "")[:60])
                w_can = f.cantidad or 0
                fichero.drawRightString(143 * mm, linea * mm, self._importe(w_can))
                w_pre = self._coste_estandar(f.product_id)
                fichero.drawRightString(166 * mm, linea * mm, self._importe(w_pre))
                w_cos = w_can * w_pre
                fichero.drawRightString(185 * mm, linea * mm, self._importe(w_cos))
                w_coste_total += w_cos
                linea -= 1
                fichero.setStrokeColor(lightgrey)
                fichero.line(4 * mm, linea * mm, 190 * mm, linea * mm)
                for x in (4, 34, 129, 146, 169, 190):
                    fichero.line(x * mm, linea * mm, x * mm, (linea + 5) * mm)
                fichero.setStrokeColor(black)
                if linea <= 25:
                    self.cabecera(fichero)
                    linea = 260
        linea -= 6
        fichero.setFont("Helvetica-Bold", 7)
        fichero.drawString(141 * mm, linea * mm, "Coste Total .....")
        fichero.drawRightString(184 * mm, linea * mm, self._importe(w_coste_total))
        fichero.showPage()
        fichero.save()
        return salida.getvalue()

    def cabecera(self, fichero):
        fichero.showPage()
        self._logo(fichero)
        linea = 267
        fichero.line(4 * mm, linea * mm, 190 * mm, linea * mm)
        self._cabecera_columnas(fichero, 264, (4, 34, 114, 139, 169, 190))

    # v10: add_to_format (formatos xlsxwriter) no se usaba en este listado.
