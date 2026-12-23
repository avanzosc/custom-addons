# Migracion v18: wizard comentado (no se importa).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# # For copyright and license notices, see __openerp__.py file in root directory
# ##############################################################################
# from openerp import models, fields, api, exceptions, _
# import openerp.addons.decimal_precision as dp
#
# from datetime import datetime,timedelta
# import time
# import calendar
# import subprocess, shlex, os
#
# # para excel
# import xlsxwriter
#
# class WizSaleMrpExport(models.TransientModel):
#
#     _name = 'wiz.sale.mrp.export'
#     _description = 'Exportar MRP / Ventas'
#
#     calculo_general = fields.Boolean("Calculo General", default=True)
#
#     @api.multi
#     def exporta_mrp(self):
# # @@@o@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@22
#        plantilla="/home/jant/bin/xls_plantillas/"
#        destino="/home/jant/bin/xls_informes/"
#        logo=plantilla+"INAEL.png"
#
#        #plantilla+="pVen-R.xlsx"
#        fichero="mrp_ventas.xlsx"          # cambiar nombre de salida
#        destino+=fichero
#        desc_titulo="MRP / Ventas " # cambiar para que lo ponga en titulo
#
#        # ******************* INICIO EXCEL *********************************
#
#        libro=xlsxwriter.Workbook(destino)  #define el libro y hoja de excel
#        hoja = libro.add_worksheet()
#        #hoja.set_landscape()  #orientacion de la hoja HORIZONTAL
#
#
#        # --- FORMATOS Utilizados para las celdas ------------------------------
#        formato_libre=libro.add_format()
#        formato_libre.set_font_size(10)
#        formato_libre.set_align('left')
#        formato_libre.set_border(1)
#
#        formato_libre_centro=libro.add_format()
#        formato_libre_centro.set_font_size(10)
#        formato_libre_centro.set_align('center')
#        formato_libre_centro.set_border(1)
#
#        formato=libro.add_format()
#        formato.set_border(1)
#        formato.set_font_size(10)
#
#        formato_numerico=libro.add_format()
#        formato_numerico.set_num_format('#,##0.00')
#        formato_numerico.set_border(1)
#        formato_numerico.set_font_size(10)
#
#        formato_entero=libro.add_format()
#        formato_entero.set_num_format('#,##0')
#        formato_entero.set_border(1)
#        formato_entero.set_align('center')
#        formato_entero.set_font_size(10)
#
#        formato_fecha=libro.add_format()
#        formato_fecha.set_num_format('yyyy-mm-dd')
#        formato_fecha.set_border(1)
#        formato_fecha.set_font_size(10)
#
#        formato_bold=libro.add_format()
#        formato_bold.set_border(1)
#        formato_bold.set_bold()
#        formato_bold.set_font_size(10)
#
#        formato_bold_numerico=libro.add_format()
#        formato_bold_numerico.set_num_format('#,##0.00')
#        formato_bold_numerico.set_border(1)
#        formato_bold_numerico.set_bold()
#        formato_bold_numerico.set_font_size(10)
#
#        formato_14=libro.add_format()
#        formato_14.set_bold()
#        formato_14.set_font_size(14)
#
#        formato_titulo=libro.add_format()
#        formato_titulo.set_align('center')
#        formato_titulo.set_align('vjustify')
#        #formato_titulo.set_align('vcenter')
#        formato_titulo.set_border(1)
#        formato_titulo.set_font_size(10)
#        formato_titulo.set_bold()
#        formato_titulo.set_bg_color('#D0E7ED')
#
#        formato_pie1=libro.add_format()
#        formato_pie1.set_align('justify')
#        formato_pie1.set_align('vcenter')
#        formato_pie1.set_border(1)
#        formato_pie1.set_bold()
#        formato_pie1.set_bg_color('#D4D9DB')
#
#        formato_pie2=libro.add_format()
#        formato_pie2.set_align('right')
#        formato_pie2.set_align('vcenter')
#        formato_pie2.set_border(1)
#        formato_pie2.set_bold()
#        formato_pie2.set_font_size(10)
#        formato_pie2.set_bg_color('#D4D9DB')
#
#        formato_pie2_num=libro.add_format()
#        formato_pie2_num.set_align('right')
#        formato_pie2_num.set_align('vcenter')
#        formato_pie2_num.set_border(1)
#        formato_pie2_num.set_bold()
#        formato_pie2_num.set_font_size(10)
#        formato_pie2_num.set_num_format('#,##0.00')
#        formato_pie2_num.set_bg_color('#E6E6E6')
#
#
#        # --- CABECERA -----------------------------------------
#        # ****************************--- ANCHOS DE COLUMNAS
#        #
#        hoja.set_column('A:A',5)
#        hoja.set_column('B:B',7)
#        hoja.set_column('C:C',3)
#        hoja.set_column('D:E',10)
#        hoja.set_column('F:H',15)
#        hoja.set_column('I:K',8)
#        hoja.set_column('L:L',4)
#        hoja.set_column('M:Z',8)
#
#        hoja.set_row(0,25)   # set_row pone la altura de la fila
#
#        hoja.write(0, 0, 'Mod',formato_titulo )
#        hoja.write(0, 1, 'Origen',formato_titulo )
#        hoja.write(0, 2, 'Niv',formato_titulo )
#        hoja.write(0, 3, 'Referencia',formato_titulo )
#        hoja.write(0, 4, 'Producto',formato_titulo )
#        hoja.write(0, 5, 'Referencia Origen',formato_titulo )
#        hoja.write(0, 6, 'Producto Origen',formato_titulo )
#        hoja.write(0, 7, 'Cliente',formato_titulo )
#        hoja.write(0, 8, 'Categoria',formato_titulo )
#        hoja.write(0, 9, 'Tipo Producto',formato_titulo )
#        hoja.write(0, 10, 'Fecha Confirmada',formato_titulo )
#        hoja.write(0, 11, 'Sem',formato_titulo )
#        hoja.write(0, 12, 'Q en LDM',formato_titulo )
#        hoja.write(0, 13, 'Ex Tot Netas',formato_titulo )
#        hoja.write(0, 14, 'Total en OCs',formato_titulo )
#        hoja.write(0, 15, 'Total en OVs',formato_titulo )
#        hoja.write(0, 16, 'Total en MPS',formato_titulo )
#        hoja.write(0, 17, 'Q Tot Hijos',formato_titulo )
#        hoja.write(0, 18, 'Q Neto ovta',formato_titulo )
#        hoja.write(0, 19, 'Q Neto MPS',formato_titulo )
#        hoja.write(0, 20, 'Pte Compra',formato_titulo )
#        hoja.write(0, 21, 'Q. en OV',formato_titulo )
#        hoja.write(0, 22, 'Cons. Exi',formato_titulo )
#        hoja.write(0, 23, 'Cons. Ocs',formato_titulo )
#        hoja.write(0, 24, 'Cons. Sub',formato_titulo )
#        hoja.write(0, 25, 'Cons. Ofs',formato_titulo )
#        hoja.write(0, 26, 'Neto Exi',formato_titulo )
#        hoja.write(0, 27, 'Necesidad',formato_titulo )
#
#        mrp_obj= self.env['sale.mrp']
#        cond = [('id','>',0)]
#        mrp_ids = mrp_obj.search( cond )
#
#
#        line=0
#        for d in mrp_ids:
#
#           wref0=d.default_code
#           wref1=wref0.encode('utf-8')
#           wref1=wref1.decode('utf-8')
#
#
#           wdes0=d.product_id.name
#           wdes1=wdes0.encode('utf-8')
#           wdes1=wdes1.decode('utf-8')
#
#           wref0=d.product_id_ov.default_code
#           wref2=wref0.encode('utf-8')
#           wref2=wref2.decode('utf-8')
#
#           wdes0=d.product_id_ov.name
#           wdes2=wdes0.encode('utf-8')
#           wdes2=wdes2.decode('utf-8')
#
#           wpar1=""
#           if d.partner_id:
#              wpar0=d.partner_id.name
#              wpar1=wpar0.encode('utf-8')
#              wpar1=wpar1.decode('utf-8')
#
#           line+=1
#
#           if d.fecha_confirmada:
#              w_fec_confi = d.fecha_confirmada[8:10]+"/"+d.fecha_confirmada[5:7]+"/"+d.fecha_confirmada[0:4]
#           else:
#              w_fec_confi=""
#
#           hoja.write(line,0,d.tipo, formato_libre)
#           hoja.write(line,1,d.origen, formato_libre)
#           hoja.write(line,2,str(d.nivel), formato_libre_centro)
#           hoja.write(line,3,wref1, formato_libre)
#           hoja.write(line,4,wdes1, formato_libre)
#           hoja.write(line,5,wref2, formato_libre)
#
#           hoja.write(line,6,wdes2, formato_libre)
#           hoja.write(line,7,wpar1, formato_libre)
#           hoja.write(line,8,d.categ_id.name, formato_libre)
#           hoja.write(line,9,d.tipo_producto, formato_libre)
#           hoja.write(line,10,w_fec_confi, formato_fecha)
#           hoja.write(line,11,str(d.semana), formato_libre_centro)
#
#           hoja.write(line,12,d.cantidad_ldm, formato_numerico)
#           hoja.write(line,13,d.can_exis, formato_numerico)
#           hoja.write(line,14,d.can_ocs, formato_numerico)
#           hoja.write(line,15,d.can_ovs, formato_numerico)
#           hoja.write(line,16,d.can_mps, formato_numerico)
#           hoja.write(line,17,d.can_tot_hijos, formato_numerico)
#           hoja.write(line,18,d.can_neto_ovta, formato_numerico)
#           hoja.write(line,19,d.can_neto_mps, formato_numerico)
#           hoja.write(line,20,d.pte_compra, formato_numerico)
#           hoja.write(line,21,d.cantidad, formato_numerico)
#           hoja.write(line,22,d.cantidad_st, formato_numerico)
#           hoja.write(line,23,d.cantidad_oc, formato_numerico)
#           hoja.write(line,24,d.cantidad_su, formato_numerico)
#           hoja.write(line,25,d.cantidad_of, formato_numerico)
#           hoja.write(line,26,d.neto_ex, formato_numerico)
#           hoja.write(line,27,d.necesidad, formato_numerico)
#
#
#        libro.close()
# # ******************* PARA GUARDAR EN comun/odoo/informes *******
#
#        destino2='/media/in/Comun/odoo/planificacion/'
#
# # veo si existe el dir en comun
#        if not os.path.exists(destino2):
#           os.mkdir(destino2)
#
# # Ejecuto el comando de copia
#        comando='cp ' + (destino) + ' ' + destino2
#        arg=shlex.split(comando)
#        subprocess.call(arg)
#
#        return True
#
# #******************************************************************************************************************************
#
