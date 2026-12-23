# Migracion v18: fichero v10 comentado (no se carga).
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# import subprocess, shlex, os
#
# from odoo import api, fields, models, tools,exceptions, _
#
#
# import StringIO
# import base64
#
# # Para juntar PDF
# import glob
# #from PyPDF2 import PdfFileWriter, PdfFileReader
# from PyPDF2 import PdfFileMerger
#
# class DocuProydisVer(models.TransientModel):
#     _name = "docu.proydis.ver"
#
#     name = fields.Char('File Name', readonly=True)
#     data = fields.Binary('File', readonly=True)
#     state = fields.Selection([('choose', 'choose'), ('get', 'get')],  # choose language or get the file
#                              default='choose')
#     docu  = fields.Char("Documento")
#     carpeta= fields.Char("Carpeta")
#
#     @api.model
#     def default_get(self, var_fields):
#         return {'state': 'choose', 'data': "", 'name': ""}
#
#     @api.multi
#     def ver_docu_proydis(self):
#
#         if not self.carpeta:
#            return
#
#         if self.docu:
#            w_docu = self.docu
#
#         # Obtiene en mayusculas el campo w_docu
#         w_docu = w_docu.strip()
#         w_dir = "/media/" + self.carpeta.strip()
#
#         if not w_docu:
#            raise exceptions.Warning(
#               _('No se ha encontrado el documento'))
#
#         this = self[0]
#
#         w_usuario=(self.env.user.login).strip()
#
#         fichero_name = self.buscar_dto(w_dir, w_docu)
#
#         if not fichero_name:
#            raise exceptions.Warning(
#                  _('No se ha encontrado el documento'))
#
# #       fname = 'docu.pdf'   #rodrigo
#         docudata = w_docu.split('.')
#         if not (len(docudata)>1):
#            w_docu=w_docu+".pdf"
#         fname = w_docu       #rodrigo
#         fichero_salida=fichero_name
#         file_point = open(fichero_salida, 'rb')
#         file_data = base64.encodestring(file_point.read())
#         file_point.close()
#         this.write({'state': 'get', 'data': file_data, 'name': fname})
#
#         return {
#             'type': 'ir.actions.act_window',
#             'res_model': 'docu.proydis.ver',
#             'view_mode': 'form',
#             'view_type': 'form',
#             'res_id': this.id,
#             'views': [(False, 'form')],
#             'target': 'new',
#         }
#
#     def buscar_dto(self,directorio, docu ):
#
#         if(not os.path.isdir(directorio)):
#               raise exceptions.Warning(
#                     _('No se encuentra la carpeta %s' %(directorio) ))
#
#         docudata = docu.strip().split('.')
#         if not (len(docudata)>1):
#            docu=docu+".pdf"
#
#         for root, dir, ficheros in os.walk(directorio):
#             for fichero in ficheros:
#                 if docu== fichero:
#                     return (root+"/"+fichero)
#         return False
#
#     def buscar_dto_viejo(self,directorio, docu ):
#
#         docu = docu.strip()+".pdf"
#
#         if(not os.path.isdir(directorio)):
#               raise exceptions.Warning(
#                     _('No se encuentra el directorio %s' %(directorio) ))
#         for root, dir, ficheros in os.walk(directorio):
#             pdfs = [ fila for fila in ficheros if fila.endswith( ('.pdf') ) ]
#             for fichero in pdfs:
# #           if(buscar in fichero.lower()):
#                 fichero = fichero.decode('utf-8')
#                 if docu == fichero:
#                    return (root+"/"+fichero)
#
#         return False
#
