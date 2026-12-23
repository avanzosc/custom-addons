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
# from openerp import models, fields, api
# from dateutil.relativedelta import relativedelta
# import openerp.addons.decimal_precision as dp
# from datetime import datetime, timedelta


class SaleMrpSugerenciaSubconOrigen(models.Model):
    _name = "sale.mrp.sugerencia.subcon.origen"
    _description = "Sugerencias Ventas MRP Subcon Origen"
    _order = "product_id, ano, semana asc"

    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer(help="Semana origen de la necesidad")
    origen = fields.Char()
    fecha_necesaria = fields.Datetime(readonly=True, store=True)
    fecha_prevista = fields.Datetime(
        string="Fecha de Entrega Prevista",
        readonly=True,
        store=True,
        help="La fecha prevista se calcula para el lunes anterior a la fecha necesaria \n "
        "siempre que le plazo este dentro de la fecha actual y de la necesaria",
    )
    fecha_actual = fields.Datetime(readonly=True)
    fecha_pedido = fields.Datetime(
        help="Fecha del Pedido, segun la Fecha de Entrega Agrupada.",
    )
    fecha_agrupada = fields.Datetime(
        string="Fecha de Entrega Agrupada",
        help="Fecha agrupada segun el periodo de agrupacion marcado en Categoria/Producto \n"
        "Para agrupar, considera desde el lunes de la fecha prevista y mira pedidos anteriores \n "
        "dentro de las semanas de agrupacion \n"
        "Si tiene 2 semanas, considera esa misma mas la anterior (x=semana-1)",
    )
    agrupar_en = fields.Integer("Agrupar en", help="Semanas para agrupar pedidos")
    agrupado = fields.Integer(default=0)
    urgente = fields.Boolean(default=False, store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Entrega", help="Dias de entrega")
    # partner_id=fields.Many2one('res.partner',string="Partner")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    # precio_unit = fields.Float(string='Precio', digits=dp.get_precision('Product Price'))
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
    )
    #   stock_real = fields.Float("Stock Real",
    #                  related='product_id.qty_available',readonly=True)
    #   ent_previs = fields.Float("Entradas Previstas",
    #                  related='product_id.incoming_qty',readonly=True)
    #   sal_previs = fields.Float("Salidas  Previstas",
    #                  related='product_id.outgoing_qty',readonly=True)
    #   stock_virtu= fields.Float("Stock Previsto",
    #                  related='product_id.virtual_available',readonly=True)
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
    # Migracion v18: campo comentado, el modelo 'product.product.type' no existe en v18.
    #     product_type = fields.Many2one(comodel_name='product.product.type',
    #                                    string='Linea Producto')
    default_code = fields.Char("Referencia")
    stock_seguridad = fields.Float(
        "St.Segur", help="Stock de Seguridad", digits="Product Unit of Measure"
    )
    # v18: un campo related no admite selection=; se hereda de
    # product_id.dpto_sub. v10: selection=[('compras', 'Compras'), ('fabrica', 'Fabrica')]
    dpto_sub = fields.Selection(
        string="Dpto. responsable", related="product_id.dpto_sub", store=True
    )


