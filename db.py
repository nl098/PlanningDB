######################################################################################################################################
#
#	SCRIPT CODE:     
#
#	SCRIPT TITLE: PlanningDB Web Server
#
#	VERSION: 
#
#	INTERPRETER: IronPython_Adv
#
#	ORIGINAL SCRIPT WRITTEN BY: LN
#
#	DESCRIPTION & VERSION HISTORY:
#
#	v1.0: 
#
#
######################################################################################################################################
import mysql.connector
from datetime import datetime
import click
from flask import current_app,g

from mysql.connector import connect, Error
from mysql.connector.locales.eng import client_error
import mysql.connector as mc

def get_db():
    if 'db' not in g:
        with connect(host='127.0.0.1',
        user='root',
        password='Holly1966',
        database='PlanningDB') as (connection):
            print('Connection Succesful:')
            print(connection)
            g.db = connection
            g.db.row_factory = connection.cursor(dictionary=True)
    return g.db

def close_db(e=None):
    db = g.pop('db',None)
    if db is not None:
        db.close()

def init_app(app):
    app.teardown_appcontext(close_db)    
