# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import base64
import os

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class DocuProyVer(models.TransientModel):
    _name = "docu.proy.ver"
    _description = "Ver documento de proyecto"

    name = fields.Char("File Name", readonly=True)
    data = fields.Binary("File", readonly=True)
    state = fields.Selection(
        [("choose", "choose"), ("get", "get")],  # choose language or get the file
        default="choose",
    )
    docu = fields.Char("Documento")
    carpeta = fields.Char()

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        res.update({"state": "choose", "data": False, "name": ""})
        return res

    def ver_docu_proy(self):
        self.ensure_one()
        if not self.carpeta:
            return False
        w_docu = (self.docu or "").strip()
        if not w_docu:
            raise UserError(_("No se ha encontrado el documento"))
        w_dir = "/media/" + self.carpeta.strip()
        fichero_name = self.buscar_dto(w_dir, w_docu)
        if not fichero_name:
            raise UserError(_("No se ha encontrado el documento"))
        if len(w_docu.split(".")) <= 1:
            w_docu = w_docu + ".pdf"
        with open(fichero_name, "rb") as file_point:
            file_data = base64.b64encode(file_point.read())
        self.write({"state": "get", "data": file_data, "name": w_docu})
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "view_mode": "form",
            "res_id": self.id,
            "views": [(False, "form")],
            "target": "new",
        }

    def buscar_dto(self, directorio, docu):
        if not os.path.isdir(directorio):
            raise UserError(_("No se encuentra la carpeta %s", directorio))
        docu = docu.strip()
        if len(docu.split(".")) <= 1:
            docu = docu + ".pdf"
        for root, _dirs, ficheros in os.walk(directorio):
            for fichero in ficheros:
                if docu == fichero:
                    return root + "/" + fichero
        return False

    # v10: buscar_dto_viejo (version anterior de buscar_dto, sin uso) no se
    # migra.