class SaleMrpSugerenciaSubcon(models.Model):
    _name = "sale.mrp.sugerencia.subcon"
    _description = "Sugerencias Ventas MRP Subcontratacion"
    _order = "product_id, ano, semana asc"

    # --- Computes migrados a v18 ---
    def _compute_fecha_actual(self):
        ahora = fields.Datetime.now()
        for r in self:
            r.fecha_actual = ahora

    @api.depends("semana", "fecha_prevista", "fecha_necesaria")
    def _compute_urgente(self):
        for r in self:
            r.urgente = bool(
                r.fecha_prevista
                and r.fecha_necesaria
                and r.fecha_prevista >= r.fecha_necesaria
            )

    #     @api.depends('semana')
    #     @api.one
    #     def _compute_week(self):
    #         d=str(self.ano)+"-W"+str(self.semana)
    #  saco el dia que es lunes de la semana y año en cuestion.
    #         necesa=datetime.strptime(d + '-1', "%Y-W%W-%w")
    #         hoy=fields.datetime.now()
    #         if ( necesa-timedelta(self.dias+1) )>=hoy:  # sumo 1 a los dias, porque quiero que venga el dia antes.
    #            nec=necesa-timedelta(1)  # quito 1 porque tiene que estar el dia antes, en lunes
    #            lun=datetime.strptime( ( str(nec.strftime('%Y'))+"-W"+str(nec.strftime('%W')) )+'-1', "%Y-W%W-%w")  # saco el lunes de la fecha nec
    #            previs=lun
    #         else:
    #            previs=hoy+timedelta(self.dias)

    #         self.fecha_actual=hoy
    #       self.fecha_necesaria=necesa
    #       self.fecha_prevista=previs
    #         if self.fecha_prevista>=self.fecha_necesaria:
    #            self.urgente=True
    #         else:
    #            self.urgente=False

    product_id = fields.Many2one("product.product", "Producto")
    ano = fields.Integer(string="Año")
    semana = fields.Integer(help="Semana origen de la necesidad")
    #   fecha_necesaria = fields.Datetime(string='Fecha Necesaria',compute='_compute_week', readonly=True,store=True)
    fecha_necesaria = fields.Datetime(readonly=True, store=True)
    #   fecha_prevista = fields.Datetime(string='Fecha de Entrega Prevista',compute='_compute_week', readonly=True,store=True,
    fecha_prevista = fields.Datetime(
        string="Fecha de Entrega Prevista",
        readonly=True,
        store=True,
        help="La fecha prevista se calcula para el lunes anterior a la fecha necesaria \n "
        "siempre que le plazo este dentro de la fecha actual y de la necesaria",
    )
    fecha_actual = fields.Datetime(compute="_compute_fecha_actual", readonly=True)
    fecha_pedido = fields.Datetime(
        help="Fecha del Pedido, segun la Fecha de Entrega Agrupada.",
    )
    fecha_agrupada = fields.Datetime(
        string="Fecha de Entrega Agrupada",
        help="Fecha agrupada segun el periodo de agrupacion marcado en Categoria/Producto \n"
        "Para agrupar, considera desde el lunes de la fecha prevista y mira pedidos anteriores \n "
        "dentro de las semanas de agrupacion \n"
        "Si tiene 2 semanas, considera esa misma mas la anterior (x=semana-1)",
    )
    agrupar_en = fields.Integer("Agrupar en", help="Semanas para agrupar pedidos")
    agrupado = fields.Integer(default=0)
    urgente = fields.Boolean(compute="_compute_urgente", default=False, store=True)
    category = fields.Many2one(
        "product.category",
        string="Categoria",
        related="product_id.categ_id",
        readonly=True,
        store=True,
    )
    dias = fields.Integer("Dias de Entrega", help="Dias de entrega")
    # partner_id=fields.Many2one('res.partner',string="Partner")
    cantidad = fields.Float("Cantidad Sugerida", digits="Product Unit of Measure")
    # precio_unit = fields.Float(string='Precio', digits=dp.get_precision('Product Price'))
    coste = fields.Float(
        "Coste",
        related="product_id.standard_price",
        readonly=True,
        store=True,
        digits="Product Price",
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
        [
            ("pendiente", "Pendiente"),
            ("cancelado", "Cancelado"),
            ("realizado", "Realizado"),
        ],
        string="Estado",
        readonly=False,
        default="pendiente",
    )
    # Migracion v18: campo comentado, el modelo 'product.product.type' no existe en v18.
    #     product_type = fields.Many2one(comodel_name='product.product.type',
    #                                    string='Linea Producto')
    default_code = fields.Char("Referencia")
    stock_seguridad = fields.Float(
        "St.Segur", help="Stock de Seguridad", digits="Product Unit of Measure"
    )
    # v18: un campo related no admite selection=; se hereda de
    # product_id.dpto_sub. v10: selection=[('compras', 'Compras'), ('fabrica', 'Fabrica')]
    dpto_sub = fields.Selection(
        string="Dpto. responsable", related="product_id.dpto_sub", store=True
    )


