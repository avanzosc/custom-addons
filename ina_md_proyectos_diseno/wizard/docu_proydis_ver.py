# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class DocuProydisVer(models.TransientModel):
    # v10: copia del wizard docu.proy.ver de ina_md_proyectos (dependencia);
    # en v18 se hereda de el.
    _name = "docu.proydis.ver"
    _inherit = "docu.proy.ver"
    _description = "Ver documento de proyecto de diseño"

    def ver_docu_proydis(self):
        return self.ver_docu_proy()
