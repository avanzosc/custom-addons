# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
import base64
import os

from markupsafe import Markup, escape

from odoo import _, api, fields, models
from odoo.exceptions import UserError

# Migracion v18: en v10 cada wizard enviaba el correo con smtplib contra
# office365, con usuario y contrasena escritos en el codigo. En v18 se envia
# con el sistema de correo de Odoo (mail.mail y el servidor de correo saliente
# configurado en Ajustes), y el correo queda registrado en el pedido.

# PDFs fijos que adjuntaba la confirmacion en v10 (rutas del servidor).
RUTA_CONDICIONES = "/opt/logos/condiciones_venta.pdf"
RUTA_GARANTIA = "/opt/logos/garantia.pdf"


class OvEnviarEmailBase(models.AbstractModel):
    _name = "ina.ov.enviar.email.base"
    _description = "Base de los wizards de envio de OV por email"

    # A definir en cada wizard
    _asunto = ""
    _texto = ""
    _campo_marca = ""
    _adjuntos_fijos = ()

    def default_email_user(self):
        return self.env.user.partner_id.email or ""

    copia_a = fields.Text("Copia a", default=default_email_user)
    cuerpo = fields.Text(default=" ")
    cuerpo_ing = fields.Text("Cuerpo (ingles)", default=" ")

    @api.model
    def _email_destino(self, ov):
        # v10: email_contacto (modelo partner.contacto, modulo no migrado).
        if "email_contacto" in ov._fields and ov.email_contacto:
            contacto = ov.email_contacto
            return (getattr(contacto, "email", False) or str(contacto)).strip()
        return (ov.email_cliente or ov.partner_id.email or "").strip()

    @api.model
    def _dirty_check(self):
        if self.env.context.get("active_model", "") != "sale.order":
            return
        pedidos = self.env["sale.order"].browse(self.env.context.get("active_ids"))
        if not pedidos:
            raise UserError(_("Tienes que seleccionar al menos 1 Pedido "))
        for d in pedidos:
            if not d.partner_id:
                raise UserError(
                    _("Parece que en algun pedido falta el partner: %s!", d.name)
                )
            if "@" not in self._email_destino(d):
                raise UserError(
                    _("Este pedido no tiene email de contacto  %s!", d.name)
                )

    @api.model
    def default_get(self, fields_list):
        # v10 hacia la comprobacion en fields_view_get
        self._dirty_check()
        return super().default_get(fields_list)

    def _pdf_pedido(self, ov):
        # v10 generaba el PDF con wiz.listar.ov (ina_md_ventas_listar_oventa,
        # no migrado) en /tmp/ov_<usuario>.pdf. Si no existe, se usa el
        # informe estandar del pedido.
        if "wiz.listar.ov" in self.env:
            wiz = self.env["wiz.listar.ov"].search([], limit=1) or self.env[
                "wiz.listar.ov"
            ].create({})
            wiz.generar_pdf(ov)
            ruta = "/tmp/ov_" + self.env.user.login.strip() + ".pdf"
            with open(ruta, "rb") as fp:
                return fp.read()
        return self.env["ir.actions.report"]._render_qweb_pdf(
            "sale.action_report_saleorder", ov.ids
        )[0]

    def _adjunto(self, ov, nombre, datos):
        return self.env["ir.attachment"].create(
            {
                "name": nombre,
                "datas": base64.b64encode(datos),
                "res_model": "sale.order",
                "res_id": ov.id,
                "mimetype": "application/pdf",
            }
        )

    def _cuerpo_html(self, ov):
        return Markup(
            "Estimado cliente,<br/><br/>Adjuntamos la orden de venta {} {}"
            "<br/><br/>Un cordial saludo<br/>{}<br/><br/>"
            "<h3>INAEL ELECTRICAL SYSTEMS, S.A.</h3>"
        ).format(
            escape(ov.name.strip()),
            Markup(self._texto),
            escape((self.env.user.name or "").strip()),
        )

    def _enviar_correo(self, ov):
        adjuntos = self._adjunto(ov, ov.name.strip() + ".pdf", self._pdf_pedido(ov))
        for ruta in self._adjuntos_fijos:
            if os.path.exists(ruta):
                with open(ruta, "rb") as fp:
                    adjuntos |= self._adjunto(ov, os.path.basename(ruta), fp.read())
        destino = ", ".join(
            e.strip()
            for e in [self._email_destino(ov)] + (self.copia_a or "").split(",")
            if e.strip()
        )
        mail = (
            self.env["mail.mail"]
            .sudo()
            .create(
                {
                    "subject": self._asunto + " " + ov.name.strip(),
                    "body_html": self._cuerpo_html(ov),
                    "email_from": self.default_email_user()
                    or self.env.company.email
                    or False,
                    "email_to": destino,
                    "model": "sale.order",
                    "res_id": ov.id,
                    "attachment_ids": [(6, 0, adjuntos.ids)],
                    "auto_delete": False,
                }
            )
        )
        mail.send()
        ov.message_post(
            body=_(
                "Enviado email '%(asunto)s' a %(destino)s",
                asunto=mail.subject,
                destino=destino,
            ),
            attachment_ids=adjuntos.ids,
        )

    def _enviar(self):
        pedidos = self.env["sale.order"].browse(self.env.context.get("active_ids"))
        if not pedidos:
            raise UserError(_("Tienes que seleccionar al menos 1 Pedido "))
        for ov in pedidos:
            self._enviar_correo(ov)
            ov.write({self._campo_marca: True})
        return True