#     @api.multi
#     def calcular_sugerencia_subcon(self):
#         self._cr.execute("DELETE FROM sale_mrp_sugerencia_subcon_origen")  # borro la tabla de mrp.sugerido.subcon
#         self._cr.execute("ALTER SEQUENCE sale_mrp_sugerencia_subcon_origen_id_seq RESTART with 1"   )
#         self._cr.execute("DELETE FROM sale_mrp_sugerencia_subcon")  # borro la tabla de mrp.sugerido.subcon
#         self._cr.execute("ALTER SEQUENCE sale_mrp_sugerencia_subcon_id_seq RESTART with 1"   )

#         print "Creando sugerencias de subcon.."
#         self.crear_sugerencias_subcon1()
#         self.crear_sugerencias_subcon2()

#     def crear_sugerencias_subcon1(self):
################ SUGERENCIAS DE SUBCONTRATACION #############################

#         sql="select product_id, ano , semana, necesidad nn, origen, categ_id \
#               from sale_mrp  \
#           where necesidad > 0 and tipo_producto='subcontratado' \
#               order by product_id,ano,semana"
#         self.env.cr.execute(sql)
#         res= self.env.cr.dictfetchall()
#         for r in res:
#             w_cant=float(r['nn'])
#             w_ano=r['ano']
#             w_sem=r['semana']
#             w_refer=r['product_id']
#             w_categ=r['categ_id']
#             w_origen=r['origen']

#             for refer in self.env['product.product'].search( [('id','=',w_refer ) ] ):
#                w_default_code=refer.default_code
#                w_coste=refer.standard_price
#                w_ss   =refer.stock_seguridad
#                w_dpto = refer.dpto_sub
#                w_lista=self.prepara_sugerencia_compra(refer)
#                w_agrupar=refer.get_agrupa_pedido()   #saco con la funcion que hemos definido el product.template
#                if w_agrupar is None:
#                   w_agrupar = 1

#                for n in w_lista:
#          ##print "nnnnnn =%s" %n
#                    w_prov =n['prov']
#                    w_dias =n['dias']
#                    w_can_min =n['can_min']

#  ########## CALCULO DE FECHAS ******************************************
#                    d=str(w_ano)+"-W"+str(w_sem)
#                    necesa=datetime.strptime(d + '-1', "%Y-W%W-%w")
#                    hoy=fields.datetime.now()
#                    if ( necesa-timedelta(w_dias+1) )>=hoy:  # sumo 1 a los dias, porque quiero que venga el dia antes.
#                       nec=necesa-timedelta(1)  # quito 1 porque tiene que estar el dia antes, en lunes
#                       lun=datetime.strptime( ( str(nec.strftime('%Y'))+"-W"+str(nec.strftime('%W')) )+'-1', "%Y-W%W-%w")  # saco el lunes de la fecha nec
#                       previs=lun
#                    else:
#                       previs=hoy+timedelta(w_dias)

#                    w_f=str(hoy)
#                    wffea=w_f[8:10]+"/"+w_f[5:7]+"/"+w_f[0:4]
#                    w_f=str(necesa)
#                    wffen=w_f[8:10]+"/"+w_f[5:7]+"/"+w_f[0:4]
#                    w_f=str(previs)
#                    wffep=w_f[8:10]+"/"+w_f[5:7]+"/"+w_f[0:4]
#                    if previs>=necesa:
#                       w_urgente=True
#                    else:
#                       w_urgente=False

