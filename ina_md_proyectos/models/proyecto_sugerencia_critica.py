# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
from odoo import fields, models


class ProyectoSugerenciaCriticaCompra(models.Model):
    _name = "proyecto.sugerencia.critica.compra"
    _description = "Sugerencias Criticas de Compra"
    _order = "product_id, ano, semana asc"

    proyecto_id = fields.Many2one("proyecto.order", "Proyecto")
    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer(help="Semana origen de la necesidad")
    fecha_necesaria = fields.Datetime(readonly=True, store=True)
    fecha_prevista = fields.Datetime(string="Fecha de Entrega", store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Entrega", help="Dias de entrega")
    partner_id = fields.Many2one("res.partner", string="Partner")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    precio_unit = fields.Float(string="Precio", digits="Product Price")
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    state = fields.Selection(
        [
            ("pendiente", "Pendiente"),
            ("cancelado", "Cancelado"),
            ("realizado", "Realizado"),
        ],
        string="Estado",
        readonly=False,
        default="pendiente",
    )
    # product.product.type lo crea ina_mc_product_type (no migrado a v18).
    # --- Codigo v10 comentado (models/proyecto_sugerencia_critica.py l.39-40) ---
    #     product_type = fields.Many2one(comodel_name='product.product.type',
    #                                    string='Linea Producto')
    # --- Fin codigo v10 comentado ---
    stock_seguridad = fields.Float(
        "St.Segur", help="Stock de Seguridad", digits="Product Unit of Measure"
    )
    cant_minima = fields.Float(
        "Q.Minima",
        digits="Product Unit of Measure",
        help="Cantidad minina de pedido",
    )
    stock_real = fields.Float(
        "Stock Real", related="product_id.qty_available", readonly=True
    )
    ent_previs = fields.Float(
        "Entradas Previstas", related="product_id.incoming_qty", readonly=True
    )
    sal_previs = fields.Float(
        "Salidas  Previstas", related="product_id.outgoing_qty", readonly=True
    )
    stock_virtu = fields.Float(
        "Stock Previsto", related="product_id.virtual_available", readonly=True
    )
    proyec_line_id = fields.Many2one(
        "proyecto.order.compras", string="Linea compras proyecto"
    )
    tender_creada = fields.Boolean("Tender creada", default=False)
    # v10 repetia aqui la lista de estados; en v18 un related no la lleva.
    estado_proyecto = fields.Selection(
        string="Estado Proyecto", related="proyecto_id.state"
    )

    # --- Codigo v10 comentado (models/proyecto_sugerencia_critica.py l.66-161) ---
    #     @api.multi
    #     def generar_suger(self, w_id):
    #
    # ##### VER si existe la id del proyecto       ################################3
    #         pro_ids = self.env['proyecto.order'].browse( w_id )
    #         for p in pro_ids.line_compras_ids:
    #             if p.suger_creada:
    #                continue
    #
    #             sug_obj=self.env['proyecto.sugerencia.critica.compra']
    #
    #             w_lista=self.prepara_sugerencia_compra( p.product_id, p.product_qty )
    #             for n in w_lista:
    #                 w_prov=n['prov']
    #                 w_dias=n['dias']
    #                 w_precio=n['precio']
    #                 w_can_min =n['can_min']
    # #  ########## CALCULO DE FECHAS ******************************************
    #                 hoy=fields.datetime.now()
    #                 w_ano=int(hoy.strftime("%Y") )
    #                 w_sem=hoy.isocalendar()[1]
    #                 w_previsto=hoy+timedelta(w_dias)
    #
    #                 if not w_prov :
    #                    raise exceptions.Warning(
    #                     _("No se encuentra proveedor para %s" %(p.product_id.default_code) ))
    #
    #                 val={
    #                     'proyecto_id':p.proyecto_id.id,
    #                     'product_id':p.product_id.id,
    #                     'ano':w_ano,
    #                     'semana':w_sem,
    #                     'fecha_necesaria':p.proyecto_id.fecha_entrega,
    #                     'fecha_prevista':w_previsto,
    #                     'dias':w_dias,
    #                     'partner_id':w_prov,
    #                     'cantidad':p.product_qty,
    #                     'precio_unit':w_precio,
    #                     'coste':p.product_id.standard_price,
    #                     'product_type':p.product_id.product_type.id,
    #                     'stock_seguridad':p.product_id.stock_seguridad,
    #                     'cant_minima':w_can_min,
    #                     'proyec_line_id':p.id,
    #                 }
    #                 sug_id = sug_obj.create(val)
    #
    #                 p.write({'suger_id':sug_id.id,'fecha_acti':hoy} )
    #
    #     def prepara_sugerencia_compra(self,refer, w_cant):
    #
    #         resul=[]
    #         w_proveedor=None
    #         sequence = False
    #         res={}
    #
    # #saco el precio mas bajo, independientemente de la cantidad
    #         prov_id=False
    #         w_can_min = w_dias = 0
    #         w_precio = 9999999.99
    #         hoy=fields.Date.today()
    #         for supplier in refer.seller_ids:
    #             if supplier.date_start and supplier.date_start>hoy :  # si fecha fin < hoy, sigue con otro
    #                continue
    #             if supplier.date_end and supplier.date_end<hoy :  # si fecha fin < hoy, sigue con otro
    #                continue
    #             if w_precio > supplier.price and supplier.price :
    #                w_precio=supplier.price
    #                prov_id = supplier.id
    #                w_dias=supplier.delay
    #                if not w_dias or w_dias<=0 or w_dias==None:
    #                   w_dias=1  # pongo por defecto 1 si no tiene nada el prov
    #                w_can_min = supplier.min_qty if supplier.min_qty else 1
    #                w_name = supplier.name.id
    #             if not supplier.price and not prov_id:
    #                prov_id = supplier.id
    #                w_name = supplier.name.id
    #                w_precio = 0
    #
    #
    #         if prov_id:
    #            res['prov']=w_name
    #            res['dias']=w_dias
    #            res['precio']=w_precio
    #            res['can_min'] = w_can_min
    #            resul.append(res)
    #         else:
    #           res['prov']=False
    #           res['dias']=0
    #           res['precio']=0
    #           res['can_min'] = 0
    #           resul.append(res)
    #
    #         return resul
    #
    #
    #
    # --- Fin codigo v10 comentado ---


class ProyectoSugerenciaCriticaFabrica(models.Model):
    _name = "proyecto.sugerencia.critica.fabrica"
    _description = "Sugerencias Criticas de Fabrica"
    _order = "product_id, ano, semana asc"

    proyecto_id = fields.Many2one("proyecto.order", "proyecto")
    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer(help="Semana origen de la necesidad")
    fecha_necesaria = fields.Datetime(readonly=True, store=True)
    fecha_prevista = fields.Datetime(string="Fecha de Entrega", store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Entrega", help="Dias de entrega")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    state = fields.Selection(
        [
            ("pendiente", "Pendiente"),
            ("cancelado", "Cancelado"),
            ("realizado", "Realizado"),
        ],
        string="Estado",
        readonly=False,
        default="pendiente",
    )
    # product.product.type lo crea ina_mc_product_type (no migrado a v18).
    # --- Codigo v10 comentado (models/proyecto_sugerencia_critica.py l.190-191) ---
    #     product_type = fields.Many2one(comodel_name='product.product.type',
    #                                    string='Linea Producto')
    # --- Fin codigo v10 comentado ---
    stock_real = fields.Float(
        "Stock Real", related="product_id.qty_available", readonly=True
    )
    ent_previs = fields.Float(
        "Entradas Previstas", related="product_id.incoming_qty", readonly=True
    )
    sal_previs = fields.Float(
        "Salidas  Previstas", related="product_id.outgoing_qty", readonly=True
    )
    stock_virtu = fields.Float(
        "Stock Previsto", related="product_id.virtual_available", readonly=True
    )
    proyec_line_id = fields.Many2one(
        "proyecto.order.fabrica", string="Linea fabrica proyecto"
    )

    # --- Codigo v10 comentado (models/proyecto_sugerencia_critica.py l.203-235) ---
    #     @api.multi
    #     def generar_suger(self, w_id):
    #
    # ##### VER si existe la id del proyecto       ################################3
    #         pro_ids = self.env['proyecto.order'].browse( w_id )
    #         for p in pro_ids.line_fabrica_ids:
    #             if p.suger_creada:
    #                continue
    #
    #             sug_obj=self.env['proyecto.sugerencia.critica.fabrica']
    #
    # #  ########## CALCULO DE FECHAS ******************************************
    #             hoy=fields.datetime.now()
    #             w_ano=int(hoy.strftime("%Y") )
    #             w_sem=hoy.isocalendar()[1]
    #             w_dias=7
    #             w_previsto=hoy+timedelta(w_dias)
    #
    #             val={
    #                 'proyecto_id':p.proyecto_id.id,
    #                 'product_id':p.product_id.id,
    #                 'ano':w_ano,
    #                 'semana':w_sem,
    #                 'fecha_necesaria':hoy,
    #                 'fecha_prevista':w_previsto,
    #                 'dias':w_dias,
    #                 'cantidad':p.product_qty,
    #                 'coste':p.product_id.standard_price,
    #                 'product_type':p.product_id.product_type.id,
    #                 'proyec_line_id':p.id,
    #             }
    #             sug_id = sug_obj.create(val)
    #             p.write({'suger_id':sug_id.id} )
    # --- Fin codigo v10 comentado ---
