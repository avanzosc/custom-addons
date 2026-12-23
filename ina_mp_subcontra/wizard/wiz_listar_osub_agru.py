# (c) 2017 Alfredo de la Fuente - AvanzOSC
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html
# Textos largos del PDF v10:
# ruff: noqa: E501
import base64

# Para juntar PDF
import io
import os

# Para poner puntuacion decimal, necesitamos re para reeemplazar
import re

# Para ejecutar comandos del sistema
from datetime import datetime, timedelta

# import xmlrpclib
import pytz

# from PyPDF2 import PdfFileWriter, PdfFileReader
from PyPDF2 import PdfFileMerger
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import black, blue, grey, lightgrey, red
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

# Para hacer PDF
# y tambien para Codigo de Barras
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Flowable

from odoo import _, fields, models
from odoo.exceptions import UserError


class QRFlowable(Flowable):
    # usage :
    # story.append(QRFlowable("http://google.fr"))
    def __init__(self, qr_value):
        # init and store rendering value
        Flowable.__init__(self)
        self.qr_value = qr_value

    def wrap(self, availWidth, availHeight):
        # optionnal, here I ask for the biggest square available
        self.width = self.height = min(availWidth, availHeight)
        self.width = 60
        self.height = 60
        return self.width, self.height

    def draw(self):
        # here standard and documented QrCodeWidget usage on
        # Flowable canva
        qr_code = qr.QrCodeWidget(self.qr_value)
        bounds = qr_code.getBounds()
        qr_width = bounds[2] - bounds[0]
        qr_height = bounds[3] - bounds[1]
        w = float(self.width)
        d = Drawing(w, w, transform=[w / qr_width, 0, 0, w / qr_height, 0, 0])
        d.add(qr_code)
        renderPDF.draw(d, self.canv, 0, 0)


