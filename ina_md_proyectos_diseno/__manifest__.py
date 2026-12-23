# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Inael Gestion de Proyectos de Diseño de Ingenieria",
    "version": "18.0.1.0.0",
    "summary": "Proyectos de diseño de ingenieria: etapas, compras criticas, "
    "documentacion y modificaciones",
    "author": "INAEL,jag",
    "website": "https://github.com/avanzosc/custom-addons",
    "license": "AGPL-3",
    "category": "Inael md",
    # hr: departamento responsable de las etapas (hr.department).
    "depends": [
        "hr",
        "ina_md_proyectos",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/proyectodis_order.xml",
        # Migracion v18: wizard comentado (ver documento).
        # "wizard/docu_proydis_ver.xml",
        # La secuencia solo la usaba create() (comentado). En la BD migrada ya
        # existe el ir.sequence 'proyectodis.order'; no se vuelve a cargar.
        # "data/code_sequence.xml",
    ],
    "installable": True,
}
