# Migracion v18: fichero v10 comentado (no se carga).
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# #
# #    OpenERP, Open Source Management Solution
# #    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
# #
# #    This program is free software: you can redistribute it and/or modify
# #    it under the terms of the GNU Affero General Public License as
# #    published by the Free Software Foundation, either version 3 of the
# #    License, or (at your option) any later version.
# #
# #    This program is distributed in the hope that it will be useful,
# #    but WITHOUT ANY WARRANTY; without even the implied warranty of
# #    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# #    GNU Affero General Public License for more details.
# #
# #    You should have received a copy of the GNU Affero General Public License
# #    along with this program.  If not, see <http://www.gnu.org/licenses/>.
# #
# ##############################################################################
#
# from openerp import models, fields, api, exceptions, _
# from openerp.tools.translate import _
# from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
#
#
# # Para ejecutar comandos del sistema
# import subprocess, shlex, os
#
# # Para hacer PDF
# # y tambien para Codigo de Barras
# from reportlab.pdfgen.canvas import Canvas
# from reportlab.platypus import Paragraph, Frame
# from reportlab.lib.units import mm
# from reportlab.lib.styles import getSampleStyleSheet
# from reportlab.lib.utils import ImageReader
#
# from reportlab.graphics.barcode import code128, qr
# from reportlab.graphics.barcode import eanbc, usps
# from reportlab.graphics.shapes import Drawing
# from reportlab.platypus import Flowable
# from reportlab.graphics import renderPDF
#
# from reportlab.platypus import SimpleDocTemplate
# from reportlab.lib.pagesizes import A4
# from reportlab.platypus import Image
# from reportlab.platypus import Spacer
# from reportlab.lib.colors import HexColor
# from reportlab.lib.colors import black, red, gray, lightgrey, grey, blue
# #import xmlrpclib
#
# import pytz,time
# from datetime import datetime,timedelta
# # Para poner puntuacion decimal, necesitamos re para reeemplazar
# import re
#
#
# import StringIO
# import base64
#
#
# class QRFlowable(Flowable):
#     # usage :
#     # story.append(QRFlowable("http://google.fr"))
#     def __init__(self, qr_value):
#         # init and store rendering value
#         Flowable.__init__(self)
#         self.qr_value = qr_value
#
#     def wrap(self, availWidth, availHeight):
#         # optionnal, here I ask for the biggest square available
#         self.width = self.height = min(availWidth, availHeight)
#         self.width=60
#         self.height=60
#         return self.width, self.height
#
#     def draw(self):
#         # here standard and documented QrCodeWidget usage on
#         # Flowable canva
#         qr_code = qr.QrCodeWidget(self.qr_value)
#         bounds = qr_code.getBounds()
#         qr_width = bounds[2] - bounds[0]
#         qr_height = bounds[3] - bounds[1]
#         w = float(self.width)
#         d = Drawing(w, w, transform=[w/qr_width, 0, 0, w/qr_height, 0, 0])
#         d.add(qr_code)
#         renderPDF.draw(d, self.canv, 0, 0)
#
#
# class WizProyectoListarCoste(models.TransientModel):
#
#     _name = 'wiz.proyecto.listar.coste'
#     _description = 'Listar Coste Proyecto'
#
#     #name=fields.Char(string='Descripcion',readonly="True")
#    #name=fields.Char(string='Descripcion',readonly="True")
#     tipo_coste = fields.Selection([('primernivel','primer nivel'),('multinivel','multinivel') ],
#         string='Tipo de coste', required=True,default='primernivel' )
#
#     name = fields.Char('File Name', readonly=True)
#     data = fields.Binary('File', readonly=True)
#     state = fields.Selection([('choose', 'choose'), ('get', 'get')], default='choose')
#
#     tiempos = fields.Boolean("Calcular con tiempos reales",default=False,help="Si no se marca, se pondran tiempos estimados en el calculo real" )
#
#     @api.model
#     def _dirty_check(self):
#         ids = self.env.context['active_ids']
#         if len(ids) > 1:
#                 raise exceptions.Warning(
#                     _('Tienes que seleccionar solamente 1 proyecto '))
#
#
#         return {}
#
#     @api.model
#     def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
#                         submenu=False):
#         """Changes the view dynamically
#          @param self: The object pointer.
#          @param cr: A database cursor
#          @param uid: ID of the user currently logged in
#          @param context: A standard dictionary
#          @return: New arch of view.
#         """
#         res = super(WizProyectoListarCoste, self).fields_view_get(
#             view_id=view_id, view_type=view_type, toolbar=toolbar,
#             submenu=False)
#         self._dirty_check()
#         return res
#
#
#     def _puntuacion(self,cadena):
#
#        reemplazo = { ',' : '.', '.' : ',' }
#        nuevo = re.compile("(%s)" % "|".join(map(re.escape, reemplazo.keys())))
#        return nuevo.sub(lambda x: str(reemplazo[x.string[x.start() :x.end()]]), cadena)
#
#     def add_to_format(self,existing_format, dict_of_properties, workbook):
#         """Give a format you want to extend and a dict of the properties you want to
#         extend it with, and you get them returned in a single format"""
#         new_dict={}
#         for key, value in existing_format.__dict__.iteritems():
#             if (value != 0) and (value != {}) and (value != None):
#                 new_dict[key]=value
#         del new_dict['escapes']
#
#         return(workbook.add_format(dict(new_dict.items() + dict_of_properties.items())))
#
#
#
# # *******************************************
#
#     @api.multi
#     def export_pdf(self):
#
#
#         this = self[0]
#
#         self.generar_pdf()
#
#         w_usuario=(self.env.user.login).strip()
#         fichero_name= '/tmp/coste_proyec' +"_" + w_usuario +'.pdf'
#
#         fname = 'coste_proyecto.pdf'
#         modelo="wiz.proyecto.listar.coste"
#         fichero_salida=fichero_name
#         file_point = open(fichero_salida, 'rb')
#         file_data = base64.encodestring(file_point.read())
#         file_point.close()
#         this.write({'state': 'get', 'data': file_data, 'name': fname})
#
#
#         return {
#             'type': 'ir.actions.act_window',
#             'res_model': modelo,
#             'view_mode': 'form',
#             'view_type': 'form',
#             'res_id': this.id,
#             'views': [(False, 'form')],
#             'target': 'new',
#         }
#
#
#     def generar_pdf(self ):
#
#         w_usuario=(self.env.user.login).strip()
#         fichero_name= '/tmp/coste_proyec' +"_" + w_usuario +'.pdf'
#
# #       fichero= (fichero_name)
#         fichero= Canvas(fichero_name)
#         story=[]
#
# # Estos de Hoja
#         estiloHoja = getSampleStyleSheet()
#         estiloN = estiloHoja['Normal']
#         estiloH = estiloHoja['BodyText']
#
#         ancho=105*mm
#         alto=107 # sale de 37*mm pero pongo 107 que parece mas exacto
#         papel_alto=297*mm
#         papel_ancho=210*mm
#         inicio=papel_alto-alto
#         x=2*mm
#         y=inicio
#
#         logo3 = ImageReader('/opt/logos/Hoja_Inael.png')
#
#         lado=1
#         story=[]
#         story2=[]
#
#         active_ids=self.env.context.get('active_ids',[])
#
#         fichero.drawImage(logo3,0, 0, width=593, height=843) # en 580 tenia 600
#
#         fichero.setLineWidth(1)
#
#         for p in self.env['proyecto.order'].browse(self.env.context.get('active_ids')):
#             w_coste_total = w_coste_producto = 0
#             linea = 264
#             fichero.setFillColor(black)
#             fichero.setFont("Helvetica-Bold",12)
#             w_proy="Coste del proyecto " + p.name.strip()
#             fichero.drawString(6*mm,linea*mm, w_proy )
#
#             tz=pytz.timezone("Europe/Madrid")
#             fec0=fields.datetime.now(tz)
#             fec=str(fec0)
#             fecha_hoy=fec[8:10]+"/"+fec[5:7]+"/"+fec[0:4]
#
#             fichero.setFont("Helvetica-Bold", 7)
#             fichero.setFillColor(black)
#             wfec =fecha_hoy
#             fichero.drawString(145*mm,linea*mm, wfec )
#
#             linea -= 8
#
#             fichero.setFillColor(black)
#             fichero.setLineWidth(1)
#             fichero.line(4*mm,linea*mm,190*mm,linea*mm)
#             linea-= 3
#             fichero.setFont("Helvetica",7)
#             fichero.setFillColor(red)
#             fichero.drawString(5*mm,linea*mm, "Referencia")
#             fichero.drawString(35*mm,linea*mm, "Descripción")
#             fichero.drawString(134*mm,linea*mm, "Cantidad")
#             fichero.drawString(150*mm,linea*mm, "Coste Estandar")
#             fichero.drawString(170*mm,linea*mm, "Importe Coste")
#             linea-= 3
#             linea2 = linea + 6
#             fichero.setFillColor(black)
#             fichero.setLineWidth(1)
#             fichero.line(4*mm,linea*mm,190*mm,linea*mm)
#             fichero.line(4*mm,linea2*mm,4*mm,linea*mm)
#             fichero.line(34*mm,linea2*mm,34*mm,linea*mm)
#             fichero.line(129*mm,linea2*mm,129*mm,linea*mm)
#             fichero.line(146*mm,linea2*mm,146*mm,linea*mm)
#             fichero.line(169*mm,linea2*mm,169*mm,linea*mm)
#             fichero.line(190*mm,linea2*mm,190*mm,linea*mm)
#
#             sw=True
#
#             for f  in p.line_final_ids :
#               linea -=4
#
#               if w_coste_producto >0:
#                  fichero.setFont("Helvetica-Bold",6)
#                  fichero.drawString(141*mm,linea*mm, "Coste....")
#                  s_n = self._puntuacion( str("{:,.2f}".format( w_coste_total ) ) )
#                  fichero.drawRightString(184*mm,linea*mm, s_n)
#                  w_coste_producto = 0
#                  linea -=4
#
#               fichero.setFont("Helvetica",6)
#               fichero.drawString(8*mm,linea*mm, f.product_id.default_code)
#               fichero.drawString(40*mm,linea*mm, f.product_id.name )
#               w_coste_producto = 0
#               for p in f.product_id.bom_ids.bom_line_ids:
#                 linea -=4
#
#                 if len(p.product_id.default_code)>16:
#                    fichero.setFont("Helvetica",4)
#                 else:
#                    fichero.setFont("Helvetica",6)
#                 fichero.drawString(6*mm,linea*mm, p.product_id.default_code)
#                 fichero.setFont("Helvetica",6)
#                 fichero.drawString(35*mm,linea*mm, p.product_id.name[:60] )
#                 fichero.setFont("Helvetica",7)
#
#                 w_can = p.product_qty  if p.product_qty else 0
#                 s_n = self._puntuacion( str("{:,.2f}".format( w_can ) ) )
#                 fichero.drawRightString(143*mm,linea*mm, s_n)
#
# #               w_pre = p.product_id.standard_price if p.product_id.standard_price else 0
#                 w_pre = p.product_id.product_tmpl_id.costes_id.coste_estandar if p.product_id.product_tmpl_id.costes_id.coste_estandar else 0
#                 s_n = self._puntuacion( str("{:,.2f}".format( w_pre ) ) )
#                 fichero.drawRightString(166*mm,linea*mm, s_n)
#
#                 w_cos = w_can * w_pre
#                 s_n = self._puntuacion( str("{:,.2f}".format( w_cos ) ) )
#                 fichero.drawRightString(185*mm,linea*mm, s_n)
#
#                 w_coste_producto += w_cos
#                 w_coste_total += w_cos
#
#                 linea-=1
#                 fichero.setStrokeColor(lightgrey)
#
#                 fichero.line(4*mm,linea*mm,190*mm,linea*mm)
#                 fichero.line(4*mm,linea*mm,4*mm, (linea+5)*mm)
#                 fichero.line(34*mm,linea*mm,34*mm, (linea+5)*mm)
#                 fichero.line(129*mm,linea*mm,129*mm, (linea+5)*mm)
#                 fichero.line(146*mm,linea*mm,146*mm,(linea+5)*mm)
#                 fichero.line(169*mm,linea*mm,169*mm,(linea+5)*mm)
#                 fichero.line(190*mm,linea*mm,190*mm,(linea+5)*mm)
#
#                 fichero.setStrokeColor(black)
#
# # salto de pagina  y  Cabecera
#                 if linea<=25:
#                    self.cabecera(fichero)
#                    linea=260
# ########## Listo final
#
#         linea -= 6
#         fichero.setFont("Helvetica-Bold",6)
#
#         fichero.drawString(141*mm,linea*mm, "Coste....")
#         s_n = self._puntuacion( str("{:,.2f}".format( w_coste_producto ) ) )
#         fichero.drawRightString(184*mm,linea*mm, s_n)
#         linea -=5
#         fichero.setFont("Helvetica-Bold",7)
#         fichero.drawString(141*mm,linea*mm, "Coste Total .....")
#         s_n = self._puntuacion( str("{:,.2f}".format( w_coste_total ) ) )
#         fichero.drawRightString(184*mm,linea*mm, s_n)
#
#         fichero.showPage()
#
#         fichero.save()
#
# # ******************* FINAL *************************************
#
#     def cabecera(self,fichero):
#
#         fichero.showPage()
#
#         logo3 = ImageReader('/opt/logos/Hoja_Inael.png')
#         fichero.drawImage(logo3,0, 0, width=593, height=843) # en 580 tenia 600
#
#         linea = 267
#         fichero.line(4*mm,linea*mm,190*mm,linea*mm)
#         fichero.setFont("Helvetica",7)
#         linea = 264
#         fichero.setFillColor(red)
#         fichero.drawString(5*mm,linea*mm, "Referencia")
#         fichero.drawString(35*mm,linea*mm, "Descripción")
#         fichero.drawString(134*mm,linea*mm, "Cantidad")
#         fichero.drawString(150*mm,linea*mm, "Coste Estandar")
#         fichero.drawString(170*mm,linea*mm, "Importe Coste")
#         linea-= 3
#         linea2 = linea + 6
#         fichero.setFillColor(black)
#         fichero.setLineWidth(1)
#
#         fichero.line(4*mm,linea*mm,190*mm,linea*mm)
#         fichero.line(4*mm,linea2*mm,4*mm,linea*mm)
#         fichero.line(34*mm,linea2*mm,34*mm,linea*mm)
#         fichero.line(114*mm,linea2*mm,114*mm,linea*mm)
#         fichero.line(139*mm,linea2*mm,139*mm,linea*mm)
#         fichero.line(169*mm,linea2*mm,169*mm,linea*mm)
#         fichero.line(190*mm,linea2*mm,190*mm,linea*mm)
