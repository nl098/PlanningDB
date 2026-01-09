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
import os
from flask import Flask

def create_app(test_config=None):
    # create and configure
    app = Flask(__name__,instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY = 'dev',
        #DATABASE = os.path.join(app.instance_path,'planningdb_fe.mysql')
    )

    if test_config is None:
        # if not testing, load config file
        app.config.from_pyfile('config.py',silent=True)
    else:
        # if testing, load test config file
        app.config.from_mapping(test_config)

    try:
        os.makedirs(app.instance_path)
    except OSError:
        print('dir already made')
    
    from . import db
    db.init_app(app)

    from . import auth
    app.register_blueprint(auth.bp)

    from . import main_page
    app.register_blueprint(main_page.bp)
    
    app.add_url_rule('/',endpoint='index')
    
    return app