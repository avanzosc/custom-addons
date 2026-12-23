# Migracion v18: fichero v10 no cargado por el modulo, se deja comentado.
# ruff: noqa: E501
# # -*- coding: utf-8 -*-
# ##############################################################################
# # For copyright and license notices, see __openerp__.py file in root directory
# ##############################################################################
# from odoo import api, exceptions, fields, models, _
# import openerp.addons.decimal_precision as dp
#
# from datetime import datetime
# from datetime import timedelta
# import math
#
# import openerp.addons.decimal_precision as dp
#
# class SaleMrpDatos(models.Model):
#
#     _name = 'sale.mrp.datos'
#     _description = 'Sale Datos MRP link'
#
#     name = fields.Char("nombre")
#     product_id = fields.Many2one('product.product', 'Producto' )
#     ano  = fields.Integer(string='Año')
#     semana = fields.Integer(string='Semana', help="En rojo si tiene necesidad")
#     stock_inicial = fields.Float( 'Stock Inicial',
#     	       help='Stock Inicial en la primera semana del calculo \n'
# 	       "Si es el primer periodo del producto, el SI=Stock real actual \n"
# 	       "si no, sera el stock final del periodo anterior",
#                digits=dp.get_precision('Product Unit of Measure'))
#     compras_ptes  = fields.Float( 'Compras ptes',
#     	       help='Compras o Subcontratacion pendientes en el periodo',
#                digits=dp.get_precision('Product Unit of Measure'))
#     subcon_ptes  = fields.Float( 'Subcon ptes',
#     	       help='Compras o Subcontratacion pendientes en el periodo',
#                digits=dp.get_precision('Product Unit of Measure'))
#     consumos_of  = fields.Float( 'Consumos ptes',
#     	       help='Consumos pendientes en las LdM de las Ordenes de Fabricacion o Subcontratacion que estan haciendose o estan por hacer',
#                digits=dp.get_precision('Product Unit of Measure'))
#     fabrica_ptes  = fields.Float( 'Fabricacion pte',
#     	       help='Articulos de Fabricacion pendientes en Ord. Fabricacion',
#                digits=dp.get_precision('Product Unit of Measure'))
#     stock_seguridad   = fields.Float( 'Stock de Seguridad',
#                digits=dp.get_precision('Product Unit of Measure'))
#     ventas_ptes   = fields.Float( 'Ventas ptes',
#     	       help='Ventas pendientes de entregar en el periodo',
#                digits=dp.get_precision('Product Unit of Measure'))
#     mps   = fields.Float( 'MPS',
#     	       help='Prevision de MPS del periodo\n'
# 		    "Cuando se planifa el MRP, de forma automatica se borran las \n"
# 		    "semanas anteriores y se desplazan x semanas\n"
# 		    "Si tenemos MPS en la misma semana que las ventas, y las ventas <= MPS, necesidad = MPS \n"
# 		    "Si tenemos MPS en la misma semana que las ventas, y las ventas > MPS, necesidad = MPS + (MPS - Ventas) \n"
# 		    "Si NO tenemos MPS, necesidad = Ventas  \n",
#                digits=dp.get_precision('Product Unit of Measure'))
#     lineas_ids = fields.One2many('sale.mrp.datos.lineas', 'mrp_id', string='mrp descontadas ventas')
#
#     sin_des = fields.Float( 'Exi Desc', digits=dp.get_precision('Product Unit of Measure'), help="Stock Inicial Descontado")
#     com_des = fields.Float( 'OCs Desc', digits=dp.get_precision('Product Unit of Measure'), help="Compras Descontadas")
#     sub_des = fields.Float( 'Sub Desc', digits=dp.get_precision('Product Unit of Measure'), help="Subcon Descontado")
#     fab_des = fields.Float( 'OFs Desc', digits=dp.get_precision('Product Unit of Measure'), help="OFs Descontadas")
#     con_des = fields.Float( 'Consumos Desc', digits=dp.get_precision('Product Unit of Measure'), help="Consumos Descontados")
#     consumo_ini_des = fields.Float( 'Consumo Inicial Desc. Exist ', digits=dp.get_precision('Product Unit of Measure'), help="Consumo Inicial descontado de Existencias")
#
# class SaleMrpDatosLineas(models.Model):
#     _name = 'sale.mrp.datos.lineas'
#     _description = 'mrp descontadas ventas'
#
#     mrp_id = fields.Many2one('sale.mrp.datos', string='Datos mrp Venta', ondelete='cascade')
#     origen =fields.Char("Origen" )
#     exist   = fields.Float( 'Descontado Exist ', digits=dp.get_precision('Product Unit of Measure') )
#     compras = fields.Float( 'Descontado OCs', digits=dp.get_precision('Product Unit of Measure') )
#     subcon  = fields.Float( 'Descontado Subcon', digits=dp.get_precision('Product Unit of Measure') )
#     fabrica = fields.Float( 'Descontado OFs', digits=dp.get_precision('Product Unit of Measure') )
#     ano  = fields.Integer(string='Año')
#     semana = fields.Integer(string='Semana')
#
# class SaleTemporal(models.Model):
#
#     _name = 'sale.temporal'
#     _description = 'Sale Datos Temporal MRP Ventas'
#     _order = 'product_id, ano, semana asc'
#
#     product_id = fields.Many2one('product.product', 'Producto' )
#     ano  = fields.Integer(string='Año')
#     semana = fields.Integer(string='Semana', help="En rojo si tiene necesidad")
#     stock_inicial = fields.Float( 'Stock Inicial',
#     	       help='Stock Inicial en la primera semana del calculo \n'
# 	       "Si es el primer periodo del producto, el SI=Stock real actual \n"
# 	       "si no, sera el stock final del periodo anterior",
#                digits=dp.get_precision('Product Unit of Measure'))
#     compras_ptes  = fields.Float( 'Compras Periodo',
#     	       help='Compras o Subcontratacion pendientes en el periodo',
#                digits=dp.get_precision('Product Unit of Measure'))
#     subcon_ptes  = fields.Float( 'Subcont Periodo',
#     	       help='Compras o Subcontratacion pendientes en el periodo',
#                digits=dp.get_precision('Product Unit of Measure'))
#     consumos_of  = fields.Float( 'Consumos ptes',
#     	       help='Consumos pendientes en las LdM de las Ordenes de Fabricacion o Subcontratacion que estan haciendose o estan por hacer',
#                digits=dp.get_precision('Product Unit of Measure'))
#     fabrica_ptes  = fields.Float( 'Fabricacion Periodo',
#     	       help='Articulos de Fabricacion pendientes en Ord. Fabricacion',
#                digits=dp.get_precision('Product Unit of Measure'))
#     stock_seguridad   = fields.Float( 'Stock de Seguridad',
#                digits=dp.get_precision('Product Unit of Measure'))
#     ventas_ptes   = fields.Float( 'Ventas Periodo',
#     	       help='Ventas pendientes de entregar en el periodo',
#                digits=dp.get_precision('Product Unit of Measure'))
#     mps   = fields.Float( 'MPS',
#     	       help='Prevision de MPS del periodo\n'
# 		    "Cuando se planifa el MRP, de forma automatica se borran las \n"
# 		    "semanas anteriores y se desplazan x semanas\n"
# 		    "Si tenemos MPS en la misma semana que las ventas, y las ventas <= MPS, necesidad = MPS \n"
# 		    "Si tenemos MPS en la misma semana que las ventas, y las ventas > MPS, necesidad = MPS + (MPS - Ventas) \n"
# 		    "Si NO tenemos MPS, necesidad = Ventas  \n",
#                digits=dp.get_precision('Product Unit of Measure'))
#
#
