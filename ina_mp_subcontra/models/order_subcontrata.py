# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
# Lineas largas en el codigo v10 comentado:
# ruff: noqa: E501
from odoo import _, api, fields, models
from odoo.exceptions import UserError

# Migracion v18: solo se migran modelos y campos (con sus computes).
# Onchanges, create/copy/unlink, acciones y logica de stock quedan comentados
# con el codigo v10 original.


class OrderSubcontrata(models.Model):
    _name = "order.subcontrata"
    _inherit = ["mail.thread"]  # Para poner historia abajo
    _description = "Orden de Subcontratacion"

    # v10: FIELDS_STATES = {'done': [('readonly', True)],
    #                       'cancel': [('readonly', True)]}
    # En v18 no existe el atributo "states" en los campos (se hace en vistas).

    @api.depends("listas_ids.stock_ok_linea")
    def _compute_stock_ok(self):
        for orden in self:
            orden.stock_ok = bool(orden.listas_ids) and all(
                orden.listas_ids.mapped("stock_ok_linea")
            )

    @api.depends("rutas_ids")
    def _compute_lineas_creadas(self):
        # Si tengo rutas pongo que ya estan creadas y aparece el boton de
        # confirmar
        for orden in self:
            orden.lineas_creadas = bool(orden.rutas_ids)

    @api.depends("listas_ids.product_id.standard_price", "recibido")
    def _compute_coste_material(self):
        for orden in self:
            orden.coste_material = sum(
                orden.recibido * linea.product_id.standard_price
                for linea in orden.listas_ids
            )

    @api.depends(
        "rutas_ids.recibido",
        "rutas_ids.deshecho",
        "rutas_ids.precio_partner",
        "rutas_ids.factor_subcon",
    )
    def _compute_coste_ruta(self):
        for orden in self:
            orden.coste_ruta = sum(
                (linea.recibido + linea.deshecho)
                * (linea.precio_partner * linea.factor_subcon)
                for linea in orden.rutas_ids
            )

    @api.depends("coste_material", "coste_ruta", "recibido")
    def _compute_coste_unitario(self):
        for orden in self:
            orden.coste_unitario = (
                (orden.coste_material + orden.coste_ruta) / orden.recibido
                if orden.recibido
                else 0.0
            )

    @api.depends("coste_unitario", "product_id")
    def _compute_recargo(self):
        # Los campos "recargo" (producto) y "recargo_su" (categoria) venian de
        # otro modulo v10; si no existen en v18 el recargo es 0.
        for orden in self:
            product = orden.product_id
            w_recargo = 0
            if "recargo" in product._fields and product.recargo:
                w_recargo = product.recargo
            elif (
                "recargo_su" in product.categ_id._fields and product.categ_id.recargo_su
            ):
                w_recargo = product.categ_id.recargo_su
            orden.coste_recargo = w_recargo * orden.coste_unitario / 100

    code = fields.Char(string="Num. Orden", required=True, default="/", readonly=True)
    state = fields.Selection(
        selection=[
            ("draft", "Borrador"),
            ("cancel", "Cancelado"),
            ("confirmado", "Confirmado"),
            ("parcial", "Recepcion Parcial"),
            ("done", "Recepcionado"),
        ],
        default="draft",
        string="Estado",
        copy=False,
        tracking=True,
    )
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Producto",
        domain=[("tipo_comp_fab", "=", "subcontratado")],
    )
    cantidad = fields.Float(digits="Product Unit of Measure", default=0, required=True)
    recibido = fields.Float(
        string="Qt. Recibida",
        digits="Product Unit of Measure",
        default=0,
        required=True,
        copy=False,
    )
    reci_total = fields.Float(
        string="Qt. Pendiente", digits="Product Unit of Measure", default=0
    )
    location_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubicacion Subc.Salida",
        required=True,
        domain=[("ubi_es_subcontrata", "=", True)],
    )
    location_entrada_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubicacion Subc.Entrada",
        required=True,
        domain=[("ubi_es_subcontrata", "=", True)],
    )
    date = fields.Datetime(string="Fecha", required=True, default=fields.Datetime.now)
    stock_real = fields.Float(
        related="product_id.qty_available",
        help="Stock Real",
        digits="Product Unit of Measure",
    )
    move_lines = fields.One2many(
        comodel_name="stock.move",
        inverse_name="subcontrata_id",
        string="Movimientos Stock",
    )
    rutas_ids = fields.One2many(
        comodel_name="order.subcontrata.ruta",
        inverse_name="subcontrata_id",
        string="Rutas Subcontratacion",
    )
    listas_ids = fields.One2many(
        comodel_name="order.subcontrata.lista",
        inverse_name="subcontrata_id",
        string="LdM Subcontratacion",
    )
    ruta_historia_ids = fields.One2many(
        comodel_name="order.subcontrata.ruta.historia",
        inverse_name="subcontrata_id",
        string="Historia Rutas ids",
    )
    lista_historia_ids = fields.One2many(
        comodel_name="order.subcontrata.lista.historia",
        inverse_name="subcontrata_id",
        string="Historia Listas ids",
    )
    lista_material_ids = fields.One2many(
        comodel_name="stock.move",
        inverse_name="lista_material_id",
        string="Lista Material",
        copy=False,
    )
    terminado_ids = fields.One2many(
        comodel_name="stock.move",
        inverse_name="subcontrata_id",
        string="Producto Fabricado",
        copy=False,
    )
    lineas_creadas = fields.Boolean(compute="_compute_lineas_creadas")
    origen = fields.Char()
    nota = fields.Text(string="Nota Orden", help="Nota orden de subcontratacion ")
    name = fields.Char(string="Nombre", related="code")
    agrupar_partner = fields.Boolean(
        string="Agrupar por Partner",
        default=False,
        help="Si agrupas por partner significa que cuando recepciones la primera "
        "ruta, se recepcionan todas las del mismo partner",
    )
    # Migracion v18: el modelo 'stock.transferencia' (modulo v10 externo) no
    # existe en v18. La columna transfer_id se conserva en BD sin usar.
    # transfer_id = fields.Many2one('stock.transferencia',
    #     string='Tranferencia Stock', copy=False,
    #     states={'done': [('readonly', True)], 'cancel': [('readonly', True)]}, )
    stock_ok = fields.Boolean(
        string="Existencias OK",
        help="Si esta marcado estan todas las existencias OK en la ubicacion de "
        "salida y puede ser confirmada",
        compute="_compute_stock_ok",
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner", string="Partner", readonly=True
    )
    plano = fields.Char(help="Plano en el momento de crear la orden")
    coste_material = fields.Float(compute="_compute_coste_material")
    coste_ruta = fields.Float(compute="_compute_coste_ruta")
    coste_unitario = fields.Float(
        compute="_compute_coste_unitario", digits="Product Price"
    )
    coste_recargo = fields.Float(
        string="Recargo", digits="Product Price", compute="_compute_recargo"
    )

    _sql_constraints = [
        (
            "order_subcontrata__unique_code",
            "UNIQUE (code)",
            "El codigo debe ser unico!",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("cantidad") == 0:  # dejo que ponga menor que 0
                raise UserError(_("La cantidad tiene que ser mayor que 0. "))
            if vals.get("code", "/") == "/":
                vals["code"] = self.env["ir.sequence"].next_by_code("order.subcontrata")
        return super().create(vals_list)

    def copy(self, default=None):
        # Una orden nueva de la secuencia por cada registro copiado
        new_orders = self.browse()
        for orden in self:
            vals = dict(default or {})
            vals["code"] = self.env["ir.sequence"].next_by_code("order.subcontrata")
            new_orders |= super(OrderSubcontrata, orden).copy(vals)
        return new_orders


# --- Codigo v10 comentado (models/order_subcontrata.py l.142-612) ---
#     @api.multi
#     @api.onchange('product_id')
#     def onchange_product_id(self):
#         self.location_id = self.product_id.ubicacion_salida_id
#         self.location_entrada_id = self.product_id.ubicacion_entrada_sub_id
#
#     (create y copy migrados a v18 arriba)
#
#     @api.multi
#     def unlink(self):
#         raise exceptions.Warning(
#               _("No se puede borrar una orden. Tienes que cancelar." ))
# #       for orden in self:
# #           if orden.state != 'draft':
# #               raise exceptions.Warning(
# #                   _("No puedes borrar una orden que no este en modo Borrador." ))
#         return super(OrderSubcontrata, self).unlink()
#
#
#
#     def action_crear_linea_antes(self):
#
#       if self.rutas_ids or self.listas_ids:
#          raise exceptions.Warning(
#            _('Ya tiene rutas / Listas Creadas '))
#
#       ruta_obj= self.env['order.subcontrata.ruta']
#       lista_obj= self.env['order.subcontrata.lista']
# ####RUTA
#       w_secuen = 0
#       w_dias=0
#       for r in self.product_id.subcontrata_id:
#           w_secuen += 1
# #         w_dias += r.dias_entrega
#           val={
#               'subcontrata_id':self.id,
#               'tarifa_sub_id':r.tarifa_sub_id.id,
#               'precio_partner':r.tarifa_sub_id.precio_partner,
#               'factor_subcon':r.factor_subcon,
#               'ubicacion_destino_id':r.ubicacion_destino_id.id,
#               'recibido':0,
#               'inicial':self.cantidad if w_secuen==1 else 0,
#               'deshecho':0,
#               'secuencia':w_secuen,
#               'dias_entrega': r.dias_entrega,
#               'ver_desglose': r.ver_desglose,
#               'uom_id': r.uom_id.id,
#           }
#           ruta_obj.create(val)
#
#
#     def crear_ruta_BORRAR (self, product_id, w_secuen):
#
#       ruta_obj= self.env['order.subcontrata.ruta']
#
#       if not w_secuen or w_secuen is None:
#          w_secuen=1
#
#       cond = [('product_id','=',product_id.id ), ('secuencia','=', w_secuen),('cant_minima','<=',self.cantidad)  ]
#       if self.partner_subcontrata_id:
#          cond.append( ('partner_subcontrata_id','=', self.partner_subcontrata_id.id ) )
#
#       tari_ids = self.env['product.subcontrata.ruta'].search( cond, order="cant_minima DESC", limit=1 )
#       if not tari_ids:
#          cond = [('product_id','=',product_id.id ), ('secuencia','=', w_secuen),('cant_minima','<=',self.cantidad)  ]
#          tari_ids = self.env['product.subcontrata.ruta'].search( cond, order="cant_minima DESC", limit=1 )
#
#
#       for r in tari_ids:
#
#           val={
#               'subcontrata_id':self.id,
#               'tarifa_sub_id':r.tarifa_sub_id.id,
#               'precio_partner':r.tarifa_sub_id.precio_partner,
#               'factor_subcon':r.factor_subcon,
#               'ubicacion_destino_id':r.ubicacion_destino_id.id,
#               'recibido':0,
#               'inicial':self.cantidad if w_secuen==1 else 0,
#               'deshecho':0,
#               'secuencia':r.secuencia,
#               'dias_entrega': r.dias_entrega,
#               'ver_desglose': r.ver_desglose,
#               'uom_id': r.uom_id.id,
#           }
#           ruta_obj.create(val)
#
#     def crear_ruta (self, product_id, w_secuen):
#
#       ruta_obj= self.env['order.subcontrata.ruta']
#
#       if not w_secuen or w_secuen is None:
#          w_secuen=1
#
#       cond = [('product_id','=',product_id.id ), ('secuencia','=', w_secuen),('cant_minima','<=',self.cantidad), ('tarifa_activa','=', True)  ]
#
#       tari_ids = self.env['product.subcontrata.ruta'].search( cond, order="cant_minima DESC", limit=1 )
#       if not tari_ids:
#          cond = [('product_id','=',product_id.id ), ('secuencia','=', w_secuen),('cant_minima','<=',self.cantidad)  ]
#          tari_ids = self.env['product.subcontrata.ruta'].search( cond, order="cant_minima DESC", limit=1 )
#          if not tari_ids:
#             raise exceptions.Warning(  _('No se encuentra ruta, comprueba que existe  y la cantidad sea correcta. '))
#
#       for r in tari_ids:
#
#           val={
#               'subcontrata_id':self.id,
#               'tarifa_sub_id':r.tarifa_sub_id.id,
#               'precio_partner':r.tarifa_sub_id.precio_partner,
#               'factor_subcon':r.factor_subcon,
#               'ubicacion_destino_id':r.ubicacion_destino_id.id,
#               'recibido':0,
#               'inicial':self.cantidad if w_secuen==1 else 0,
#               'deshecho':0,
#               'secuencia':r.secuencia,
#               'dias_entrega': r.dias_entrega,
#               'ver_desglose': r.ver_desglose,
#               'uom_id': r.uom_id.id,
#           }
#           ruta_obj.create(val)
#
#           if w_secuen==1:
#              self.write({'partner_id':r.tarifa_sub_id.partner_subcontrata_id.id })
#
#     def action_crear_linea(self):
#
#       if self.rutas_ids or self.listas_ids:
#          raise exceptions.Warning(
#            _('Ya tiene rutas / Listas Creadas '))
#
#       lista_obj= self.env['order.subcontrata.lista']
# ####RUTA
#       sql="select secuencia from product_subcontrata_ruta where product_id ='%s' group by secuencia order by secuencia" %( self.product_id.product_tmpl_id.id )
#       self.env.cr.execute(sql)
#       res=self.env.cr.dictfetchall()
#       for e in res:
#           w_secuen = e['secuencia']
#           self.crear_ruta(self.product_id.product_tmpl_id, w_secuen)
#
#
# ####LISTA LdM
#       for r in self.product_id.bom_ids.bom_line_ids:
#
#           if r.product_id.bom_ids.type=="phantom":
#              for f in r.product_id.bom_ids.bom_line_ids:
#                  cant_ldm_padre= r.product_id.bom_ids.product_qty
#                  if not cant_ldm_padre:
#                     cant_ldm_padre = 1
#                  cant_lista = ( (f.product_qty * self.cantidad) / cant_ldm_padre ) * r.product_qty   # multiplico por la cantidad del fantasma padre
#                  val={
#                      'subcontrata_id':self.id,
#                      'product_id':f.product_id.id,
#                      'product_qty':cant_lista,
#                      'cantidad_ldm':f.product_qty / cant_ldm_padre,
#                  }
#                  lista_obj.create(val)
#           else:
#              cant_ldm_padre= self.product_id.bom_ids.product_qty
#              if not cant_ldm_padre:
#                 cant_ldm_padre = 1
#              cant_lista = (r.product_qty * self.cantidad) / cant_ldm_padre
#              val={
#                  'subcontrata_id':self.id,
#                  'product_id':r.product_id.id,
#                  'product_qty':cant_lista,
#                  'cantidad_ldm':r.product_qty / cant_ldm_padre,
#              }
#              lista_obj.create(val)
#       self._genera_transferencia()
#
#       self._generate_moves()  # Genero los movimientos
#       self.action_assign()    # Reservo la lista de material
#
#     @api.multi
#     def action_assign(self):
#         for move in self.lista_material_ids:
#             move_to_assign = move.filtered(lambda x: x.state in ('confirmed', 'waiting', 'assigned') and x.subcon_salida_inael==True )
#             move_to_assign.action_assign()
#         return True
#
#     @api.multi
#     def action_renumerar(self, vals):
#         wse=0
#         for r in self.rutas_ids:
#             wse += 1
#             r.write({'secuencia':wse})
#
#
#     @api.multi
#     def action_cancelar(self):
#         if any(prep.recibido > 0 for prep in self):
#            raise UserError(
#               _('No puede cancelar cuando se ha recibido cantidades. ')
#               )
# #       wubi_destino_id = self.location_id.id
#         for move in self.lista_material_ids:
#             if move.state in ('done', 'cancel'):
#                  continue   # los hechos paso de ellos.
#
# #           move.write( {'location_dest_id': wubi_destino_id } )   # Modifico la ubicacion destino y pongo la salida de la Orden
# #           move.action_confirm()  # confirmo
# #           move.action_done()     # ejecuto
#             move.action_cancel()   # cancelo
#
#         for movi in self:   #  Busco el producto terminado, para cancelar lo que queda pendiente
#                termi_moves = movi.terminado_ids.filtered(lambda x: x.state not in ('done', 'cancel'))
# #      la lista de materiales la hago antes, arriba.
# #              lista_moves = movi.lista_material_ids.filtered(lambda x: x.state not in ('done', 'cancel'))
# #              (termi_moves | lista_moves).action_cancel()
#                (termi_moves).action_cancel()   # Cancelo el movimiento de productos terminados.
#
#         if self.transfer_id:   # cancelo la orden de transferencia agrupada
#            self.transfer_id.action_cancel()
#
#         self.write({'state':'cancel'})
#
#     @api.multi
#     def action_cerrar(self):
#         self._revertir_moves()
#         self.write({'state':'done'})
#         if self.coste_unitario and (self.cantidad - self.recibido)>0:
#            w_precio_medio1 = (self.coste_unitario * self.recibido ) + ( (self.stock_real - self.recibido)* self.product_id.standard_price)
#            w_precio_medio = w_precio_medio1 / self.stock_real
#            self.product_id.standard_price = w_precio_medio + self.coste_recargo
#            self.product_id.ultimo_precio_compra = w_precio_medio + self.coste_recargo
#
#
#            coste_ids = self.env['product.costes'].search( [('product_id', '=', self.product_id.id)], limit=1)
#            for cos in coste_ids:
#                val={
#                    'precio_medio':w_precio_medio,
#                    'coste_estandar':w_precio_medio,
#                    'ultimo_precio_compra':0,
#                    'coste_sub_acum':0,
#                    'coste_mo':0,
#                    'subcon_1':0,
#                    'coste_recargo':0,
#                    'coste_mp_acum':0,
#                    'coste_sub_acum':0,
#                    'coste_recargo_acum':0,
#                    'coste_recargo_no_acum':0,
#                }
#                cos.write(val)
#
#     @api.multi
#     def _revertir_moves(self):
#
#          wubi_destino_id = self.location_id.id
#
#          for move in self.lista_material_ids:
#             if move.state in ('done', 'cancel'):
#                continue   # los hechos paso de ellos.
#
#             move.write( {'location_dest_id': wubi_destino_id } )   # Modifico la ubicacion destino y pongo la salida de la Orden
#             move.action_confirm()  # confirmo
#             move.action_done()     # ejecuto
#
#          for movi in self:   #  Busco el producto terminado, para cancelar lo que queda pendiente
#              termi_moves = movi.terminado_ids.filtered(lambda x: x.state not in ('done', 'cancel'))
# #    la lista de materiales la hago antes, arriba.
# #            lista_moves = movi.lista_material_ids.filtered(lambda x: x.state not in ('done', 'cancel'))
# #            (termi_moves | lista_moves).action_cancel()
#              (termi_moves).action_cancel()   # Cancelo el movimiento de productos terminados.
#
#     @api.multi
#     def action_validar(self):
#         self.plano = self.product_id.plano
#         for orden in self:
#             if orden.state != 'draft':
#                 raise exceptions.Warning(
#                     _("No puedes validar una orden que no este en modo Borrador." ))
#
# #       self._generate_moves()
#
#         for move in self.lista_material_ids:
#             move_to_done = move.filtered(lambda x: x.state in ('confirmed', 'waiting', 'assigned') and x.location_id == self.location_id )
#             move_to_done.action_done()
#
#         self.write({'state':'confirmado'})
#
#     @api.multi
#     def action_view_stock_moves(self):
#         products = self.mapped('terminado_ids')
#         products+= self.mapped('lista_material_ids')
#         action = self.env.ref('stock.act_product_stock_move_open').read()[0]
#         if products:
#             action['context'] = {'default_product_id': products.ids[0]}
#
#         action['domain'] = [('id', 'in', products.ids)]
#         return action
#
#     @api.multi
#     def _generate_moves(self):
#         wsub="Virtual%subcon%"
#         sql="select id from stock_location where complete_name ilike '%s' limit 1" %(wsub)
#         self.env.cr.execute(sql)
#         res=self.env.cr.dictfetchall()
#         existe=False
#         for e in res:
#             existe=True
#             wubi_id = e['id']
#         if not existe:
#                 raise exceptions.Warning(
#                     _("No existe la Ubicacion Virtual/Subcontratacion." ))
#
#         #wsub='%subcon%entrada%'
#         #sql="select id from stock_location where complete_name ilike '%s' limit 1" %(wsub)
#         #self.env.cr.execute(sql)
#         #res=self.env.cr.dictfetchall()
#         #existe=False
#         #for e in res:
#             #existe=True
#             #wubi_entrada_id = e['id']
#         #if not existe:
#                 #raise exceptions.Warning(
#                     #_("No existe la Subcontratacion/Entrada." ))
#
#         wubi_entrada_id = self.location_entrada_id.id
#         wubi_salida_id = self.location_id.id
#
#         #wsub='%subcon%salida%'
#         #sql="select id from stock_location where complete_name ilike '%s' limit 1" %(wsub)
#         #self.env.cr.execute(sql)
#         #res=self.env.cr.dictfetchall()
#         #existe=False
#         #for e in res:
#             #existe=True
#             #wubi_salida_id = e['id']
#         #if not existe:
#                 #raise exceptions.Warning(
#                     #_("No existe la Subcontratacion/Salida." ))
#
#         sql="select ubicacion_destino_id id, secuencia from order_subcontrata_ruta where subcontrata_id=%s order  by id,secuencia ASC limit 1 " %(self.id )
#         self.env.cr.execute(sql)
#         res=self.env.cr.dictfetchall()
#         existe=False
#         for e in res:
#             existe=True
#             wubi_consumo_id = e['id']
#         if not existe:
#                 raise exceptions.Warning(
#                     _("No existe la Ubicacion de Consumo de Materiales." ))
#
#         for production in self:
#             production._genera_final_moves(wubi_id, wubi_entrada_id)
#             production._genera_lineas_moves(wubi_consumo_id, wubi_salida_id, False, True)  # 21/05/2022 Pongo false antes True # El segundo es True si es el movimiento salida de Inael
#             production._genera_lineas_moves(wubi_id, wubi_consumo_id, False, False)
#
#         return True
#
#     def _genera_final_moves(self, wubi_id, wubi_entrada_id):
#         val= {
#             'name': self.code,
#             'date': self.date,
#             'date_expected': self.date,
#             'product_id': self.product_id.id,
#             'product_uom': self.product_id.uom_id.id,
#             'product_uom_qty': self.cantidad,
#             'location_id': wubi_id,
#             'location_dest_id': wubi_entrada_id,
#             'move_dest_id':  False,
#             'procurement_id': False,
#             'subcontrata_id':self.id,
#             'origin': self.code,
#             'price_unit':self.product_id.standard_price,
#             'subcon_salida_inael': False ,
#             #'group_id': self.procurement_group_id.id,
#         }
#         move = self.env['stock.move'].create(val)
#         move.action_confirm()
#         return move
#
#     def _genera_lineas_moves(self, wubi_consumo_id, wubi_salida_id, transferir, subcon_salida_inael):
#         sw=0
#         for lin in self.listas_ids:
#             sw +=1
#             val= {
#             'sequence': sw,
#             'name': self.code,
#             'date': self.date,
#             'date_expected': self.date,
#             'product_id': lin.product_id.id,
#             'product_uom': lin.product_id.uom_id.id,
#             'product_uom_qty': lin.product_qty,
#             'location_id': wubi_salida_id,
#             'location_dest_id': wubi_consumo_id,
#             'move_dest_id':  False,
#             'subcontrata_id':self.id,
#             'procurement_id': False,
#             'lista_material_id':self.id,
#             'origin': self.code,
#             'cantidad_ldm':lin.cantidad_ldm,
#             'subcon_salida_inael':subcon_salida_inael,
#
#             #'group_id': self.procurement_group_id.id,
#             }
#             move = self.env['stock.move'].create(val)
#             move.action_confirm()
#             if transferir:
#                move.action_done()   # si es para transferir de salida a ....,   ejecuto el movimiento
#         return move
#
#     @api.multi
#     def post_inventory(self):   #  ### Creo que no funciona aqui, funcionara el original de mrp
#         for order in self:
#             moves_not_to_do = order.lista_material_ids.filtered(lambda x: x.state == 'done')
#             moves_to_do = order.lista_material_ids.filtered(lambda x: x.state not in ('done', 'cancel'))
#             moves_to_do.action_done()
#             moves_to_do = order.lista_material_ids.filtered(lambda x: x.state == 'done') - moves_not_to_do
#             #order._cal_price(moves_to_do)
#             moves_to_finish = order.terminado_ids.filtered(lambda x: x.state not in ('done','cancel'))
#             moves_to_finish.action_done()
#
#             for move in moves_to_finish:
#                 #Group quants by lots
#                 lot_quants = {}
#                 raw_lot_quants = {}
#                 quants = self.env['stock.quant']
#                 for move_raw in moves_to_do:
#                     quants |= move_raw.quant_ids.filtered(lambda x: x.qty > 0.0)
#                     move.quant_ids.sudo().write({'consumed_quant_ids': [(6, 0, [x.id for x in quants])]})
#             #order.action_assign()
#         for production in self:
#             move_to_assign = production.lista_material_ids.filtered(lambda x: x.state in ('confirmed', 'waiting', 'assigned'))
#             move_to_assign.action_assign()
#         return True
#
#     @api.multi
#     def _genera_transferencia(self):
#
#       ubica_salida=1744  # La ubicacion 1744 (sub_salida), se ha archivado
#
#       if self.location_id.id!=ubica_salida:   # si la ubicacion origen no es sub_salida, no hacemos transfer.
#          return
#
#       transf_obj=self.env['stock.transferencia']
#       transf_lineas_obj=self.env['stock.transferencia.linea']
#
#       hoy=fields.datetime.now()
#       w_name = "Subcon "+self.code
#
#       val = {
#               'name': w_name,
#               'location_dest_id': ubica_salida,
#       }
#       orden_transfer = transf_obj.create(val)
#
#       for linea in self.listas_ids:
# # Añado la cabecera
# # creada la cabecera, añado la linea
#         val = {
#               'transfer_id': orden_transfer.id,
#               'product_id': linea.product_id.id,
# #             'location_id': w_id_orig,
#               'cantidad': linea.product_qty,
#         }
#         transf_lineas_obj.create(val)
#
#       self.write({ 'transfer_id':orden_transfer.id })
# --- Fin codigo v10 comentado ---


class OrderSubcontrataRuta(models.Model):
    _name = "order.subcontrata.ruta"
    _description = "Rutas de Subcontratacion"
    _order = "secuencia"

    @api.depends("subcontrata_id.state", "pendiente")
    def _compute_poder_recepcionar(self):
        for ruta in self:
            # Si no queda nada para recepcionar, quito el camioncito
            ruta.recepcionar = (
                ruta.subcontrata_id.state in ("confirmado", "parcial")
                and ruta.pendiente != 0
            )

    @api.depends("subcontrata_id.lineas_creadas")
    def _compute_editar(self):
        for ruta in self:
            ruta.editar = not ruta.subcontrata_id.lineas_creadas

    @api.depends("recibido", "deshecho", "inicial", "secuencia")
    def _compute_pendiente(self):
        for ruta in self:
            primera = self.search(
                [("subcontrata_id", "=", ruta.subcontrata_id.id)],
                order="secuencia ASC",
                limit=1,
            )
            if ruta.id != primera.id:
                # Si no es la primera, miro la anterior y lo pongo como
                # inicial, y calculo lo pendiente (igual que en v10)
                anterior = self.search(
                    [
                        ("subcontrata_id", "=", ruta.subcontrata_id.id),
                        ("secuencia", "=", ruta.secuencia - 1),
                    ],
                    limit=1,
                )
                if ruta.inicial != anterior.recibido:
                    ruta.inicial = anterior.recibido
            ruta.pendiente = ruta.inicial - ruta.recibido - ruta.deshecho

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Subcontratacion", ondelete="cascade"
    )
    tarifa_sub_id = fields.Many2one(
        comodel_name="product.subcontrata.tarifa",
        string="Tarifa Aplicada",
        ondelete="restrict",
    )
    factor_subcon = fields.Float(
        string="Factor Subcontratacion",
        digits="Product Price",
        help="El precio de la compra = Factor * precio del prov. * unidades ",
    )
    ubicacion_destino_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubic. Destino",
        domain=[("ubi_es_subcontrata", "=", True)],
        help="Ubicacion destino de Subcontratacion.",
    )
    inicial = fields.Float(
        string="Qt. Inicial", digits="Product Unit of Measure", default=0
    )
    recibido = fields.Float(
        string="Qt. Recibida", digits="Product Unit of Measure", default=0
    )
    pendiente = fields.Float(
        string="Qt. Pendiente",
        digits="Product Unit of Measure",
        compute="_compute_pendiente",
    )
    deshecho = fields.Float(
        string="Qt. Deshecho", digits="Product Unit of Measure", default=0
    )
    secuencia = fields.Integer()
    recepcionar = fields.Boolean(
        string="Se puede recepcionar", compute="_compute_poder_recepcionar"
    )
    precio_partner = fields.Float(digits="Product Price")
    editar = fields.Boolean(compute="_compute_editar")
    impreso = fields.Boolean(default=False)
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Partner",
        related="tarifa_sub_id.partner_subcontrata_id",
        readonly=True,
        store=True,
    )
    dias_entrega = fields.Integer()
    date_plan = fields.Datetime(string="Fecha Planificada")
    ver_desglose = fields.Boolean(
        default=False,
        help="Permite ver el desglose de precios en la orden listada",
    )
    uom_id = fields.Many2one(comodel_name="uom.uom", string="Ud. en Factor")
    # v10 tenia _compute_nota pero no existian los campos nota / nota_si en
    # este modelo, por lo que el metodo no se usaba.
    state = fields.Selection(
        string="Estado",
        related="subcontrata_id.state",
    )


