# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501
import os

from odoo import api, fields, models


class ProyectoDocus(models.Model):
    _name = "proyecto.docus"
    _description = "Documentos de Proyecto"

    @api.depends("fichero")
    def _compute_existe_fichero(self):
        for r in self:
            r.existe_fichero = bool(r.ver_docu_proy())

    proyecto_id = fields.Many2one(
        "proyecto.order", string="Proyecto de ingenieria", ondelete="cascade"
    )
    carpeta = fields.Text(
        "Carpeta del fichero", default="/in/Documentacion/ventas_proyectos"
    )
    fichero = fields.Char("Documento")
    existe_fichero = fields.Boolean(
        "Fichero Encontrado", compute="_compute_existe_fichero"
    )
    nota = fields.Text(copy=False)

    # action_ver_docu usa el wizard docu.proy.ver (comentado).
    # --- Codigo v10 comentado (models/proyecto_docus.py l.28-47) ---
    #     @api.multi
    #     def action_ver_docu(self):
    # #       product_ids = self.with_context(active_test=False).product_variant_ids.ids
    #
    #         ver_obj= self.env['docu.proy.ver']
    #
    # # Me aseguro que tenga registro la tabla de wizard
    #         id_obj1= ver_obj.search ([ ('id','>=', 0 ) ],limit=1)   # traduzco al id como id
    #         if not id_obj1:
    #            val={ }
    #            obj_id=ver_obj.create(val)  # devuelve el id como entero
    #         else:
    #            obj_id=id_obj1[0]
    #
    #         id_obj1= ver_obj.search ([ ('id','>=',0 ) ],limit=1)   # traduzco al id como id
    #         obj_id=id_obj1[0]
    #         obj_id.write({'docu':self.fichero, 'carpeta':self.carpeta})
    #         fichero=obj_id.ver_docu_proy()
    #         return fichero
    #
    # --- Fin codigo v10 comentado ---

    # ver_docu_proy y buscar_dto se mantienen: los usa el compute de
    # existe_fichero.
    def ver_docu_proy(self):
        self.ensure_one()
        if not self.fichero:
            return False
        return bool(self.buscar_dto())

    def buscar_dto(self):
        self.ensure_one()
        docu = self.fichero.strip()
        if len(docu.split(".")) <= 1:
            docu = docu + ".pdf"
        directorio = "/media" + (self.carpeta or "").strip()
        if not os.path.isdir(directorio):
            return False
        for root, _dirs, ficheros in os.walk(directorio):
            for fichero in ficheros:
                if docu == fichero:
                    return root + "/" + fichero
        return False

    # --- Codigo v10 comentado (models/proyecto_docus.py l.76-91) ---
    #     def buscar_dto_viejo(self):
    #
    #         docu = self.fichero.strip()+".pdf"
    #         directorio = "/media" + self.carpeta.strip()
    #
    #         if(not os.path.isdir(directorio)):
    #               return False
    #         for root, dir, ficheros in os.walk(directorio):
    #             pdfs = [ fila for fila in ficheros if fila.endswith( ('.pdf') ) ]
    #             for fichero in pdfs:
    # #           if(buscar in fichero.lower()):
    # #               fichero = fichero.decode('utf-8')
    #                 if docu== fichero:
    #                     return (root+"/"+fichero)
    #
    #         return False
    # --- Fin codigo v10 comentado ---