class WizListarOsub(models.TransientModel):
    _name = "wiz.listar.osub.agru"
    _description = "Listar ordenes de subcontratacion agrupadas"

    #   notes = fields.Text(string='Notas', required=True)
    name = fields.Char("File Name", readonly=True)
    data = fields.Binary("File", readonly=True)
    state = fields.Selection(
        [("choose", "choose"), ("get", "get")],  # choose language or get the file
        default="choose",
    )

    cantidad = fields.Float(
        "Cantidad para Listar ",
        help="Esta cantidad se listara en lugar de la marcada en la orden",
        digits="Product Unit of Measure",
        default=0,
    )
    sin_precios = fields.Boolean("NO Imprimir precios ")

    def _puntuacion(self, cadena):
        reemplazo = {",": ".", ".": ","}
        nuevo = re.compile("({})".format("|".join(map(re.escape, reemplazo.keys()))))
        return nuevo.sub(
            lambda x: str(reemplazo[x.string[x.start() : x.end()]]), cadena
        )

    def add_to_format(self, existing_format, dict_of_properties, workbook):
        """Give a format you want to extend and a dict of the properties you want to
        extend it with, and you get them returned in a single format"""
        new_dict = {}
        for key, value in existing_format.__dict__.items():
            if (value != 0) and (value != {}) and (value is not None):
                new_dict[key] = value
        del new_dict["escapes"]

        return workbook.add_format({**new_dict, **dict_of_properties})

    def export_pdf(self):  # noqa: C901
        this = self[0]
        ids = self.env.context["active_ids"]

        #       if self.cantidad<=0:
        #          raise UserError(
        #                   _('La cantidad tiene que ser > 0 '))
        if len(ids) < 1:
            raise UserError(_("Tienes que seleccionar solamente 1 "))

        osu = self.env["order.subcontrata"].browse(self.env.context.get("active_ids"))
        sw = wprov = 0
        for d in osu:
            if not d.stock_ok:
                raise UserError(_("Para listar tiene que estar el stock OK "))

            for r in d.rutas_ids:
                if not sw:
                    wprov = r.partner_id
                sw += 1
                if wprov != r.partner_id:
                    raise UserError(
                        _(
                            "La Orden %(code)s, tiene proveedores diferentes, "
                            "solo se puede agrupar cuando es el mismo. (%(prov)s)",
                            code=d.code,
                            prov=r.partner_id.name,
                        )
                    )

        fichero_name = io.BytesIO()  # v10: /tmp/os.pdf
        fichero = Canvas(fichero_name)

        # v10: self.planos (atributo del registro); v18 no lo permite
        planos = []
        self.listar_albaran1(fichero, planos)
        fichero.showPage()
        self.listar_albaran2(fichero, 1)
        fichero.showPage()
        self.listar_albaran2(fichero, 2)
        fichero.showPage()

        fichero.save()

        # ******************* PARA PERMITIR LA DESCARGA *******************************
        merged_pdf = PdfFileMerger(strict=False)
        merged_pdf.append(fichero_name)  # creo el pdf con la orden

        # copio planos
        for pla in planos:
            self.copiar_planos(pla, merged_pdf)

        # v10: /tmp/ordenes_<usuario>.pdf
        fichero_salida = io.BytesIO()
        merged_pdf.write(fichero_salida)

        # ------------------------------------------------------------------
        fname = "osub.pdf"
        modelo = "wiz.listar.osub.agru"
        file_data = base64.encodebytes(fichero_salida.getvalue())
        this.write({"state": "get", "data": file_data, "name": fname})

        # ********************************************************************************

        return {
            "type": "ir.actions.act_window",
            "res_model": modelo,
            "view_mode": "form",
            "res_id": this.id,
            "views": [(False, "form")],
            "target": "new",
        }

    # Migracion v18: metodo v10 marcado como NO vale, no se usa (usaba variables no definidas y copias a /media/in).
    # def listar_name_NO_Vale(self, s1):
    #     # ******************* PARA PERMITIR LA DESCARGA *****************
    #     w_usuario = (self.env.user.login).strip()
    #
    #     # borro el directorio subcontratacion
    #     # os.remove(destino + "*" )
    #     destino = "/media/in/Comun/odoo/subcontratacion/temporal/"
    #     for f in os.listdir(destino):
    #         dire = os.path.join(destino, f)  # saco el nombre y veo si es directorio
    #         if os.path.isdir(dire):
    #             continue  # continuo porque es un directorio
    #         os.remove(destino + f)
    #
    #     # copio a comun
    #     w_fichero = "osub"
    #     destino = "/media/in/Comun/odoo/subcontratacion/temporal/"
    #
    #     # veo si existe el dir en comun
    #     if not os.path.exists(destino):
    #         os.mkdir(destino)
    #
    #     # Ejecuto el comando de copia con un 0_ delante para que al juntar salga el primero
    #     comando = "cp " + (fichero_name) + " " + destino + "0_" + w_fichero + ".pdf"
    #     arg = shlex.split(comando)
    #     subprocess.call(arg)
    #
    #     # copio planos
    #     for pla in self.planos:
    #         self.copiar_planos(pla)
    #
    #     # JUNTAMOS los pdf
    #     dir_pdf = glob.glob(destino + "*.pdf")
    #     dir_pdf.sort()
    #     # fichero_salida='/media/in/comun/odoo/fabrica/copia/ordenes_juntas.pdf'
    #     fichero_salida = destino + "ordenes_" + w_usuario + ".pdf"
    #     pdf_merger = PdfFileMerger(strict=False)
    #
    #     for dir in dir_pdf:
    #         pdf_merger.append(dir)
    #
    #     with open(fichero_salida, "wb") as fileobj:
    #         pdf_merger.write(fileobj)
    #
    #     # ------------------------------------------------------------------
    #     fname = "osub.pdf"
    #     modelo = "wiz.listar.osub.agru"
    #     file_data = base64.encodebytes(fichero_salida.getvalue())
    #     this.write({"state": "get", "data": file_data, "name": fname})
    #     # ------------------------------------------------------------------
    #
    #     # copiamos a subcontratacion
    #     destino = "/media/in/Comun/odoo/subcontratacion/"
    #     w_fichero = "osub_multi".strip()
    #     comando = "cp " + (fichero_salida) + " " + destino + w_fichero + ".pdf"
    #     arg = shlex.split(comando)
    #     subprocess.call(arg)
    #
    #     # borro el directorio subcontratacion
    #     # os.remove(destino + "*" )
    #     destino = "/media/in/Comun/odoo/subcontratacion/temporal/"
    #     for f in os.listdir(destino):
    #         dire = os.path.join(destino, f)  # saco el nombre y veo si es directorio
    #         if os.path.isdir(dire):
    #             continue  # continuo porque es un directorio
    #         os.remove(destino + f)
    #
    #     return {
    #         "type": "ir.actions.act_window",
    #         "res_model": modelo,
    #         "view_mode": "form",
    #         "res_id": this.id,
    #         "views": [(False, "form")],
    #         "target": "new",
    #     }

    def listar_albaran1(self, fichero, planos):  # noqa: C901
        # Estos de Hoja
        getSampleStyleSheet()

        #    story=[]

        w_pagina = 0

        os = self.env["order.subcontrata"].browse(self.env.context.get("active_ids"))

        # LO SIGUIENTE NO HACE FALTA HACERLO, porque si se pasa a la sql como tuple la oc.ids (oc seguido de ids), asume los id's
        #       wids=[]
        #       for i in oc:
        #         print " id es ", i
        #         wids.append(i.id)

        #     sql="select a.id aid,a.code, b.id bid,b.partner_id partner_id from order_subcontrata where id in %s "
        sql = "select a.id aid, a.code, b.id bid, b.partner_id partner_id, b.secuencia \
     from order_subcontrata a, order_subcontrata_ruta b \
      where a.id in %s and b.subcontrata_id = a.id \
      order by b.partner_id, a.id, b.secuencia "
        #    self.env.cr.execute(sql, (tuple( wids), ))
        self.env.cr.execute(sql, (tuple(os.ids),))

        res = self.env.cr.dictfetchall()
        sw = vsub = 0

        for r in res:
            waid = r["aid"]
            wbid = r["bid"]

            sw += 1

            oc = self.env["order.subcontrata.ruta"].search([("id", "=", wbid)], limit=1)
            oc._compute_pendiente()
            oc.write({"impreso": True})

            #       for recep in sub_ids:
            #           w_min=recep.id

            #       if oc.id == w_min and self.cantidad!=oc.subcontrata_id.cantidad:
            #          raise UserError(
            #                   _('La cantidad debe ser %s ' %(oc.subcontrata_id.cantidad) ))
            #       else:
            #          if self.cantidad>oc.inicial:
            #             raise UserError(
            #                   _('La cantidad no puede ser mayor que %s ' %(oc.inicial) ))

            w_moneda = "EUR"

            if sw == 1:
                self.cabecera(fichero, w_moneda, w_pagina, oc)
                fichero.setFillColor(black)
                linea = 189

            #    Sacamos las lineas del oc
            #    -----------------------------------------------------
            if linea <= 54:  # pongo 51 para tener espacio abajo
                self.cabecera_oc(fichero, w_moneda, w_pagina)
                linea = 270

            if vsub != waid:  # no es la misma osub, por lo tanto listo.
                linea = linea - 4
                fichero.setFont("Helvetica", 9)
                fec0 = oc.subcontrata_id.date
                fec = str(fec0)
                fecha_oc = fec[8:10] + "/" + fec[5:7] + "/" + fec[0:4]
                fichero.drawString(
                    3 * mm,
                    linea * mm,
                    "ORDEN: " + oc.subcontrata_id.code + "  " + fecha_oc,
                )
            vsub = waid

            #       planos=[]
            w_dias = 0

            linea = linea - 4

            fichero.setFont("Helvetica", 7)
            fichero.drawString(
                3 * mm, linea * mm, oc.subcontrata_id.product_id.default_code[:20]
            )
            fichero.setFont("Helvetica", 8)

            cantidad = oc.subcontrata_id.cantidad
            unidad = oc.subcontrata_id.product_id.uom_id.name

            precio = oc.factor_subcon * oc.precio_partner
            importe = precio * cantidad

            if self.sin_precios:
                precio = 0
                importe = 0

            scantidad = self._puntuacion(str(f"{cantidad:,.2f}"))
            sprecio = self._puntuacion(str(f"{precio:,.5f}"))
            simporte = self._puntuacion(str(f"{importe:,.2f}"))

            fichero.setFont("Helvetica-Bold", 8)
            fichero.drawRightString(140 * mm, linea * mm, scantidad)
            fichero.setFont("Helvetica", 8)
            fichero.drawString(141 * mm, linea * mm, unidad)

            w_dias += oc.dias_entrega
            if not oc.impreso:
                w_date_plan = datetime.now() + timedelta(w_dias)
                oc.write({"date_plan": w_date_plan})
            else:
                w_date_plan = oc.date_plan

            fec0 = w_date_plan
            fec = str(fec0)
            fecha_plan = fec[8:10] + "/" + fec[5:7] + "/" + fec[0:4]

            fichero.drawString(168 * mm, linea * mm, fecha_plan)

            if not self.sin_precios:
                fichero.drawRightString(163 * mm, linea * mm, sprecio)
                fichero.drawRightString(205 * mm, linea * mm, simporte)

            fichero.setFont("Helvetica", 7)
            nombre = oc.tarifa_sub_id.name.strip()
            fichero.drawString(34 * mm, linea * mm, nombre[:67])

            # Listo en formato desglosado el factor y precio
            if not self.sin_precios and oc.ver_desglose:
                fichero.setFillColor(blue)
                linea = linea - 4
                fichero.setFont("Helvetica", 7)
                sfac = self._puntuacion(str(f"{oc.factor_subcon:,.5f}"))
                spre = self._puntuacion(str(f"{oc.precio_partner:,.5f}"))
                wpreci_kilos = oc.factor_subcon * oc.precio_partner
                wcanti_kilos = oc.factor_subcon * cantidad
                spreci_kilos = self._puntuacion(str(f"{wpreci_kilos:,.5f}"))
                scanti_kilos = self._puntuacion(str(f"{wcanti_kilos:,.5f}"))

                sp0 = "(Precio EUR= "
                sp1 = (
                    "Factor "
                    + sfac
                    + oc.uom_id.name
                    + " x Tarifa "
                    + spre
                    + " EUR = "
                    + spreci_kilos
                    + " EUR/ud )"
                )
                sp2 = (
                    "(Peso Total=Factor "
                    + sfac
                    + oc.uom_id.name
                    + " x "
                    + scantidad
                    + unidad
                    + " = "
                    + scanti_kilos
                    + oc.uom_id.name
                    + ")"
                )
                fichero.drawString(34 * mm, linea * mm, sp0 + sp1 + "    " + sp2)
                fichero.setFillColor(black)

            #   ## listo el nombre #####################################################

            # Listo la nota de la ruta en el producto
            nombre = ""
            condicion = [
                ("product_id", "=", oc.subcontrata_id.product_id.product_tmpl_id.id),
                ("tarifa_sub_id", "=", oc.tarifa_sub_id.id),
            ]
            not_ids = self.env["product.subcontrata.ruta"].search(condicion, limit=1)
            for r in not_ids:
                nombre += r.nota.strip() if r.nota else ""
            nombre.strip()
            if len(nombre) > 5:
                fichero.setFont("Helvetica", 6)
                cadena = self.listar_name(nombre)
                for texto in cadena:
                    if len(texto) > 1:
                        linea = linea - 4
                        fichero.drawString(34 * mm, linea * mm, texto[:100])
                    if linea <= 45:
                        self.cabecera_oc(fichero, w_moneda, w_pagina)
                        linea = 270

            s1 = oc.tarifa_sub_id.nota if oc.tarifa_sub_id.nota else " "
            if len(s1) > 5:
                fichero.setFont("Helvetica", 6)
                cadena = self.listar_notas(s1)
                for texto in cadena:
                    linea = linea - 4
                    if linea <= 45:
                        self.cabecera_oc(fichero, w_moneda, w_pagina)
                        linea = 270
                    fichero.drawString(34 * mm, linea * mm, texto)

            # Listo el plano de la tarifa.
            w_plano = oc.tarifa_sub_id.plano if oc.tarifa_sub_id.plano else " "
            if oc.tarifa_sub_id.plano:
                linea = linea - 4
                planos.append(w_plano.strip())  # añado el plano a la lista
                fichero.drawString(34 * mm, linea * mm, "PLANO: " + w_plano.strip())

            # ahora listo los datos comun al producto
            nombre0 = (
                oc.subcontrata_id.product_id.name.replace(
                    ("[" + oc.subcontrata_id.product_id.default_code + "]"), ""
                )
            ).strip()
            nombre = nombre0.strip()

            if len(nombre) > 50:
                fichero.setFont("Helvetica", 6)
                cadena = self.listar_name(nombre)
                for texto in cadena:
                    if len(texto) > 1:
                        linea = linea - 4
                        fichero.drawString(34 * mm, linea * mm, texto[:100])
                    if linea <= 45:
                        self.cabecera_oc(fichero, w_moneda, w_pagina)
                        linea = 270
            else:
                linea = linea - 4
                fichero.drawString(34 * mm, linea * mm, nombre)
            w_planos = ""
            w_plano = oc.subcontrata_id.product_id.plano
            w_norma = oc.subcontrata_id.product_id.norma
            if w_plano:
                w_planos = ("PLANO: " + w_plano).strip()
                planos.append(w_plano.strip())  # añado el plano a la lista
            if w_norma:
                w_planos1 = w_planos + "    " + ("NORMA: " + w_norma)
                w_planos = w_planos1.strip()
            if w_planos:
                linea = linea - 4
                fichero.drawString(34 * mm, linea * mm, w_planos)

            # ahora listo la Nota de OT del producto
            w_nota = (
                oc.subcontrata_id.product_id.nota_articulo.strip()
                if oc.subcontrata_id.product_id.nota_articulo
                else False
            )

            if w_nota:
                fichero.setFillColor(blue)
                cadena = self.listar_name(w_nota)
                for texto in cadena:
                    if len(texto) > 1:
                        linea = linea - 4
                        fichero.drawString(34 * mm, linea * mm, texto[:100])
                    if linea <= 40:
                        self.cabecera_oc(fichero, w_moneda, w_pagina)
                        linea = 270
                fichero.setFillColor(black)

            #    salto de pagina  y  Cabecera
            if linea <= 45:
                self.cabecera_oc(fichero, w_moneda, w_pagina)
                linea = 270

            #  Listo la nota en la descripcion del proveedor en el producto
            nombre = (
                oc.subcontrata_id.product_id.product_tmpl_id.description_purchase + "\n"
                if oc.subcontrata_id.product_id.product_tmpl_id.description_purchase
                else " "
            )
            nombre += " "

            nombre.strip()
            if len(nombre) > 5:
                fichero.setFont("Helvetica", 6)
                cadena = self.listar_name(nombre)
                for texto in cadena:
                    if len(texto) > 1:
                        linea = linea - 4
                        fichero.drawString(34 * mm, linea * mm, texto[:100])
                    if linea <= 45:
                        self.cabecera_oc(fichero, w_moneda, w_pagina)
                        linea = 270

            #    Listo si tiene, la nota metida en el oc
            w_notas = oc.subcontrata_id.nota.strip() if oc.subcontrata_id.nota else ""
            w_notas = w_notas.strip()
            w_notas2 = ""
            s1 = w_notas + w_notas2
            if len(s1) > 5:
                cadena = self.listar_notas(s1)
                ##print "--------------*"
                for texto in cadena:
                    linea = linea - 4
                    if linea <= 45:
                        self.cabecera_oc(fichero, w_moneda, w_pagina)
                        linea = 270
                    fichero.drawString(34 * mm, linea * mm, texto)

    #   ###########################################################################################

    #       Imprimo ahora el albaran de salida

    #   ###########################################################################################
    def listar_albaran2(self, fichero, copia):
        # Estos de Hoja
        getSampleStyleSheet()

        w_moneda = "EUR"

        #    story=[]

        w_pagina = 0

        os = self.env["order.subcontrata"].browse(self.env.context.get("active_ids"))

        # LO SIGUIENTE NO HACE FALTA HACERLO, porque si se pasa a la sql como tuple la oc.ids (oc seguido de ids), asume los id's
        #       wids=[]
        #       for i in oc:
        #         print " id es ", i
        #         wids.append(i.id)

        sql = "select a.id aid, a.code  \
     from order_subcontrata a \
      where a.id in %s \
      order by aid "
        self.env.cr.execute(sql, (tuple(os.ids),))

        res = self.env.cr.dictfetchall()
        sw = vsub = 0
        for r in res:
            waid = r["aid"]

            sw += 1

            oc = self.env["order.subcontrata"].search([("id", "=", waid)], limit=1)

            if sw == 1:
                self.cabecera2(fichero, w_moneda, w_pagina, oc, copia)
                linea = 209

            #       Sacamos las lineas del oc
            #       -----------------------------------------------------
            fichero.setFillColor(black)

            if vsub != waid:  # no es la misma osub, por lo tanto listo.
                linea = linea - 4
                fichero.setFont("Helvetica", 9)
                fichero.drawString(3 * mm, linea * mm, "ORDEN :" + oc.code)
            vsub = waid

            for t in oc.listas_ids:
                linea = linea - 4
                fichero.setFont("Helvetica", 7)
                fichero.drawString(13 * mm, linea * mm, t.product_id.default_code[:20])
                fichero.setFont("Helvetica", 8)

                cantidad = t.product_qty
                unidad = t.product_id.uom_id.name
                scantidad = self._puntuacion(str(f"{cantidad:,.2f}"))
                fichero.setFont("Helvetica-Bold", 8)
                fichero.drawRightString(161 * mm, linea * mm, scantidad)
                fichero.setFont("Helvetica", 8)
                fichero.drawString(162 * mm, linea * mm, unidad)
                nombre = (
                    t.product_id.name.replace(
                        ("[" + t.product_id.default_code + "]"), ""
                    )
                ).strip()
                fichero.drawString(44 * mm, linea * mm, nombre)
                if linea <= 50:
                    self.cabecera_ma(fichero, w_moneda, w_pagina)
                    linea = 239

    def cabecera(self, fichero, w_moneda, w_pagina, oc):
        w_provee_name = oc.tarifa_sub_id.partner_subcontrata_id.name

        w_fac_dir1 = oc.tarifa_sub_id.partner_subcontrata_id.street
        w_fac_zip = oc.tarifa_sub_id.partner_subcontrata_id.zip
        if not w_fac_zip:
            w_fac_zip = " "

        if oc.tarifa_sub_id.partner_subcontrata_id.city:
            w_fac_city = (
                w_fac_zip + " " + oc.tarifa_sub_id.partner_subcontrata_id.city
            ).strip()
        else:
            w_fac_city = False

        w_fac_prov = ""
        if oc.tarifa_sub_id.partner_subcontrata_id.state_id:
            w_fac_prov = oc.tarifa_sub_id.partner_subcontrata_id.state_id.name
        w_fac_pais = oc.tarifa_sub_id.partner_subcontrata_id.country_id.name

        w_inc1 = ""
        w_inc2 = ""
        if w_inc1 is False:
            w_inc1 = ""
        if w_inc2 is False:
            w_inc2 = ""

        logo3 = ImageReader("/opt/logos/Hoja_Inael.png")
        fichero.drawImage(logo3, 0, 0, width=593, height=843)  # en 580 tenia 600

        fichero.line(3 * mm, 38 * mm, 205 * mm, 38 * mm)
        fichero.setFont("Helvetica-Bold", 7)
        fichero.drawString(5 * mm, 35 * mm, "CONDICIONES/Conditions:")
        fichero.setFont("Helvetica-Bold", 6)
        fichero.drawString(
            5 * mm,
            31 * mm,
            "   -No se autorizan entregas parciales sin previa autorización de INAEL.",
        )
        fichero.drawString(
            5 * mm,
            28 * mm,
            "   -No se admitirán modificaciones en cantidad, precio y plazo, pasados 3 días de la recepción de este pedido.",
        )
        fichero.drawString(
            5 * mm,
            25 * mm,
            "   -Indicar nuestro numero de pedido en el albarán y factura. El albarán debe venir valorado. ",
        )
        fichero.drawString(
            5 * mm,
            22 * mm,
            "   -La factura deberá estar en nuestro poder a los 10 días maximo de la fecha de factura, en caso contrario SE APLAZARA 1 mes el pago convenido",
        )

        tz = pytz.timezone("Europe/Madrid")
        fec0 = datetime.now(tz)
        str(fec0)

        fec0 = oc.subcontrata_id.date
        str(fec0)

        fichero.setFont("Helvetica", 6)
        w_pagina += 1
        fichero.drawString(195 * mm, 290 * mm, "Pag. " + str(w_pagina))

        fichero.setFont("Helvetica", 14)
        fichero.setFillColor(black)

        fichero.setFont("Helvetica-Bold", 9)
        fichero.drawString(100 * mm, 240 * mm, w_provee_name)
        fichero.setFont("Helvetica", 8)
        posi = 235
        if w_fac_dir1:
            fichero.drawString(100 * mm, posi * mm, w_fac_dir1)
            posi -= 4
            # fichero.drawString(5*mm,225*mm, w_fac_dir2)
        if w_fac_city:
            fichero.drawString(100 * mm, posi * mm, w_fac_city)
            posi -= 4
        if w_fac_prov:
            fichero.drawString(100 * mm, posi * mm, w_fac_prov)
            posi -= 4
        if w_fac_pais:
            fichero.drawString(100 * mm, posi * mm, w_fac_pais)
            posi -= 4

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(5 * mm, 210 * mm, "CONDICIONES DE PAGO")
        fichero.setFillColor(grey)
        fichero.drawString(39 * mm, 210 * mm, "/Payment Terms :")
        fichero.setFillColor(black)
        fichero.setFont("Helvetica", 9)
        w_pago1 = (
            oc.tarifa_sub_id.partner_subcontrata_id.property_supplier_payment_term_id.name
            if oc.tarifa_sub_id.partner_subcontrata_id.property_supplier_payment_term_id
            else ""
        )
        w_pago2 = (
            oc.tarifa_sub_id.partner_subcontrata_id.supplier_payment_mode_id.name
            if oc.tarifa_sub_id.partner_subcontrata_id.supplier_payment_mode_id
            else ""
        )
        fichero.drawString(10 * mm, 206 * mm, w_pago1)
        fichero.drawString(10 * mm, 202 * mm, w_pago2)

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(5 * mm, 195 * mm, "Referencia")
        fichero.setFillColor(grey)
        fichero.drawString(5 * mm, 191 * mm, "Refer")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(35 * mm, 195 * mm, "Descripción")
        fichero.setFillColor(grey)
        fichero.drawString(35 * mm, 191 * mm, "Description")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(130 * mm, 195 * mm, "Cantidad")
        fichero.setFillColor(grey)
        fichero.drawString(130 * mm, 191 * mm, "Quantity")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(147 * mm, 195 * mm, "Precio " + w_moneda)
        fichero.setFillColor(grey)
        fichero.drawString(147 * mm, 191 * mm, "Price " + w_moneda)

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(166 * mm, 195 * mm, "Fch.Entrega")
        fichero.setFillColor(grey)
        fichero.drawString(166 * mm, 191 * mm, "Incoming Date")

        # fichero.setFont("Helvetica",8)
        # fichero.setFillColor(red)
        # fichero.drawString(155*mm,195*mm,"Fch.Entrega")
        # fichero.setFillColor(grey)
        # fichero.drawString(155*mm,191*mm,"Incoming Date")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(188 * mm, 195 * mm, "Importe " + w_moneda)
        fichero.setFillColor(grey)
        fichero.drawString(188 * mm, 191 * mm, "Import " + w_moneda)

        fichero.setStrokeColor(grey)
        fichero.line(3 * mm, 190 * mm, 205 * mm, 190 * mm)
        fichero.line(33 * mm, 199 * mm, 33 * mm, 190 * mm)
        # fichero.line(111*mm,199*mm,111*mm,190*mm)
        fichero.line(128 * mm, 199 * mm, 128 * mm, 190 * mm)
        fichero.line(144 * mm, 199 * mm, 144 * mm, 190 * mm)
        fichero.line(164 * mm, 199 * mm, 164 * mm, 190 * mm)
        fichero.line(186 * mm, 199 * mm, 186 * mm, 190 * mm)

    def cabecera2(self, fichero, w_moneda, w_pagina, oc, copia):
        sw = 0
        for r in oc.rutas_ids:
            if sw > 0:
                continue
            sw += 1
            w_provee_name = r.tarifa_sub_id.partner_subcontrata_id.name
            w_fac_dir1 = r.tarifa_sub_id.partner_subcontrata_id.street
            w_fac_zip = r.tarifa_sub_id.partner_subcontrata_id.zip
            if not w_fac_zip:
                w_fac_zip = " "
            w_fac_city = (
                w_fac_zip + " " + (r.tarifa_sub_id.partner_subcontrata_id.city or "")
            ).strip()
            w_fac_prov = ""
            if r.tarifa_sub_id.partner_subcontrata_id.state_id:
                w_fac_prov = r.tarifa_sub_id.partner_subcontrata_id.state_id.name
            w_fac_pais = r.tarifa_sub_id.partner_subcontrata_id.country_id.name

        logo3 = ImageReader("/opt/logos/Hoja_Inael.png")
        fichero.drawImage(logo3, 0, 0, width=593, height=843)  # en 580 tenia 600

        fichero.line(3 * mm, 38 * mm, 205 * mm, 38 * mm)
        fichero.setFont("Helvetica-Bold", 7)
        fichero.drawString(5 * mm, 35 * mm, "CONDICIONES/Conditions:")
        fichero.setFont("Helvetica-Bold", 6)
        fichero.drawString(
            5 * mm,
            31 * mm,
            "   -No se autorizan entregas parciales sin previa autorización de INAEL.",
        )
        fichero.drawString(
            5 * mm,
            28 * mm,
            "   -No se admitirán modificaciones en cantidad, precio y plazo, pasados 3 días de la recepción de este pedido.",
        )
        fichero.drawString(
            5 * mm,
            25 * mm,
            "   -Indicar nuestro numero de pedido en el albarán y factura. El albarán debe venir valorado. ",
        )
        fichero.drawString(
            5 * mm,
            22 * mm,
            "   -La factura deberá estar en nuestro poder a los 10 días maximo de la fecha de factura, en caso contrario SE APLAZARA 1 mes el pago convenido",
        )

        tz = pytz.timezone("Europe/Madrid")
        fec0 = datetime.now(tz)
        fec = str(fec0)

        fec0 = oc.date
        fec = str(fec0)
        fecha_oc = fec[8:10] + "/" + fec[5:7] + "/" + fec[0:4]

        fichero.setFont("Helvetica", 6)
        w_pagina += 1
        fichero.drawString(195 * mm, 290 * mm, "Pag. " + str(w_pagina))

        fichero.setFont("Helvetica", 14)
        fichero.setFillColor(black)
        w_tipo_ped = "MATERIAL ENTREGADO :"
        fichero.drawString(5 * mm, 250 * mm, w_tipo_ped)
        fichero.drawString(68 * mm, 250 * mm, fecha_oc)

        #          fichero.saveState()
        #          fichero.setFont("Helvetica",30)
        #          fichero.setFillColor(lightgrey)
        #          fichero.translate(90*mm,90*mm)
        #          fichero.rotate( 45 )
        #          if i==1:
        #             fichero.drawString(40,10,"ORIGINAL")
        #          else:
        #             fichero.drawString(60,10,"DEVOLVER FIRMADO")
        #          fichero.restoreState()

        fichero.setFont("Helvetica", 16)
        fichero.setFillColor(lightgrey)
        if copia == 1:
            fichero.drawString(15 * mm, 240 * mm, "ORIGINAL")
        else:
            fichero.drawString(15 * mm, 240 * mm, "DEVOLVER FIRMADO")
        fichero.setFillColor(black)

        fichero.setFont("Helvetica-Bold", 9)
        fichero.drawString(100 * mm, 240 * mm, w_provee_name)
        fichero.setFont("Helvetica", 8)
        posi = 235
        if w_fac_dir1:
            fichero.drawString(100 * mm, posi * mm, w_fac_dir1)
            posi -= 4
            # fichero.drawString(5*mm,225*mm, w_fac_dir2)
        if w_fac_city:
            fichero.drawString(100 * mm, posi * mm, w_fac_city)
            posi -= 4
        if w_fac_prov:
            fichero.drawString(100 * mm, posi * mm, w_fac_prov)
            posi -= 4
        if w_fac_pais:
            fichero.drawString(100 * mm, posi * mm, w_fac_pais)
            posi -= 4

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(15 * mm, 215 * mm, "Referencia")
        fichero.setFillColor(grey)
        fichero.drawString(15 * mm, 211 * mm, "Refer")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(45 * mm, 215 * mm, "Descripción")
        fichero.setFillColor(grey)
        fichero.drawString(45 * mm, 211 * mm, "Description")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(147 * mm, 215 * mm, "Cantidad")
        fichero.setFillColor(grey)
        fichero.drawString(147 * mm, 211 * mm, "Quantity")

        fichero.setStrokeColor(grey)
        fichero.line(13 * mm, 210 * mm, 165 * mm, 210 * mm)
        fichero.line(43 * mm, 219 * mm, 43 * mm, 210 * mm)
        # fichero.line(111*mm,219*mm,111*mm,210*mm)
        fichero.line(145 * mm, 219 * mm, 145 * mm, 210 * mm)
        fichero.line(165 * mm, 219 * mm, 165 * mm, 210 * mm)

    def listar_name(self, s1):
        sw = 0
        cad = []
        c2 = ""
        for c in s1:
            sw += 1
            if c == "\n":
                cad.append(c2)
                sw = 0
                c2 = ""
                c = ""
            if sw >= 100:
                if c == " ":
                    cad.append(c2)
                    c2 = ""
                    sw = 0
                else:
                    c2 += c
            else:
                c2 += c

        cad.append(c2)
        return cad

    def listar_notas(self, s1):
        s1 = s1 + "\n"
        s2 = s1.split("\n")
        cadena = []
        for sc in s2:
            c = []
            if len(sc) > 60:
                c = sc.split()
                c2 = ""
                for c1 in c:
                    c2 += c1 + " "
                    if len(c2) >= 60:
                        cadena.append(c2)
                        c2 = ""
                cadena.append(c2)
            else:
                cadena.append(sc)
        #                    c=sc+" "
        #                    if len(c)>=60:
        #                       cadena.append(c)
        #                       c=""
        # v10 anadia aqui cadena.append(c), siendo c una lista (no texto)
        return cadena

    def cabecera_ma(self, fichero, w_moneda, w_pagina):  # Cabecera materiales
        fichero.showPage()

        fichero.setFont("Helvetica", 6)
        w_pagina += 1
        fichero.drawString(195 * mm, 290 * mm, "Pag. " + str(w_pagina))

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(15 * mm, 245 * mm, "Referencia")
        fichero.setFillColor(grey)
        fichero.drawString(15 * mm, 241 * mm, "Refer")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(45 * mm, 245 * mm, "Descripción")
        fichero.setFillColor(grey)
        fichero.drawString(45 * mm, 241 * mm, "Description")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(147 * mm, 245 * mm, "Cantidad")
        fichero.setFillColor(grey)
        fichero.drawString(147 * mm, 241 * mm, "Quantity")

        fichero.setStrokeColor(grey)
        fichero.line(13 * mm, 240 * mm, 165 * mm, 240 * mm)
        fichero.line(43 * mm, 249 * mm, 43 * mm, 240 * mm)
        fichero.line(145 * mm, 249 * mm, 145 * mm, 240 * mm)
        fichero.line(165 * mm, 249 * mm, 165 * mm, 240 * mm)
        fichero.setFillColor(black)

    def cabecera_oc(self, fichero, w_moneda, w_pagina):
        fichero.showPage()

        fichero.setFont("Helvetica", 6)
        w_pagina += 1
        fichero.drawString(195 * mm, 290 * mm, "Pag. " + str(w_pagina))

        fichero.setStrokeColor(grey)
        fichero.line(3 * mm, 284 * mm, 205 * mm, 284 * mm)

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(5 * mm, 280 * mm, "Referencia")
        fichero.setFillColor(grey)
        fichero.drawString(5 * mm, 276 * mm, "Refer")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(35 * mm, 280 * mm, "Descripción")
        fichero.setFillColor(grey)
        fichero.drawString(35 * mm, 276 * mm, "Description")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(137 * mm, 280 * mm, "Cantidad")
        fichero.setFillColor(grey)
        fichero.drawString(137 * mm, 276 * mm, "Quantity")

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(155 * mm, 280 * mm, "Precio " + w_moneda)
        fichero.setFillColor(grey)
        fichero.drawString(155 * mm, 276 * mm, "Price " + w_moneda)

        fichero.setFont("Helvetica", 8)
        fichero.setFillColor(red)
        fichero.drawString(185 * mm, 280 * mm, "Importe " + w_moneda)
        fichero.setFillColor(grey)
        fichero.drawString(185 * mm, 276 * mm, "Import " + w_moneda)

        fichero.setStrokeColor(grey)

        fichero.line(3 * mm, 275 * mm, 205 * mm, 275 * mm)
        fichero.line(33 * mm, 284 * mm, 33 * mm, 275 * mm)
        # fichero.line(111*mm,199*mm,111*mm,190*mm)
        fichero.line(135 * mm, 284 * mm, 135 * mm, 275 * mm)
        fichero.line(153 * mm, 284 * mm, 153 * mm, 275 * mm)
        fichero.line(178 * mm, 284 * mm, 178 * mm, 275 * mm)

        fichero.setFillColor(black)

    def copiar_planos(self, w_plano, merged_pdf):
        w_dir = "/media/in/Documentacion/Planos de Proveedor"
        fichero_name = self.buscar_dto(w_dir, w_plano)

        if not fichero_name:
            w_dir = "/media/in/Documentacion/Planos de Clientes"
            fichero_name = self.buscar_dto(w_dir, w_plano)

        if not fichero_name:
            return  # NO Encontrado, vuelvo

        w_file = fichero_name
        merged_pdf.append(w_file)  # creo el pdf con la orden

    def buscar_dto(self, directorio, plano):
        # directorio = os.getcwd()

        plano = plano.strip()
        if not os.path.isdir(directorio):
            return False
        for root, _dir, ficheros in os.walk(directorio):
            pdfs = [fila for fila in ficheros if fila.endswith(".pdf")]
            for fichero in pdfs:
                #           if(buscar in fichero.lower()):
                if plano in fichero:
                    #                   self.ruta = root[23:]+"/"+fichero
                    #                   w_d = root.lower() #Traduzco dir a minusculas
                    #                   w_x = w_d.find("anulad")  # busco la cadena anulad
                    #                   if w_x>=0:  # es porque fue encontrado en anulado
                    #                      self.anulado=True
                    return root + "/" + fichero

        return False