#                    w_product_type=refer.product_type.id
#                    if not w_product_type:
#                        w_product_type=1

#                    w_estado='pendiente'
#                    sql="INSERT INTO sale_mrp_sugerencia_subcon_origen (default_code, product_id,ano,semana,cantidad, dias,agrupar_en, \
#                         category,agrupado,coste,fecha_necesaria,fecha_prevista,urgente,state,product_type, stock_seguridad, dpto_sub, origen) \
#                         VALUES ('%s',%s,%s,%s,%s,%s,%s,%s,%s,%s,'%s','%s',%s,'%s', %s, %s, '%s', '%s' ) "  %(w_default_code, r['product_id' ], w_ano,w_sem,w_cant, w_dias, w_agrupar, w_categ,0,w_coste,wffen, wffep, w_urgente,w_estado, w_product_type, w_ss, w_dpto, w_origen  )
#                    self._cr.execute(sql)

# Creo la tabla final de subcontratacion
#     def crear_sugerencias_subcon2(self):
################ AGRUPO LAS SUG. SUBCON --> pongo la fecha de agrupado #############################
#         compras_obj = self.env['sale.mrp.sugerencia.subcon.origen']

#         hoy=fields.datetime.now()

#         sql="select id, product_id, ano, semana,fecha_prevista,dias, agrupar_en  \
#               from sale_mrp_sugerencia_subcon_origen  \
#               where agrupado=0 \
#              order by product_id,ano,semana"
#         self.env.cr.execute(sql)
#         res= self.env.cr.dictfetchall()

#         for r in res:
#             w_id=r['id']
#             w_ano=r['ano']
#             w_sem=r['semana']
#             w_refer=r['product_id']
#             w_fecha=r['fecha_prevista']
#             w_dias =r['dias']
#             w_agrupar=r['agrupar_en']
#             if w_agrupar is None:
#                w_agrupar = 1

#             w_fec=datetime.strptime( w_fecha,"%Y-%m-%d %H:%M:%S" )  # Traduzco fecha a formato datetime

#             waa=w_fec.strftime("%Y")
#             wss=w_fec.strftime("%W")
#             d=str(waa)+"-W"+str(wss)
#             f_in=datetime.strptime(d + '-1', "%Y-W%W-%w")
# print "@@@@@@ f_in=%s    d=%s***" %(f_in,d)

#             w_fec_ini=f_in-timedelta( (w_agrupar-1)*7)   # como tengo la fecha del lunes de esa semana, resto 1 periodo a agrupar, para que se vaya a la semana anterior si tiene 2, o ...

# print "*********atras en ***** Ref:%s-agru:%s fecha:%s   *****" %(w_refer,w_agrupar,w_fec_ini)

#           consul_ids=compras_obj.search([('ano','>=',wano),('semana','>=',wsem),('product_id', '=', w_pro),('agrupado','=',1)], limit=1)

#             consul_ids=compras_obj.search([('fecha_agrupada','>=',w_fec_ini.strftime("%Y-%m-%d") ),('product_id', '=', w_refer),('agrupado','=',1)], limit=1)

#             if consul_ids:
# print "     ----- encontrado agrupado %s ---" %(compras_ids)
#                w_fec_agrupa=consul_ids.fecha_agrupada
#             else:
#                w_fec_agrupa=w_fecha

#             w_fec=datetime.strptime( w_fec_agrupa,"%Y-%m-%d %H:%M:%S" )  # Traduzco fecha a formato datetime
#             w_fec_pedido=w_fec-timedelta(w_dias)

#             if w_fec_pedido<hoy:
#                w_fec_pedido=hoy
#                w_fec_agrupa=w_fec_pedido+timedelta(w_dias)

#             compras_ids=compras_obj.search([('id','=',w_id)], limit=1)

#             val = {
#              'fecha_agrupada':w_fec_agrupa,
#              'fecha_pedido':w_fec_pedido,
#              'agrupado':1,
#             }
#             compras_ids.write(val)


