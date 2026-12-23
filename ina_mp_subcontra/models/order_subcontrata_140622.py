# Migracion v18: fichero v10 no cargado por el modulo, se deja comentado.
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# # Copyright 2015 Guewen Baconnier
# # Copyright 2016 Lorenzo Battistini - Agile Business Group
# # Copyright 2016 Alessio Gerace - Agile Business Group
# # License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# from odoo import api, exceptions, fields, models, _
# from odoo.exceptions import Warning as UserError
# import openerp.addons.decimal_precision as dp
# from datetime import datetime, timedelta
#
# class OrderSubcontrata(models.Model):
#     _name = 'order.subcontrata'
#     _inherit = ['mail.thread'] # Para poner historia abajo
#     _description = 'Orden de Subcontratacion'
#
#     FIELDS_STATES = {'done': [('readonly', True)],
#                      'cancel': [('readonly', True)]}
#
#     @api.depends('listas_ids')
#     @api.one
#     def _compute_stock_ok(self):
#          for linea in self.listas_ids:
#             if not linea.stock_ok_linea:
#                self.stock_ok=False
#                break
#             else:
#                self.stock_ok=True
#
#     def _compute_lineas_creadas(self):
#         self.lineas_creadas=False
#         for ruta in self.rutas_ids:  # Si tengo rutas pongo que ya estan creadas y aparece el boton de confirmar
#             self.lineas_creadas=True
#
#     code = fields.Char(
#         string='Num. Orden', required=True, default="/", readonly=True)
#     state = fields.Selection(
#         selection=[('draft', 'Borrador'),
#                    ('cancel', 'Cancelado'),
#                    ('confirmado', 'Confirmado'),
#                    ('parcial', 'Recepcion Parcial'),
#                    ('done', 'Recepcionado'),
#                    ],
#         default='draft',
#         string='Estado',
#         states=FIELDS_STATES,
#         copy=False, track_visibility='onchange'
#     )
#     product_id=fields.Many2one('product.product', string='Producto', store=True,states=FIELDS_STATES, domain=[('tipo_comp_fab','=','subcontratado')])
#     cantidad = fields.Float( 'Cantidad',
#              digits=dp.get_precision('Product Unit of Measure'),default=0,required=True,states=FIELDS_STATES)
#     recibido = fields.Float( 'Qt. Recibida',
#              digits=dp.get_precision('Product Unit of Measure'),default=0,required=True,states=FIELDS_STATES,copy=False)
#     reci_total= fields.Float( 'Qt. Pendiente',
#              digits=dp.get_precision('Product Unit of Measure'),default=0,states=FIELDS_STATES)
#     location_id = fields.Many2one(
#         'stock.location', "Ubicacion Subc.Salida",required=True,states=FIELDS_STATES , domain=[('ubi_es_subcontrata', '=', True )]
#         )
#     location_entrada_id = fields.Many2one(
#         'stock.location', "Ubicacion Subc.Entrada",required=True,states=FIELDS_STATES , domain=[('ubi_es_subcontrata', '=', True )]
#         )
#     date = fields.Datetime(string='Fecha',required=True , default=fields.Datetime.now )
#     #stock_linea = fields.Float("Stock Ubicacion ", compute='_compute_stock_linea',
# 	     #readonly=True,
#              #digits=dp.get_precision('Product Unit of Measure'),default=1)
#     stock_real = fields.Float( 'Stock Real',
# 	     related='product_id.qty_available',
#     	     help='Stock Real',
# 	     readonly=True,
#              digits=dp.get_precision('Product Unit of Measure'),default=1)
#     #error = fields.Integer("Error", compute='_compute_error',default=0,store=True,readonly=True)
#     move_lines = fields.One2many('stock.move', 'subcontrata_id', string='Movimientos Stock')
#     rutas_ids = fields.One2many('order.subcontrata.ruta', 'subcontrata_id', string='Rutas Subcontratacion')
#     listas_ids = fields.One2many('order.subcontrata.lista', 'subcontrata_id', string='LdM Subcontratacion')
#     ruta_historia_ids = fields.One2many('order.subcontrata.ruta.historia', 'subcontrata_id', string='Historia Rutas ids')
#     lista_historia_ids = fields.One2many('order.subcontrata.lista.historia', 'subcontrata_id', string='Historia Listas ids')
#
#     lista_material_ids = fields.One2many(
#         'stock.move', 'lista_material_id', 'Lista Material',
#         copy=False, states={'done': [('readonly', True)], 'cancel': [('readonly', True)]},
#         )
#     terminado_ids = fields.One2many(
#         'stock.move', 'subcontrata_id', 'Producto Fabricado',
#         copy=False, states={'done': [('readonly', True)], 'cancel': [('readonly', True)]},
#         )
#     lineas_creadas = fields.Boolean("Lineas creadas", compute="_compute_lineas_creadas", default=False )
#     origen = fields.Char("Origen")
#     nota= fields.Text('Nota Orden',help='Nota orden de subcontratacion ')
#     name = fields.Char("Nombre", related='code' )
#     agrupar_partner = fields.Boolean("Agrupar por Partner", default=False, help="Si agrupas por partner significa que cuando recepciones la primera ruta, se recepcionan todas las del mismo partner" )
#     transfer_id = fields.Many2one('stock.transferencia', string='Tranferencia Stock',
#         copy=False, states={'done': [('readonly', True)], 'cancel': [('readonly', True)]}, )
#     stock_ok = fields.Boolean("Existencias OK", help="Si esta marcado estan todas las existencias OK en la ubicacion de salida y puede ser confirmada",compute='_compute_stock_ok',readonly=True)
#     partner_id = fields.Many2one( 'res.partner', string='Partner', readonly=True )
#
#     _sql_constraints = [
#         ('order_subcontrata__unique_code', 'UNIQUE (code)',
#          _('El codigo debe ser unico!')),
#     ]
#
#     @api.multi
#     @api.onchange('product_id')
#     def onchange_product_id(self):
#         self.location_id = self.product_id.ubicacion_salida_id
#         self.location_entrada_id = self.product_id.ubicacion_entrada_sub_id
#
#     @api.model
#     def create(self, vals):
#         if vals.get('cantidad')==0:  # dejo que ponga menor que 0
#            raise exceptions.Warning(
#                     _("La cantidad tiene que ser mayor que 0. " ))
#         if vals.get('code', '/') == '/':
#             vals['code'] = self.env['ir.sequence'].next_by_code('order.subcontrata')
#         return super(OrderSubcontrata, self).create(vals)
#
#     @api.multi
#     def copy(self, default=None):
#         if default is None:
#             default = {}
#         default['code'] = self.env['ir.sequence'].next_by_code('order.subcontrata')
#         return super(OrderSubcontrata, self).copy(default)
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
#     def action_crear_linea(self):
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
#           if w_secuen==1:
#              self.write({'partner_id':r.tarifa_sub_id.partner_subcontrata_id.id })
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
#       self._generate_moves(self.id)  # Genero los movimientos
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
#     def _generate_moves(self, subcon_id):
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
#         sql="select ubicacion_destino_id id, secuencia from order_subcontrata_ruta where subcontrata_id=%s order  by id,secuencia ASC limit 1 " %(subcon_id )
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
#     def post_inventory(self):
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
#       ubica_salida=1744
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
#
#
# class OrderSubcontrataRuta(models.Model):
#     _name = 'order.subcontrata.ruta'
#     _description = 'Rutas de Subcontratacion'
#     _order = "secuencia"
#
#     def _compute_poder_recepcionar(self):
#         for ruta in self:
#             ruta.recepcionar=False
#             if ruta.subcontrata_id.state in ('confirmado','parcial'):
#                ruta.recepcionar=True
#             if ruta.pendiente==0:  #Si no queda nada para recepcionar, quito el camioncito
#                ruta.recepcionar=False
#
#     def _compute_editar(self):
#         for ruta in self:
# #           if ruta.subcontrata_id.state in ('draft'):
#             if not ruta.subcontrata_id.lineas_creadas:
#                ruta.editar=True
#             else:
#                ruta.editar=False
#
#     @api.depends('recibido')
#     def _compute_pendiente(self):
#
#         for ruta in self:
#             w_min=w_actual=0
#             sub_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=',ruta.subcontrata_id.id)],order='secuencia ASC', limit=1)
#             for recep in sub_ids:
#                 w_min=recep.id
#             if ruta.id == w_min:  # si es la primera es tal cual
#                ruta.pendiente = ruta.inicial - ruta.recibido - ruta.deshecho
#             else:  # si no, miro la anterior y lo pongo como inicial, y calculo lo pendiente
#                sub_ids= self.env['order.subcontrata.ruta'].search([('subcontrata_id','=',ruta.subcontrata_id.id),('secuencia','=',ruta.secuencia - 1 )], limit=1)
#                w_can=0
#                for recep in sub_ids:
#                    w_can=recep.recibido
#                ruta.inicial = w_can
#                ruta.pendiente = ruta.inicial - ruta.recibido - ruta.deshecho
#     @api.one
#     @api.depends('nota')
#     def _compute_nota(self):
#         self.nota_si=""
# 	w_nota=self.nota
#         if w_nota:
#            self.nota_si="SI"
#
#
#     subcontrata_id = fields.Many2one('order.subcontrata', string='Subcontratacion', ondelete='cascade')
#     tarifa_sub_id=fields.Many2one('product.subcontrata.tarifa', 'Tarifa Aplicada',  ondelete='restrict' )
#     factor_subcon = fields.Float("Factor Subcontratacion", digits=dp.get_precision('Product Price') ,
#                help="El precio de la compra = Factor * precio del prov. * unidades "  )
#     ubicacion_destino_id =   fields.Many2one(
#         'stock.location', 'Ubic. Destino', domain=[('ubi_es_subcontrata', '=', True )],
#          help="Ubicacion destino de Subcontratacion." )
#     inicial  = fields.Float( 'Qt. Inicial',
#              digits=dp.get_precision('Product Unit of Measure'),default=0)
#     recibido = fields.Float( 'Qt. Recibida',
#              digits=dp.get_precision('Product Unit of Measure'),default=0)
#     pendiente = fields.Float( 'Qt. Pendiente',
#              digits=dp.get_precision('Product Unit of Measure'), compute="_compute_pendiente" )
#     deshecho  = fields.Float( 'Qt. Deshecho',
#              digits=dp.get_precision('Product Unit of Measure'),default=0)
#     secuencia = fields.Integer('Secuencia')
#     recepcionar = fields.Boolean("Se puede recepcionar", compute="_compute_poder_recepcionar", default=False )
#     precio_partner = fields.Float("Precio Partner", digits=dp.get_precision('Product Price') )
#     editar = fields.Boolean("Editar",compute="_compute_editar",default = True )
#     impreso = fields.Boolean("Impreso",default = False )
#     partner_id = fields.Many2one(
#         'res.partner', string='Partner', related='tarifa_sub_id.partner_subcontrata_id',
#         readonly=True, store=True)
#     dias_entrega=fields.Integer("Dias Entrega")
#     date_plan = fields.Datetime(string='Fecha Planificada' )
#     ver_desglose= fields.Boolean("Ver Desglose", default=False, help="Permite ver el desglose de precios en la orden listada" )
#     uom_id= fields.Many2one('product.uom', 'Ud. en Factor')
#     state = fields.Selection(
#         selection=[('draft', 'Borrador'),
#                    ('cancel', 'Cancelado'),
#                    ('confirmado', 'Confirmado'),
#                    ('parcial', 'Recepcion Parcial'),
#                    ('done', 'Recepcionado'),
#                    ],
#         default='draft',
#         string='Estado',
#         related="subcontrata_id.state"
#     )
#
# class OrderSubcontrataLista(models.Model):
#     _name = 'order.subcontrata.lista'
#     _description = 'LdM de Subcontratacion'
#
#     def _compute_editar(self):
#         for ruta in self:
# #           if ruta.subcontrata_id.state in ('draft'):
#             if not ruta.subcontrata_id.lineas_creadas:
#                ruta.editar=True
#             else:
#                ruta.editar=False
#
#     @api.depends('stock_real')
#     @api.one
#     def _compute_stock_ok_linea(self):
#         Quant = self.env['stock.quant']
#
#         for lineas in self:
#            domain=[('location_id', '=', lineas.subcontrata_id.location_id.id )]
#            domain+=[('product_id', '=', lineas.product_id.id )]
#
#            quants_res = dict((item['product_id'][0], item['qty']) for item in Quant.read_group(domain, ['product_id', 'qty'], ['product_id'], orderby='id'))
#
#            stock=quants_res.get(lineas.product_id.id, 0.0)
#            lineas.stock_linea=stock
#            if stock>=lineas.product_qty:
#               lineas.stock_ok_linea=True
#            else:
#               lineas.stock_ok_linea=False
#
#     subcontrata_id = fields.Many2one('order.subcontrata', string='Subcontratacion', ondelete='cascade')
#     product_id = fields.Many2one( 'product.product', 'Producto', required=True)
#     product_qty = fields.Float( 'Cantidad', default=1.0, digits=dp.get_precision('Product Unit of Measure'), required=True)
#     cantidad_ldm = fields.Float( 'Cantidad en LdM', digits=dp.get_precision('Product Unit of Measure') )
#     editar = fields.Boolean("Editar",compute="_compute_editar",default = True )
#     stock_ok_linea = fields.Boolean("Existencias OK", help="Si esta marcado estan todas las existencias OK para ser transferidas",compute='_compute_stock_ok_linea',readonly=True)
#     stock_linea = fields.Float("Stock en Salida ", compute='_compute_stock_ok_linea',
#       readonly=True,
#              digits=dp.get_precision('Product Unit of Measure'),default=1)
#     stock_real = fields.Float( 'Stock Real',
#       related='product_id.qty_available',
#       help='Stock Real',
#       readonly=True,
#              digits=dp.get_precision('Product Unit of Measure'),default=1)
#     state = fields.Selection(
#         selection=[('draft', 'Borrador'),
#                    ('cancel', 'Cancelado'),
#                    ('confirmado', 'Confirmado'),
#                    ('parcial', 'Recepcion Parcial'),
#                    ('done', 'Recepcionado'),
#                    ],
#         default='draft',
#         string='Estado',
#         related="subcontrata_id.state"
#     )
#
#