class OrderSubcontrataLista(models.Model):
    _name = "order.subcontrata.lista"
    _description = "LdM de Subcontratacion"

    @api.depends("subcontrata_id.lineas_creadas")
    def _compute_editar(self):
        for lista in self:
            lista.editar = not lista.subcontrata_id.lineas_creadas

    @api.depends(
        "stock_real", "product_id", "product_qty", "subcontrata_id.location_id"
    )
    def _compute_stock_ok_linea(self):
        quant_obj = self.env["stock.quant"]
        for linea in self:
            quants = quant_obj.search(
                [
                    ("location_id", "=", linea.subcontrata_id.location_id.id),
                    ("product_id", "=", linea.product_id.id),
                ]
            )
            stock = sum(quants.mapped("quantity"))
            linea.stock_linea = stock
            linea.stock_ok_linea = stock >= linea.product_qty

    subcontrata_id = fields.Many2one(
        comodel_name="order.subcontrata", string="Subcontratacion", ondelete="cascade"
    )
    product_id = fields.Many2one(
        comodel_name="product.product", string="Producto", required=True
    )
    product_qty = fields.Float(
        string="Cantidad",
        default=1.0,
        digits="Product Unit of Measure",
        required=True,
    )
    cantidad_ldm = fields.Float(
        string="Cantidad en LdM", digits="Product Unit of Measure"
    )
    editar = fields.Boolean(compute="_compute_editar")
    stock_ok_linea = fields.Boolean(
        string="Existencias OK",
        help="Si esta marcado estan todas las existencias OK para ser transferidas",
        compute="_compute_stock_ok_linea",
    )
    stock_linea = fields.Float(
        string="Stock en Salida ",
        compute="_compute_stock_ok_linea",
        digits="Product Unit of Measure",
    )
    stock_real = fields.Float(
        related="product_id.qty_available",
        help="Stock Real",
        digits="Product Unit of Measure",
    )
    state = fields.Selection(
        string="Estado",
        related="subcontrata_id.state",
    )
