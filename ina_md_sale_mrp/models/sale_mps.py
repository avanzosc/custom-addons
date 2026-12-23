# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
# Migracion v18: solo se migran objetos y campos nuevos (con sus
# computes). El resto del codigo v10 queda comentado ('# ').
from datetime import datetime  # noqa: F401

from odoo import api, fields, models  # noqa: F401

# --- Imports v10 comentados ---
# -*- coding: utf-8 -*-
##############################################################################
# For copyright and license notices, see __openerp__.py file in root directory
##############################################################################
# from odoo import api, exceptions, fields, models, _
# from datetime import datetime
# from datetime import timedelta


# import openerp.addons.decimal_precision as dp


class SaleMps(models.Model):
    _name = "sale.mps"
    _description = "Datos para  MPS Ventas"
    _order = "product_id, ano, semana asc"

    # --- Computes migrados a v18 ---
    @api.depends("cantidad", "cantidad_ventas", "netea_mps")
    def _compute_cantidad_mps(self):
        for r in self:
            cant = r.cantidad - r.cantidad_ventas if r.netea_mps else r.cantidad
            r.cantidad_mps = max(cant, 0)

    @api.depends("ano", "semana")
    def _compute_fecha(self):
        # Lunes de la semana y año (mismo formato que v10: %Y-W%W-%w)
        for r in self:
            fecha = False
            if r.ano and r.semana:
                try:
                    fecha = datetime.strptime(f"{r.ano}-W{r.semana}-1", "%Y-W%W-%w")
                except ValueError:
                    fecha = False
            r.fecha_mps = fecha

    #     @api.depends('cantidad','cantidad_ventas','netea_mps')
    #     @api.one
    #     def _compute_cantidad_mps(self):
    #         if self.netea_mps:
    #            self.cantidad_mps = self.cantidad - self.cantidad_ventas
    #         else:
    #            self.cantidad_mps = self.cantidad

    #         if self.cantidad_mps<0:
    #            self.cantidad_mps=0

    #     @api.depends('ano','semana')
    #     @api.one
    #     def _compute_fecha(self):
    #          if self.ano and self.semana:
    #             d=str(self.ano)+"-W"+str(self.semana)
    #             self.fecha_mps=datetime.strptime(d + '-1', "%Y-W%W-%w")  #  saco el dia que es lunes de la semana y año en cuestion.

    # f_lun=datetime.strptime( self.fecha_mps,"%Y-%m-%d %H:%M:%S" )  # Traduzco fecha a formato datetime
    # f_dom= datetime.strptime(d + '-0', "%Y-W%W-%w")
    ##   f_dom=datetime.strptime( w_domingo,"%Y-%m-%d %H:%M:%S" )  # Traduzco fecha a formato datetime

    ##print "********** 0 ******** %s %s ********" %(f_lun,f_dom)

    # w_m1=f_lun.month
    # w_m2=f_dom.month
    # if w_m2!=w_m1:
    # waa=f_dom.year
    # wmm=f_dom.month
    # d=str(waa)+"-"+str(wmm)+"-01"
    # self.fecha_mps=datetime.strptime(d , "%Y-%m-%d")

    #     @api.multi
    #     @api.onchange('product_id')
    #     def onchange_netea_mps(self):
    #         for r in self:
    #            r.netea_mps=self.product_id.get_netea_mps()

    product_id = fields.Many2one("product.product", "Producto", required=True)
    ano = fields.Integer(string="Año", required=True)
    semana = fields.Integer(required=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    cantidad = fields.Float(
        "Cantidad Prevista",
        help="Cantidad prevista de venta para ese periodo",
        digits="Product Unit of Measure",
        default=1,
    )
    cantidad_ventas = fields.Float(
        "Cantidad en Ventas",
        help="Cantidad en Ventas para ese periodo",
        digits="Product Unit of Measure",
        default=0,
    )
    cantidad_mps = fields.Float(
        "Cantidad MPS Pte",
        help="Cantidad MPs = Cantidad - Cantidad en Ventas del periodo",
        digits="Product Unit of Measure",
        compute="_compute_cantidad_mps",
        store=True,
    )
    repetir = fields.Boolean(
        "Repetir MPS",
        help="Repetir el MPS y avanzar las semanas de forma automatica\n"
        "Cuando se planifica el MRP, de forma automatica se borran las \n"
        "semanas anteriores y se desplazan los que tengan marcado repetir \n"
        "Los cancelados o que no tienen repetir, se borraran.",
        default=False,
    )
    netea_mps = fields.Boolean(
        "Netear MPS",
        default=False,
        help="Si se marca Netear MPS, la diferencia entre MPS y ventas del periodo (semana), se pasan a la siguiente.",
    )
    fecha_mps = fields.Datetime(
        string="Fecha MPS",
        compute="_compute_fecha",
        readonly=True,
        store=True,
        help="Fecha correspondiente al año y semana (lunes)",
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
    state = fields.Selection(
        [("activo", "Activo"), ("cancelado", "Cancelado")],
        string="Estado",
        readonly=False,
        default="activo",
    )
    default_code = fields.Char(
        "Referencia", related="product_id.default_code", readonly=True
    )
    lineas_ids = fields.One2many(
        "sale.mps.lineas", "mps_id", string="mps descontadas ventas"
    )


#     @api.one
#     @api.constrains('ano')
#     def _verifica_ano(self):
#          if self.ano<2017 or self.ano>2100:
#                 raise exceptions.ValidationError(
#                     _("El año introducido es incorrecto."))
#     @api.one
#     @api.constrains('semana')
#     def _verifica_sem(self):
#             if self.semana<1 or self.semana>52:
#                 raise exceptions.ValidationError(
#                     _("Semana incorrecta."))
#     @api.one
#     @api.constrains('cantidad')
#     def _verifica_cantidad(self):
#             if self.cantidad<0:
#                 raise exceptions.ValidationError(
#                     _("La cantidad debe ser >= 0."))

#     @api.multi
#     def actualizar_mps(self):
#        temporal_obj=self.env['sale.mps.temp']
#        datos_obj = self.env['mrp.datos']

#        estados=[ 'done','cancel' ]
#        w_ventas=self.env.ref('stock.stock_location_customers').id # location_dest_id  9

#        hoy=fields.datetime.now()
#        wano=hoy.strftime("%Y")
#        wsemana=hoy.isocalendar()[1]
#        d=str(wano)+"-W"+str(wsemana)
#        wlunes=datetime.strptime(d + '-1', "%Y-W%W-%w")

#        self._cr.execute("DELETE FROM sale_mps_temp " )
#        self._cr.execute("DELETE FROM sale_mps where state='cancelado'" )
#        self._cr.execute("DELETE FROM sale_mps where repetir=%s and ano<%s " %(False,wano) )
#        self._cr.execute("DELETE FROM sale_mps where repetir=%s and ano=%s and semana<%s " %(False,wano,wsemana) )

#        sql="select product_id,ano,semana,fecha_mps,category,COALESCE(cantidad,0) cantidad, repetir, netea_mps, state \
#            from sale_mps \
#            order by product_id,ano,semana"
#        self.env.cr.execute(sql)
#        res= self.env.cr.dictfetchall()

#        swproduct=""
#        swf=fields.datetime.now()

#        for r in res:
#            wproduct=r['product_id']
#            wfecha_mps=r['fecha_mps']
#            wf =datetime.strptime( wfecha_mps,"%Y-%m-%d %H:%M:%S" )  # Traduzco fecha a formato datetime

#            if wproduct!=swproduct:
#               wfecha_new=wlunes
#               swf=wf
#               if wf>wfecha_new:
#                  wfecha_new=wf

#   swf=datetime.strptime(swfecha_mps,"%Y-%m-%d %H:%M:%S" )

#            wdias=wf - swf
#            wfecha_new=wfecha_new + wdias
#            wano_new=int( wfecha_new.strftime("%Y") )
#          wsem_new=int( wfecha_new.strftime("%W") ) + 1
#            wsem_new=wfecha_new.isocalendar()[1]

#            w_cant=float(r['cantidad'])
#            w_netear=r['netea_mps']

#            swproduct=r['product_id']
#            swf=wf

#            sql_1="select coalesce(sum(product_uom_qty), 0) suma1   \
#               from stock_move   \
#               where location_id=%s   \
#               and state not in %s   \
#               and product_id=%s \
#               and extract(year from date_expected)='%s' and extract(week from date_expected)='%s' \
#               " %(w_ventas, tuple(estados), wproduct, wano_new, wsem_new )
#            self.env.cr.execute(sql_1)
#            res1= self.env.cr.dictfetchall()
#            w_ven = 0
#            for s in res1:
#                w_ven =float(s['suma1'])

#          cond= [('product_id','=',r['product_id']),('ano','=',r['ano'] ),('semana','=', wsem_new  )]
#          datos_ids = datos_obj.search( cond, limit=1 )
#          if datos_ids:
#             w_cne =datos_ids.mps - datos_ids.ventas_ptes
#             if w_cne<0:
#                w_cne=0
#          else:
#             w_cne=w_cant

#            vals = {
#                'product_id':r['product_id'] ,
#                'ano' :wano_new ,
#                'semana':wsem_new ,
#                'category':r['category' ],
#                'repetir':r['repetir' ],
#                'state':r['state' ],
#                'cantidad':w_cant,
#                'cantidad_ventas':w_ven,
#                'netea_mps':r['netea_mps' ], # Generar Avisos
# NO Lo hago, se hace en el script  19-1-2021
#       explo=self.env['sale.mrp.aviso.ventas']
#       explo.generar_sale_mrp_aviso()

#            }
##print vals
#            temporal_obj.create(vals)

# Como ya tenemos los registros buenos en sale.mps.temp, borramos la tabla sale.mps
#        self._cr.execute("DELETE FROM sale_mps " )

#  Y grabamos de nuevo a sale.mps

#        mps_obj=self.env['sale.mps']

#        sql="select product_id,ano,semana,fecha_mps,category,cantidad,cantidad_ventas  cven,repetir,netea_mps,state \
#            from sale_mps_temp \
#            order by product_id,ano,semana"
#        self.env.cr.execute(sql)
#        res= self.env.cr.dictfetchall()

#        for r in res:
#            w_cant=float(r['cantidad'])
#            w_cven=float(r['cven'])
#            vals = {
#                'product_id':r['product_id'] ,
#                'ano' :r['ano'],
#                'semana':r['semana'],
#                'category':r['category' ],
#                'repetir':r['repetir' ],
#                'state':r['state' ],
#                'cantidad':w_cant,
#                'cantidad_ventas':w_cven,
#                'netea_mps':r['netea_mps' ],
#            }
#            mps_obj.create(vals)


#        return True


class SaleMpsLineas(models.Model):
    _name = "sale.mps.lineas"
    _description = "mps descontadas ventas"

    mps_id = fields.Many2one("sale.mps", string="Datos mrp Venta", ondelete="cascade")
    origen = fields.Char()  # Generar Avisos
    # NO Lo hago, se hace en el script  19-1-2021
    #       explo=self.env['sale.mrp.aviso.ventas']
    #       explo.generar_sale_mrp_aviso()

    ventas = fields.Float("Descontado Ventas", digits="Product Unit of Measure")


class SaleMpsTemp(models.Model):
    _name = "sale.mps.temp"
    _description = "Datos temporal para cambio MPS"
    _order = "product_id, ano, semana asc"

    # --- Computes migrados a v18 ---
    @api.depends("ano", "semana")
    def _compute_fecha(self):
        # Lunes de la semana y año (mismo formato que v10: %Y-W%W-%w)
        for r in self:
            fecha = False
            if r.ano and r.semana:
                try:
                    fecha = datetime.strptime(f"{r.ano}-W{r.semana}-1", "%Y-W%W-%w")
                except ValueError:
                    fecha = False
            r.fecha_mps = fecha

    #     @api.depends('ano','semana')
    #     @api.one
    #     def _compute_fecha(self):
    #         if self.ano and self.semana:
    #            d=str(self.ano)+"-W"+str(self.semana)
    #  saco el dia que es lunes   de la semana y año en cuestion.
    #            self.fecha_mps=datetime.strptime(d + '-1', "%Y-W%W-%w")

    product_id = fields.Many2one("product.product", "Producto", required=True)
    ano = fields.Integer(string="Año", required=True)
    semana = fields.Integer(required=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    cantidad = fields.Float("Cantidad Prevista", digits="Product Unit of Measure")
    cantidad_ventas = fields.Float(digits="Product Unit of Measure")

    repetir = fields.Boolean("Repetir MPS", default=False)
    netea_mps = fields.Boolean(
        "Netear MPS",
        default=False,
        help="Si se marca Netear MPS, la diferencia entre MPS y ventas del periodo (semana), se pasan a la siguiente.",
    )
    fecha_mps = fields.Datetime(
        string="Fecha MPS", compute="_compute_fecha", readonly=True, store=True
    )
    state = fields.Selection(
        [("activo", "Activo"), ("cancelado", "Cancelado")],
        string="Estado",
        readonly=False,
        default="activo",
    )
