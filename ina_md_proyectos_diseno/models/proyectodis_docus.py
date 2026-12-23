# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# ruff: noqa: E501
import os

from odoo import api, fields, models


class ProyectodisDocus(models.Model):
    _name = "proyectodis.docus"
    _description = "Documentos de Proyecto de Diseño"

    @api.depends("fichero")
    def _compute_existe_fichero(self):
        for r in self:
            r.existe_fichero = bool(r.ver_docu_proydis())

    proyectodis_id = fields.Many2one(
        "proyectodis.order", string="Proyecto de Diseño", ondelete="cascade"
    )
    carpeta = fields.Text(
        "Carpeta del fichero", default="/in/Documentacion/Proyectos_ot"
    )
    fichero = fields.Char("Documento")
    existe_fichero = fields.Boolean(
        "Fichero Encontrado", compute="_compute_existe_fichero"
    )
    nota = fields.Text(copy=False)

    def action_ver_docu(self):
        self.ensure_one()
        wizard = self.env["docu.proydis.ver"].create(
            {"docu": self.fichero, "carpeta": self.carpeta}
        )
        return wizard.ver_docu_proydis()

    # ver_docu_proydis y buscar_dto se mantienen: los usa el compute de
    # existe_fichero.
    def ver_docu_proydis(self):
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

    # --- Codigo v10 comentado (models/proyectodis_docus.py l.76-91) ---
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
    #                 fichero = fichero.decode('utf-8')
    #                 if docu== fichero:
    #                     return (root+"/"+fichero)
    #
    #         return False
    # --- Fin codigo v10 comentado ---
