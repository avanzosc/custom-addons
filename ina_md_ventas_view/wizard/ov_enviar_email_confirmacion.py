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
#
# from reportlab.lib.colors import black, red, gray, lightgrey, grey
# #import xmlrpclib
#
# import pytz,time
# from datetime import datetime,timedelta
# # Para poner puntuacion decimal, necesitamos re para reeemplazar
# import re
#
# from openerp.tools.translate import _
#
# from openerp import models, fields, api, exceptions
#
# import StringIO
# import base64
#
# ################### Para XLS  *****************
#
# #import xlsxwriter
#
# # para correo
# from smtplib import SMTP
# from email.MIMEMultipart import MIMEMultipart
# from email.MIMEText import MIMEText
#
# #para ADJUNTAR FICHEROS se utilizan las 2 siguientes librerias
# from email.MIMEBase import MIMEBase
# from email import encoders
# #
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
# class WizOvEnviarEmailConfirmacion(models.TransientModel):
#     _name = 'wiz.ov.enviar.email.confirmacion'
#     _description = 'Wizard para enviar OV por email confirmacion'
#
#     def default_email_user(self):
#
#         email=""
#         for u in self.env['res.users'].browse(self.env.user.id):
#            email = u.partner_id.email
#
#         return email
#
#     copia_a = fields.Text("Copia a", default=default_email_user )
#
#     cuerpo = fields.Text("Cuerpo", default=" " )
#     cuerpo_ing = fields.Text("Cuerpo", default=" " )
#
#     @api.model
#     def _dirty_check(self):
#         if self.env.context.get('active_model', '') == 'sale.order':
#             ids = self.env.context['active_ids']
#             if len(ids) < 1:
#                 raise exceptions.Warning(
#                     _('Tienes que seleccionar al menos 1 Pedido '))
#             fra_obj = self.env['sale.order']
#             context = dict(self._context or {})
#
#             sw=0
#             for d in fra_obj.browse(context.get('active_ids')) :
#                if d.partner_id is None:
#                     raise exceptions.Warning(
#                         _('Parece que en algun pedido falta el partner: %s!') %d.name )
#                if not d.email_contacto:
#                     raise exceptions.Warning(
#                         _('Este pedido no tiene email de contacto  %s!') %d.name )
#                w_email=d.email_contacto.strip()
#                we =w_email.find("@")
#
#                if we==-1:
#                     raise exceptions.Warning(
#                         _('Parece que no tiene email de contacto: %s!') %d.name )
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
#         res = super(WizOvEnviarEmailConfirmacion, self).fields_view_get(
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
#     @api.multi
#     def enviar_ov_email_confirmacion(self):
#
#         wizard_listar_ov_obj= self.env['wiz.listar.ov']
#
#         ids = self.env.context['active_ids']
#         if len(ids) < 1:
#                 raise exceptions.Warning(
#                     _('Tienes que seleccionar al menos 1 Pedido '))
#
#         active_ids= self.env['sale.order'].browse(self.env.context.get('active_ids'))
#
#         ov_ids= self.env['sale.order'].browse(self.env.context.get('active_ids'))
#
#         for ov in ov_ids:
#             wiz_ids = wizard_listar_ov_obj.search( [('id','>=', 0 )], limit=1)
#             wiz_ids.generar_pdf( ov )
#
#             self.enviar_correo_confirmacion(ov)
#             ov.write({'email_confir':True})
#
#     def enviar_correo_confirmacion(self,ov):
#         EnviarCorreo=SMTP(host="smtp.office365.com",port=587 )
#         EnviarCorreo.starttls()
#         EnviarCorreo.login("informes@inael.com","45-inael-2021" )
#
#         enviado_por=""
#         for u in self.env['res.users'].browse(self.env.user.id):
#            enviado_por = u.name.strip()
#
#         msg = MIMEMultipart()
#         nombre =ov.partner_id.name.strip().encode('utf-8')
#
#         asunto0 = " INAEL-Confirmacion de Venta ".strip().decode('utf-8')
#         asunto = asunto0 + " " + ov.name.strip()
#
#         msg["Subject"] = asunto
#
#         enviar_a0 = (ov.email_contacto + ", " + self.copia_a )
#         enviar_a = enviar_a0.encode('utf-8')
#
#         w_email = self.default_email_user()
#         msg["From"] = w_email
#         msg["To"] = enviar_a
#
#         mensaje = ""
#         mensaje +="Estimado cliente,"+ "<br><br>"
#         mensaje += "Adjuntamos la orden de venta " + ov.name.strip() + " "
#         mensaje += "de su pedido con los plazos planificados de entrega, asi como las condiciones generales de venta y garantia."
#         mensaje += "<br><br>"
#
#         mensaje += "Un cordial saludo" + "<br>"
#         mensaje += enviado_por
#
#         mensaje += "<br><br>"
#         mensaje += "<h3>" + "INAEL ELECTRICAL SYSTEMS, S.A." + "</h3>"
#
# #    ################  PARA ADJUNTAR FICHEROS   ########################################
# #    adjuntamos fichero de texto pero puede ser cualquer tipo de archivo
# #    #cargamos el archivo a adjuntar
#
#         w_usuario=(self.env.user.login).strip()
#         fichero_name= '/tmp/ov' +"_" + w_usuario +'.pdf'
#         destino = fichero_name
#         fichero = ov.name.strip() + ".pdf"
# #       destino +=fichero
#
#         fp = open(destino,'rb')
#
#         adjunto = MIMEBase('application', 'pdf')
# #    lo insertamos en una variable
#         adjunto.set_payload(fp.read())
#         fp.close()
# #    lo encriptamos en base64 para enviarlo
#         encoders.encode_base64(adjunto)
# #    agregamos una cabecera y le damos un nombre al archivo que adjuntamos puede ser el mismo u otro
#         adjunto.add_header('Content-Disposition', 'attachment', filename=fichero)
#
# #    ################  ADJUNTAR un SEGUNDO FICHERO #####################################
#         fichero_name = '/opt/logos/condiciones_venta.pdf'
#         destino = fichero_name
#         fichero = "condiciones_venta.pdf"
#         fp = open(destino,'rb')
#         adjunto2 = MIMEBase('application', 'pdf')
# #    lo insertamos en una variable
#         adjunto2.set_payload(fp.read())
#         fp.close()
# #    lo encriptamos en base64 para enviarlo
#         encoders.encode_base64(adjunto2)
# #    agregamos una cabecera y le damos un nombre al archivo que adjuntamos puede ser el mismo u otro
#         adjunto2.add_header('Content-Disposition', 'attachment', filename=fichero)
#
# #    ################  ADJUNTAR un TERCER FICHERO #####################################
#         fichero_name = '/opt/logos/garantia.pdf'
#         destino = fichero_name
#         fichero = "garantia.pdf"
#         fp = open(destino,'rb')
#         adjunto3 = MIMEBase('application', 'pdf')
# #    lo insertamos en una variable
#         adjunto3.set_payload(fp.read())
#         fp.close()
# #    lo encriptamos en base64 para enviarlo
#         encoders.encode_base64(adjunto3)
# #    agregamos una cabecera y le damos un nombre al archivo que adjuntamos puede ser el mismo u otro
#         adjunto3.add_header('Content-Disposition', 'attachment', filename=fichero)
# #    ################  PARA ADJUNTAR FICHEROS   ########################################
#
#         mensaje.decode('utf-8')
# #       body = MIMEText(mensaje, 'plain')
#         body = MIMEText(mensaje, 'html')
#         msg.attach(body)
#
# #    *** adjuntamos al mensaje los adjuntos   *****
#         msg.attach(adjunto)
#         msg.attach(adjunto2)
#         msg.attach(adjunto3)
#
# #       print msg.as_string()
#
#
#         EnviarCorreo.sendmail(msg["From"], msg["To"].split(",") , msg.as_string())
#
#         EnviarCorreo.quit()
#         EnviarCorreo.close()
#