# Ahora agrupo por periodo de agrupacion y misma referencia

#         sql="select product_id, ano, fecha_agrupada fec_ag, sum(cantidad) cant\
#          from sale_mrp_sugerencia_subcon_origen \
#          group by product_id, ano, fecha_agrupada"
#         self.env.cr.execute(sql)
#         res= self.env.cr.dictfetchall()
#         for r in res:
#             w_cant=float(r['cant'])
#             w_ano=r['ano']
#             w_refer=r['product_id']
#             w_fecha_agru=r['fec_ag']
#             if w_cant is None:
#                w_cant=0


#             sql2="select default_code dc, dias di, agrupar_en ae, \
#               category ca, agrupado ag,coste co, fecha_necesaria fn, fecha_prevista fp, urgente ur,product_type pt, stock_seguridad ss, \
#               dpto_sub dpto   \
#               from sale_mrp_sugerencia_subcon_origen where product_id = %s and fecha_agrupada= '%s' order by fecha_necesaria ASC limit 1" %(w_refer, w_fecha_agru )
#             self.env.cr.execute(sql2)
#             res2= self.env.cr.dictfetchall()
#             for s in res2:
#                w_default_code = s['dc']
#                w_dias = s['di']
#                w_agrupar = s['ae']
#                if w_agrupar is None:
#                   w_agrupar = 1
#                w_categ = s['ca']
#                w_agrupado = 1
#                w_coste = s['co']
#                wffen = s['fn']
#                wffep = s['fp']
#                w_urgente = s['ur']
#                w_product_type = s['pt']
#                w_ss = s['ss']
#                wdpto_sub = s['dpto']

#                w_fecha_0 = wffep[:10]
#                w_fecha_time = datetime.strptime( w_fecha_0,"%Y-%m-%d" )  # Traduzco fecha a formato datetime

#              w_sem=int(w_fecha_time.strftime("%W") )
#                w_sem=w_fecha_time.isocalendar()[1]

#             w_estado='pendiente'
#   NULLIF(%s,-1) graba el valor de %s, o null si es -1, que previamente ponemos con un if xxx is None: x = -1
#             sql="INSERT INTO sale_mrp_sugerencia_subcon (default_code, product_id, ano, semana, cantidad, dias , agrupar_en, \
#               category, agrupado, coste, fecha_necesaria, fecha_prevista, urgente, state, product_type, stock_seguridad, \
#               dpto_sub ) \
#               VALUES ('%s', %s, %s, %s, %s, %s, NULLIF(%s, -1), %s, %s, %s, '%s', '%s', %s, '%s',  %s,  %s,  '%s' ) "  %(w_default_code,  w_refer, w_ano, w_sem, w_cant, w_dias, w_agrupar, w_categ, w_agrupado, w_coste, wffen, wffep, w_urgente, w_estado, w_product_type, w_ss, wdpto_sub )
#             self._cr.execute(sql)

#     def prepara_sugerencia_compra(self,refer):

#         resul=[]
#         w_proveedor=None
#         sequence = False
#         res={}
#         for supplier in refer.seller_ids:
#             if not sequence or sequence and sequence > supplier.sequence:
#                 sequence = supplier.sequence
#                 res['prov']=supplier.name.id
#                 w_dias=supplier.delay
#                 if not w_dias or w_dias<=0 or w_dias==None:
#                    w_dias=1  # pongo por defecto 1 si no tiene nada el prov
#                 res['dias']=w_dias
#                 res['precio']=supplier.price
#                 res['can_min'] = supplier.min_qty if supplier.min_qty else 1
#                 resul.append(res)
#         if not refer.seller_ids:  # por si acaso no existe prov
#           res['prov']='null'
#           res['dias']=0
#           res['precio']=0
#           res['can_min'] = 0
#           resul.append(res)
#         return resul
