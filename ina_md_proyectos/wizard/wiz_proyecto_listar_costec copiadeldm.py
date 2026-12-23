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
#         self.generar_xls()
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
#
#     def generar_xls(self ):
#
#         w_usuario=(self.env.user.login).strip()
#         fichero_name= '/tmp/fusibles' +"_" + w_usuario +'.pdf'
#
# #       fichero= (fichero_name)
#         fichero= Canvas(fichero_name)
#         story=[]
#
#     @api.multi
#     def export_xls(self):
#
#         this = self[0]
#
#         active_ids=self.env.context.get('active_ids',[])
#         modelo=self.env.context.get('active_model',[])
#         if len(active_ids)>1:
#            raise exceptions.Warning(_("Debes marcar solamente 1 producto para el listado"))
#
#
#         if modelo=="product.template":
#            product_id=self.env['product.template'].browse(self.env.context.get('active_ids'))
#            for p in product_id:
#                if p.bom_ids:
#                   mrp_bom_id=self.env['mrp.bom'].browse(p.bom_ids.id )
#
#
#         w_usuario=(self.env.user.login).strip()
#         fichero_name= '/tmp/exis' +"_" + w_usuario +'.xlsx'
#
#         libro= xlsxwriter.Workbook(fichero_name)
#         hoja = libro.add_worksheet('Coste')
#         #hoja2= libro.add_worksheet('Tiempos')
#
#
# # ******************* INICIO EXCEL *********************************
#         hoja.set_landscape()
#         #hoja2.set_landscape()
#
# # --- ANCHOS DE COLUMNAS
#         hoja.set_column('A:A',5)
#         hoja.set_column('B:B',11)
#         hoja.set_column('C:C',30)
#         hoja.set_column('D:D',8)
#         hoja.set_column('E:E',4)
#         hoja.set_column('F:F',10)
#         hoja.set_column('G:G',10)
#         hoja.set_column('H:H',10)
#         hoja.set_column('I:I',10)
#         hoja.set_column('J:J',1)
#         hoja.set_column('K:K',8)
#         hoja.set_column('L:L',10)
#         hoja.set_column('M:M',1)
#         hoja.set_column('N:N',7)
#         hoja.set_column('O:O',10)
#         hoja.set_column('P:P',6)
#
# # Example of how to use Python and the XlsxWriter module to write
# # --- FORMATOS -----------------------------------
#         formato=libro.add_format()
#         formato.set_border(1)
#         formato.set_font_size(10)
#
#         formato_left=libro.add_format()
#         formato_left.set_border(1)
#         formato_left.set_align('left')
#         formato_left.set_font_size(10)
#
#         formato_bold=libro.add_format()
#         formato_bold.set_border(1)
#
#         formato_9_obser=libro.add_format()
#         formato_9_obser.set_font_size(9)
#         formato_9_obser.set_font_color('#F53020')
#         formato_9_obser.set_bold()
#
#         formato_numerico=libro.add_format()
#         formato_numerico.set_num_format('#,##0.00')
#         formato_numerico.set_border(1)
#         formato_numerico.set_font_size(10)
#
#         formato_numerico4=libro.add_format()
#         formato_numerico4.set_num_format('#,##0.0000')
#         formato_numerico4.set_border(1)
#         formato_numerico4.set_font_size(10)
#
#
#         formato_numerico_bold=libro.add_format()
#         formato_numerico_bold.set_num_format('#,##0.00')
#         formato_numerico_bold.set_border(1)
#         formato_numerico_bold.set_bold()
#         formato_numerico_bold.set_font_size(10)
#
#         formato_numerico_bold4=libro.add_format()
#         formato_numerico_bold4.set_num_format('#,##0.0000')
#         formato_numerico_bold4.set_border(1)
#         formato_numerico_bold4.set_bold()
#         formato_numerico_bold4.set_font_size(10)
#
#         formato_numerico4_bold=libro.add_format()
#         formato_numerico4_bold.set_num_format('#,##0.0000')
#         formato_numerico4_bold.set_border(1)
#         formato_numerico4_bold.set_bold()
#         formato_numerico4_bold.set_font_size(10)
#
#         formato_numerico_rojo=libro.add_format()
#         formato_numerico_rojo.set_num_format('#,##0.00')
#         formato_numerico_rojo.set_border(1)
#         formato_numerico_rojo.set_bold()
#         formato_numerico_rojo.set_bg_color('#F24F4F')
#         formato_numerico_rojo.set_font_size(10)
#
#         formato_numerico_verde=libro.add_format()
#         formato_numerico_verde.set_num_format('#,##0.00')
#         formato_numerico_verde.set_border(1)
#         formato_numerico_verde.set_bold()
#         formato_numerico_verde.set_bg_color('#5BAB48')
#         formato_numerico_verde.set_font_size(10)
#
#         formato_numerico_naran=libro.add_format()
#         formato_numerico_naran.set_num_format('#,##0.00')
#         formato_numerico_naran.set_border(1)
#         formato_numerico_naran.set_bold()
#         formato_numerico_naran.set_bg_color('#F79A57')
#         formato_numerico_naran.set_font_size(10)
#
#         formato_12=libro.add_format()
#         formato_12.set_bold()
#         formato_12.set_border(1)
#         formato_12.set_font_size(12)
#
#         formato_14=libro.add_format()
#         formato_14.set_bold()
#         formato_14.set_font_size(14)
#
#         formato_titulo=libro.add_format()
#         formato_titulo.set_align('center')
#         formato_titulo.set_align('vjustify')
#         formato_titulo.set_border(1)
#         formato_titulo.set_bold()
#         formato_titulo.set_bg_color('#D0E7ED')
#         formato_titulo.set_font_size(10)
#
#         formato_titulo_rojo=libro.add_format()
#         formato_titulo_rojo.set_align('center')
#         formato_titulo_rojo.set_align('vjustify')
#         formato_titulo_rojo.set_border(1)
#         formato_titulo_rojo.set_bold()
#         formato_titulo_rojo.set_bg_color('#F79985')
#         formato_titulo_rojo.set_font_size(10)
#
#         formato_titulo_verde=libro.add_format()
#         formato_titulo_verde.set_align('center')
#         formato_titulo_verde.set_align('vjustify')
#         formato_titulo_verde.set_border(1)
#         formato_titulo_verde.set_bold()
#         formato_titulo_verde.set_bg_color('#81CA78')
#         formato_titulo_verde.set_font_size(10)
#
#         formato_titulo_g1=libro.add_format()
#         formato_titulo_g1.set_align('center')
#         formato_titulo_g1.set_align('vjustify')
#         formato_titulo_g1.set_border(1)
#         formato_titulo_g1.set_bold()
#         formato_titulo_g1.set_bg_color('#CFCAC9')
#         formato_titulo_g1.set_font_size(10)
#
#         formato_titulo_g2=libro.add_format()
#         formato_titulo_g2.set_align('center')
#         formato_titulo_g2.set_align('vjustify')
#         formato_titulo_g2.set_border(1)
#         formato_titulo_g2.set_bold()
#         formato_titulo_g2.set_bg_color('#ECE5B2')
#         formato_titulo_g2.set_font_size(10)
#
#
#         formato_pie1=libro.add_format()
#         formato_pie1.set_align('justify')
#         formato_pie1.set_align('bottom')
#         formato_pie1.set_border(1)
#         formato_pie1.set_bold()
#         formato_pie1.set_bg_color('#D4D9DB')
#
#         formato_pie2=libro.add_format()
#         formato_pie2.set_align('right')
#         formato_pie2.set_align('bottom')
#         formato_pie2.set_border(1)
#         formato_pie2.set_bold()
#         formato_pie2.set_font_size(12)
#         formato_pie2.set_bg_color('#D4D9DB')
#
#         formato_pie2_num=libro.add_format()
#         formato_pie2_num.set_align('right')
#         formato_pie2_num.set_align('bottom')
#         formato_pie2_num.set_border(1)
#         formato_pie2_num.set_bold()
#         formato_pie2_num.set_font_size(12)
#         formato_pie2_num.set_num_format('#,##0.00')
#         formato_pie2_num.set_bg_color('#D4D9DB')
#         merge_format = libro.add_format({'align': 'right','valign': 'bottom', 'bold':1, 'border': 1})
#         merge_format2 = libro.add_format({'align': 'right', 'valign': 'bottom', 'bold':1, 'border': 0})
#         merge_format3 = libro.add_format({'align': 'right', 'valign': 'bottom', 'bold':1, 'border': 0, 'font_size':12, 'bg_color':'#BFF594' })
#         merge_format4 = libro.add_format({'align': 'right', 'valign': 'bottom', 'bold':1, 'border': 1, 'font_size':12, 'bg_color':'#D4D9DB' })
#         merge_format5 = libro.add_format({'align': 'center', 'valign': 'bottom', 'bold':1, 'border': 0, 'font_size':12, 'bg_color':'#F5A592' })
#         merge_format6 = libro.add_format({'align': 'left', 'valign': 'bottom', 'bold':1, 'border': 0, 'font_size':9, 'bg_color':'#F5F593' })
#
# # --- CABECERA -----------------------------------------
#         tz=pytz.timezone("Europe/Madrid")
# #  funcion fields.datetime de openerp
#         fec0=fields.datetime.now(tz)
#         fec=str(fec0)
#         fecha_hoy=fec[8:10]+"/"+fec[5:7]+"/"+fec[0:4]+" "+fec[11:16]
#
#         hoja.set_row(0,21.75)
#         hoja.insert_image('A1', '/opt/logos/inael.png',{'x_scale': 1.0, 'y_scale': 1.0} )
#
#         hoja.write('D1', fecha_hoy)
# # --- TITULO -----------------------------------------
#         titulo='Coste Estructura Primer Nivel '
#         if self.tipo_coste=="multinivel":
#            titulo='Coste Estructura Multinivel '
#
#         hoja.set_row(1,30)
#         hoja.write(1,0,titulo,formato_14)
#
#         #hoja2.set_row(0,21.75)
#         #hoja2.insert_image('A1', '/opt/logos/inael.png',{'x_scale': 1.0, 'y_scale': 1.0} )
#
#         #hoja2.write('D1', fecha_hoy)
# # --- TITULO -----------------------------------------
#         #titulo='Tiempos Estructura Multinivel '
#         #hoja2.set_row(1,30)
#         #hoja2.write(1,0,titulo,formato_14)
#
#         for refer in mrp_bom_id:
#             #wpcoste=refer.product_id.coste_estandar
#             sql="select coste_estandar coste from product_costes where product_id=%s" %(refer.product_id.id)
#             self.env.cr.execute(sql)
#             res= self.env.cr.dictfetchall()
#             wpcoste=0
#             for r in res:
#                 wpcoste=r['coste']
#             if wpcoste is None:
#                wpcoste=0
#
#             wpmedio=refer.product_tmpl_id.standard_price
#             if wpmedio is None:
#                wpmedio=0
#
#             wpobjetivo=0
#             self.padre=refer.product_tmpl_id.id
#             wpadre=refer.routing_id.id
#
# # ---- CABECERA   Hoja COSTE
#             titulo0=refer.product_tmpl_id.name
#             titulo =titulo0.encode('utf-8')
#             titulo =titulo.decode('utf-8')
#             hoja.write(3, 1, 'Producto:', formato )
#             hoja.write(3, 2, titulo , formato )
#
#             titulo0=refer.product_tmpl_id.default_code
#             titulo =titulo0.encode('utf-8')
#             titulo =titulo.decode('utf-8')
#             wreferen_padre=titulo
#             hoja.write(4, 1, 'Ref:', formato )
#             hoja.write(4, 2, titulo , formato_12 )
#
#             hoja.write(4, 5, 'Cantidad LdM:', formato )
#             hoja.write(4, 6, refer.product_qty, formato_12 )
#
#             hoja.set_row(7,31)
#
#             hoja.write(7, 0, 'Nivel  ',formato_titulo )
#             hoja.write(7, 1, 'Referencia',formato_titulo )
#             hoja.write(7, 2, 'Descripcion',formato_titulo )
#             hoja.write(7, 3, 'Cantidad' ,formato_titulo)
#             hoja.write(7, 4, 'ud' ,formato_titulo)
#             hoja.write(7, 5, 'Coste Estandar',formato_titulo_g1)
#             hoja.write(7, 6, 'Importe Coste',formato_titulo_g1)
#             hoja.write(7, 7, 'Precio Medio',formato_titulo_g2)
#             hoja.write(7, 8, 'Importe Medio',formato_titulo_g2)
#             hoja.write(7,10, 'Tiempo Estimado',formato_titulo_verde )
#             hoja.write(7,11, 'Coste Tiempo Est. ',formato_titulo_verde )
#             hoja.write(7,13, 'Tiempo Real',formato_titulo_rojo )
#             hoja.write(7,14, 'Coste Tiempo Real',formato_titulo_rojo )
#             hoja.write(7,15, 'Difer.',formato_titulo_rojo )
#
# # ---- CABECERA   Hoja TIEMPOS
#             titulo0=refer.product_tmpl_id.name
#             titulo =titulo0.encode('utf-8')
#             titulo =titulo.decode('utf-8')
#             titulo0=refer.product_tmpl_id.default_code
#             titulo =titulo0.encode('utf-8')
#             titulo =titulo.decode('utf-8')
#
#
# # --*********************** Grabo la Hoja 2 de TIEMPOS -----
#         line=7
#
#         self.posicion=0
#         hijos=self.get_hijos(refer.bom_line_ids)
#
#         wtotal_tiempos_padre_estimado=0.0
#         wtotal_tiempos_padre_real=0.0
#         wtiempo=0
#
# # sumo la subcontratacion, si es que tiene
#         wtotal_subcon_padre_estimado = 0.0
#         for sub in refer.product_tmpl_id.subcontrata_id:
#             wtotal_subcon_padre_estimado += sub.precio_partner * sub.factor_subcon
#
#
# #  ** TIEMPO del padre
#         for opera in self.env['mrp.routing.workcenter'].search( [('routing_id','=',wpadre ) ] ):
#             line+=1
#             whref=refer.product_tmpl_id.default_code
#             whijo=refer.product_tmpl_id.name
#             wlevel="Padre"
#
#             wcentro=opera.workcenter_id.name
#             wtiempo=opera.time_cycle_manual
#             wprecio_hora=opera.workcenter_id.costs_hour / 60
#             wtotal_estimado=wtiempo*wprecio_hora
#             wtotal_tiempos_padre_estimado+=wtotal_estimado
#             fecha_ini =(datetime.now() - timedelta(days=(365))).strftime('%Y-%m-%d')
#
#             fecha_ini = "2020-01-01"
#             wcant_ot=0
#             sql="select a.id aid, sum(a.qty_produced) cant\
#                      from mrp_workorder a,mrp_production b \
#                      where b.id=a.production_id \
#                        and b.product_id=%s \
#                        and b.date_planned_start>='%s' \
#                        and b.state='%s' group by aid order by aid DESC limit 5" %(refer.product_tmpl_id.id, fecha_ini , 'done')
#             self.env.cr.execute(sql)
#             res= self.env.cr.dictfetchall()
#             wminutos=0
# # SUSTITUIR LO ANTERIOR Y LO SIGUIENTE POR:
# #  select tiempo_real from mrp_production where product_id=%s and b.date_planned_start= ..... resto como el anterior con el limit 5
# #
#
#             for r in res:
#                 wid_ot=r['aid']
#                 wcant_ot=r['cant']
#                 sql2="select sum(duration) tiempo from mrp_workcenter_productivity \
#                      where workorder_id=%s limit 1" %(wid_ot)
#                 self.env.cr.execute(sql2)
#                 res2= self.env.cr.dictfetchall()
#                 for s in res2:
#                     wmin=s['tiempo']
#                     if wmin is None:
#                        wmin=0
#                     wminutos += wmin / wcant_ot
#
#             werror=""
#             if wminutos:
#                wtotal_tiempos_padre_real+=wminutos * wprecio_hora
#             else:
#                wminutos=wtiempo
#                werror="-No tiene OFs se pone el estimado"
#                wtotal_tiempos_padre_real+=wtotal_estimado
#
#
# # --*********************** Grabo la Hoja 1 de COSTES -----
#         line = 7
#
#
#         wcoste_total=0.0
#         wmedio_total=0.0
#         wobjetivo_total=0.0
#         wreal_total=0.0
#         wtiempos_total=0.0
#
#         dicc_importe=self.PonerImporNivel(hijos)
#
#         sw=0
#         for linea in hijos:
#             if sw==0:   # el primero [0] es el padre
#                sw=1
#                continue
#             line+=1
#
#             whid =linea['hid']
#             whref=linea['href']
#             whijo=linea['hijo']
#             wlevel=linea['nivel']
#             wposic=linea['posic']
#
#             whref=("  "*wlevel)+whref
#             wnivel=(" "*wlevel)+str(wlevel)
#
#             wcan=linea['hcan']
#             wtipo=linea['tipo']
#
#             wtiempo_tiempo=linea['tiempo']
#             wtiempo_coste =linea['tiempo_coste']
#             wmedio=linea['pmedio']
#             if wmedio is None:
#                wmedio=0
#
#             #wcoste=linea['hcoste']
#             sql="select coste_estandar coste \
#             from product_costes where product_id=%s" %(whid)
#             self.env.cr.execute(sql)
#             res= self.env.cr.dictfetchall()
#             wcoste=0
#             for r in res:
#                wcoste=r['coste']
#             if wcoste is None:
#                wcoste=0
#             if wmedio is None:
#                wmedio=0
#
#             wimporte_coste=round(wcan*wcoste,4)
#             wimporte_medio=round(wcan*wmedio,4)
#
#             wimporte_real=dicc_importe.get(wposic)
#             wimporte_real = round(wimporte_real,2)
#
#             werror=""
#
#             wcoste_medio_real = wtiempo_medio_real = 0
#             if wtipo in ("fabricado", "subcontratado", "corte"):
#               if wtiempo_tiempo:
#                  wprecio_hora=wtiempo_coste / wtiempo_tiempo
#               else:
#                  wprecio_hora=0
#
#               fecha_ini = "2019-01-01"
#
#               wcant_ot=0
#               sql="select a.id aid, sum(a.qty_produced) cant\
#                      from mrp_workorder a,mrp_production b \
#                      where b.id=a.production_id \
#                        and b.product_id=%s \
#                        and b.date_planned_start>='%s' \
#                        and b.state='%s' group by aid order by aid DESC limit 5" %(whid,fecha_ini , 'done')
#               self.env.cr.execute(sql)
#               res= self.env.cr.dictfetchall()
#               wminutos=0
#               suma_de_ofs=0
#               for r in res:
#                   suma_de_ofs +=1
#                   wid_ot=r['aid']
#                   wcant_ot=r['cant']
#                   sql2="select sum(duration) tiempo from mrp_workcenter_productivity \
#                      where workorder_id=%s limit 1" %(wid_ot)
#                   self.env.cr.execute(sql2)
#                   res2= self.env.cr.dictfetchall()
#                     #print sql2
#                   for s in res2:
#                       wmin=s['tiempo']
#                       if wmin is None:
#                          wmin=0
#                       wminutos += wmin / wcant_ot
#
#               werror=""
#               if suma_de_ofs:
#                  wminutos=wminutos / suma_de_ofs
#                  wtiempo_medio_real = wminutos
#                  wcoste_medio_real = wminutos * wprecio_hora
#               else:
#                  wminutos=wtiempo
#                  werror="-No tiene OFs se pone el estimado"
#                  wcoste_medio_real =wtiempo_coste
#                  wtiempo_medio_real = wtiempo_tiempo
#
#             if wlevel==1:
#                wcoste_total +=wimporte_coste
#                wmedio_total +=wimporte_medio
#                #wreal_total+=wimporte_real
#
#             hoja.write(line, 0, wnivel,formato_left)
#             hoja.write(line, 1, whref,formato)
#             hoja.write(line, 2, whijo,formato)
#             hoja.write(line, 3, wcan,formato_numerico)
#             hoja.write(line, 4, linea['hud'],formato)
#             hoja.write(line, 5, wcoste,formato_numerico4)
#             hoja.write(line, 6, wimporte_coste,formato_numerico4)
#             hoja.write(line, 7, wmedio,formato_numerico4)
#             hoja.write(line, 8, wimporte_medio,formato_numerico4)
#
#             if wtiempo_coste>0 or wtiempo_tiempo>0:
#
#                hoja.write(line,10, wtiempo_tiempo * wcan, formato_numerico4)
#                hoja.write(line,11, wtiempo_coste * wcan, formato_numerico4)
#                hoja.write(line,13, wtiempo_medio_real * wcan, formato_numerico4)
#                hoja.write(line,14, wcoste_medio_real * wcan, formato_numerico4)
#                hoja.write(line,15, wtiempo_tiempo - wtiempo_medio_real, formato_numerico4)
#                hoja.write(line,16, werror, formato_9_obser)
#
#         color_format = {
#                'type': '3_color_scale',
#                'min_type': 'num',
#                'min_value': -2.5,
#                'mid_type': 'num',
#                'mid_value': 0,
#                'max_type': 'num',
#                'max_value': 2.5
#            }
#         #hoja.conditional_format('P:P', color_format )
#         sum1="P9"
#         line2 = line + 1
#         sum2="P"+str(line2)
#         hoja.conditional_format("%s:%s" %(sum1,sum2), color_format )
#
# ###################### SUBPRODUCTOS ######################
#         sw=0
#         for subp in refer.sub_products:
#             if sw==0:
#                sw=1
#                line+=1
#                hoja.set_row(line,25)
#                hoja.merge_range(line,0,line,4,'SUBPRODUCTOS GENERADOS de ' + wreferen_padre,merge_format5)
#             line +=1
#             sql="select coste_estandar coste from product_costes where product_id=%s" %( subp.product_id.id)
#             self.env.cr.execute(sql)
#             res= self.env.cr.dictfetchall()
#             wcoste=0
#             for r in res:
#                wcoste=r['coste']
#             if wcoste is None:
#                wcoste=0
#
#             cant_ldm=subp.bom_id.product_qty if subp.bom_id.product_qty else 1
#             wcan = subp.product_qty / cant_ldm
#             wimporte_coste=round(wcan*wcoste,4)
#             wimporte_coste *= (-1)
#
#             hoja.write(line, 1, wnivel,formato_left)
#             hoja.write(line, 1, subp.product_id.default_code, formato)
#             hoja.write(line, 2, subp.product_id.name, formato)
#             hoja.write(line, 3, wcan,formato_numerico)
#             hoja.write(line, 4, subp.product_uom_id.name,formato)
#             hoja.write(line, 5, wcoste,formato_numerico4)
#             hoja.write(line, 6, wimporte_coste,formato_numerico4)
#
#             wcoste_total=wcoste_total+wimporte_coste
#
#         line+=1
#
#         line+=1
#         hoja.set_row(line,25)
#         hoja.merge_range(line,2,line,5,'Total COSTE Estandar Nivel 1  ',merge_format)
#         wcoste_total =round(wcoste_total,2)
#         wmedio_total =round(wmedio_total,2)
#         hoja.write(line, 6, wcoste_total , formato_numerico_bold)
#         hoja.write(line, 8, wmedio_total , formato_numerico_bold)
#
#         #if self.tipo_coste=="multinivel":
#            #hoja.write(line, 7, wreal_total , formato_numerico_bold)
#         line+=1
#         hoja.set_row(line,25)
#         hoja.merge_range(line,2,line,5,'Total COSTES Tiempos para '+wreferen_padre,merge_format)
#         hoja.write(line, 6, wtotal_tiempos_padre_estimado , formato_numerico_bold)
#         hoja.write(line, 8, wtotal_tiempos_padre_real, formato_numerico_bold)
#
#         if wtotal_subcon_padre_estimado>0:
#            line+=1
#            hoja.set_row(line,25)
#            hoja.merge_range(line,2,line,5,'Total COSTES SUBCONT para '+wreferen_padre,merge_format)
#            hoja.write(line, 6, wtotal_subcon_padre_estimado , formato_numerico_bold)
#            hoja.write(line, 8, wtotal_subcon_padre_estimado , formato_numerico_bold)
#
#         line+=1
#         hoja.set_row(line,35)
#         hoja.merge_range(line,2,line,5,'Total Coste Estandar '+wreferen_padre,merge_format4)
#         hoja.write(line, 6, wtotal_tiempos_padre_estimado + wtotal_subcon_padre_estimado +wcoste_total , formato_pie2_num )
#         hoja.write(line, 8, wtotal_tiempos_padre_real + wtotal_subcon_padre_estimado +wmedio_total , formato_pie2_num )
#
#         sql="select coste_estandar coste, tiempo_mo tti,coste_mo tmo,coste_mp_acum cmp,\
#          coste_mo_acum cmo, coste_sub_acum csu, coste_recargo_acum cre1, coste_recargo_mo_acum cre2, tiempo_mo_acum tti_acu \
#         from product_costes where product_id=%s" %(refer.product_id.id)
#         self.env.cr.execute(sql)
#         res= self.env.cr.dictfetchall()
#         wcoste=0
#         wtti=0
#         for r in res:
#             wccs =r['coste']
#             wtti =r['tti']
#             wtmo =r['tmo']
#             wcmp =r['cmp']
#             wcmo =r['cmo']
#             wcsu =r['csu']
#             wcre1=r['cre1']
#             wcre2=r['cre2']
#             wtti_acu=r['tti_acu']
#             if wcoste is None:
#                wcoste=0
#             if wtti is None:
#                wtti=0
#             if wtmo is None:
#                wtmo=0
#             if wcmp is None:
#                wcmp=0
#             if wcmo is None:
#                wcmo=0
#             if wcsu is None:
#                wcsu=0
#             if wcre1 is None:
#                wcre1=0
#             if wcre2 is None:
#                wcre2=0
#             if wtti_acu is None:
#                wtti_acu=0
#
#         line+=3
#         hoja.set_row(line,30)
#         hoja.merge_range(line, 2, line, 5, "Informacion costes de la ref. " + wreferen_padre, merge_format3 )
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Tiempo de las Operaciones de la Ruta ', merge_format)
#         #hoja.write(line, 6, wtti, formato_pie2_num)
#         tmin = timedelta(minutes=wtti)
#         if tmin.microseconds>=500000:
#            tmin += timedelta(seconds=1)
#         minutes, seconds = divmod(tmin.seconds + tmin.days * 86400, 60)
#         hours, minutes = divmod(minutes, 60)
#         shora = '{:02d}:{:02d}:{:02d}'.format(hours, minutes, seconds)
#         hoja.write(line, 6, shora, formato_pie2_num)
#         #hoja.write(line, 8, shora, formato_numerico4)
#         hoja.write(line,10, wtti,  formato_numerico4)
#         hoja.write(line,11, wtmo,  formato_numerico4)
#
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Coste Tiempo M.O. s/tarifa  ', merge_format)
#         hoja.write(line, 6, wtmo, formato_pie2_num)
#
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Coste M.P. Acumulado     ', merge_format)
#         hoja.write(line, 6, wcmp, formato_pie2_num)
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Coste M.O. Acumulado     ', merge_format)
#         hoja.write(line, 6, wcmo, formato_pie2_num)
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Coste Subc Acumulado     ', merge_format)
#         hoja.write(line, 6, wcsu, formato_pie2_num)
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Coste Recargo M.P. Acumulado     ', merge_format)
#         hoja.write(line, 6, wcre1, formato_pie2_num)
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Coste Recargo M.O. Acumulado     ', merge_format)
#         hoja.write(line, 6, wcre2, formato_pie2_num)
#         line+=1
#         hoja.set_row(line,20)
#         hoja.merge_range(line,2,line,5,'Tiempo Total Acumulado    ', merge_format)
#         tmin = timedelta(minutes=wtti_acu)
#         if tmin.microseconds>=500000:
#            tmin += timedelta(seconds=1)
#         minutes, seconds = divmod(tmin.seconds + tmin.days * 86400, 60)
#         hours, minutes = divmod(minutes, 60)
#         shora = '{:02d}:{:02d}:{:02d}'.format(hours, minutes, seconds)
#         hoja.write(line, 6, shora, formato_pie2_num)
#
#         line+=2
#         hoja.merge_range(line, 1, line, 5, "El Coste Estandar es las suma de los costes estandar de primer nivel" ,merge_format6)
#         line+=1
#         hoja.merge_range(line, 1, line, 5, "   de la LdM incluidos recargos + Coste de M.O. estimada." , merge_format6)
#         line+=1
#         hoja.merge_range(line, 1, line, 5, "El Precio Medio es el precio de compra para las MP o el coste real " ,merge_format6)
#         line+=1
#         hoja.merge_range(line, 1, line, 5, "   de fabricacion ( M.P. + tiempo real ). " ,merge_format6)
#         line+=1
#         hoja.merge_range(line, 1, line, 5, "El Precio Medio puede no estar actualizado por falta de datos " ,merge_format6)
#
# # -- CIERRO EL LIBRO --------------------------    def get_hijos(self, object, level=0):
#
#         libro.close()
#
# # ******************* FIN EXCEL *********************************
#
# # ******************* PARA PERMITIR LA DESCARGA *****************
#         fichero_salida=fichero_name
#         fname = 'coste.xlsx'
#         modelo="wiz.listar.coste.multinivel"
#         file_point = open(fichero_salida, 'rb')
#         #file_point = open(fichero_name, 'rb')
#         file_data = base64.encodestring(file_point.read())
#         file_point.close()
#         this.write({'state': 'get', 'data': file_data, 'name': fname})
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
