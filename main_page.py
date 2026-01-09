from flask import (Blueprint, flash, g, redirect, render_template, request, url_for)
from werkzeug.exceptions import abort
import datetime
import json
from mysql.connector import connect, Error
from planningdb_fe.auth import login_required
from planningdb_fe.db import get_db
from planningdb_fe.db import close_db

# initialise flask blueprint object - like a map of URLs to different pages
bp = Blueprint('main_page',__name__)

# set route to page in blueprint, allow 'get' and 'post' methods
@bp.route('/',methods=('GET','POST'))
# specify that log in is required to access page - see definition of decorator in 'auth.py'
@login_required
# function that runs every time index/home page is opened - URL is base - see 'index.html'
def index():
    # establish connection to database
    db = get_db()
    db.reconnect()
    # if HTML method is post - sending data to database
    if request.method == 'POST':
        try:
            # collect inputs from HTML form
            Dr = request.form['Dr']
            TrtSite = request.form['TrtSite']
            PH = request.form['PH']
            IMRT = request.form['IMRT']
            Trial = request.form['Trial']
            ScanDate = request.form['ScanDate']
            ReceivedDate = request.form['ReceivedDate']
            TrtStart = request.form['TrtStart']
            LA =  request.form['LA']
            VolFieldApproval = request.form['VolFieldApproval']
            ReadyToPlan = request.form['ReadyToPlan']
            Planner = request.form['Planner']
            PlanReady = request.form['PlanReady']
            Approval = request.form['Approval']
            ApprovalDate = request.form['ApprovalDate']
            PublishDate = request.form['PublishDate']
            L1Check = request.form['L1Check']
            PlanCheck = request.form['PlanCheck']
            PlanCheckDate = request.form['PlanCheckDate']
            Notes = request.form['Notes']

            # create list of parameters and cycle through - ensure values are SQL compatible 
            params = [PH,IMRT,Trial,ScanDate,LA,TrtStart,ReceivedDate,VolFieldApproval,ReadyToPlan,Planner,PlanReady,Approval,ApprovalDate,PublishDate,PlanCheck,PlanCheckDate,L1Check,Notes]
            for i in range(len(params)):
                if params[i] in ['','None']:
                    params[i] = None 
                elif params[i] == '✔':
                    params[i] = 1
                elif params[i] == 'x':
                    params[i] = 0
            # create cursor from DB connection - used to get/post from/to database
            cur = db.cursor()
            try:
                # if form has RecordID option, it is the 'update record' form
                RecordID = request.form['RecordID']
                # execute SQL query for adding record
                cur.execute("""
                            UPDATE PlanningDB.tblPlanningList AS plan
                            SET plan.Dr = %s,
                                plan.TrtSite = %s,
                                plan.PH = %s,
                                plan.IMRT = %s,
                                plan.Trial = %s,
                                plan.ScanDate = %s,
                                plan.LA = %s,
                                plan.TrtStart = %s,
                                plan.ReceivedDate = %s,
                                plan.VolFieldApproval = %s,
                                plan.ReadyToPlan = %s,
                                plan.Planner = %s,
                                plan.PlanReady = %s,
                                plan.Approval = %s,
                                plan.ApprovalDate = %s,
                                plan.PublishDate = %s,
                                plan.PlanCheck = %s,
                                plan.PlanCheckDate = %s,
                                plan.L1Check = %s,
                                plan.Notes = %s
                            WHERE plan.RecordID = %s
                            """,
                        (Dr,TrtSite,params[0],params[1],params[2],params[3],params[4],params[5],params[6],params[7],params[8],params[9],params[10],params[11],params[12],params[13],params[14],params[15],params[16],params[17],RecordID)   
                )
                # display message
                flash(f'Record {RecordID} updated')

            # change exception to catch IntegrityError (not sure which package to call from?)
            except Exception as e:
                # if form has doesnt have RecordID option, it is the 'add record' form (RecordID is AI)
                HospNo = request.form['HospNo']
                # execute SQL query for adding record
                cur.execute("""
                            INSERT INTO PlanningDB.tblPlanningList(PatientID,Dr,TrtSite,PH,IMRT,Trial,ScanDate,LA,TrtStart,ReceivedDate,VolFieldApproval,ReadyToPlan,Planner,PlanReady,Approval,ApprovalDate,PublishDate,PlanCheck,PlanCheckDate,L1Check,Notes)
                            VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                            """,
                (HospNo,Dr,TrtSite,params[0],params[1],params[2],params[3],params[4],params[5],params[6],params[7],params[8],params[9],params[10],params[11],params[12],params[13],params[14],params[15],params[16],params[17]))
                # display message
                flash(f'Record added for Patient {HospNo}')
        except Exception as e:
            # if form only has RecordID, it is delete form
            RecordID = request.form['RecordID']
            cur = db.cursor(dictionary=True)
            cur.execute('DELETE FROM tblPlanningList WHERE RecordID = %s',(RecordID,))
            flash(f'Record {RecordID} deleted')
        db.commit()
    # after 'push' methods, run 'get' methods queries
    cur = db.cursor(dictionary=True)
    # execute SQL query to retrieve records
    cur.execute("""
                    SELECT 
                    `tblPlanningList`.`RecordID` AS `RecordID`,  
                    `tblPatients`.`HospNo` AS `HospNo`,  
                    `tblPatients`.`LastName` AS `LastName`,
                    `tblPatients`.`FirstName` AS `FirstName`,
                    `tblPlanningList`.`Dr` AS `Dr`,
                    `tblPlanningList`.`TrtSite` AS `TrtSite`,
                    `tblPlanningList`.`PH` AS `PH`,
                    `tblPlanningList`.`IMRT` AS `IMRT`,
                    `tblPlanningList`.`Trial` AS `Trial`,
                    DATE_FORMAT(`tblPlanningList`.`ScanDate`,"%Y-%m-%d") AS `ScanDate`,
                    DATE_FORMAT(`tblPlanningList`.`ReceivedDate`,"%Y-%m-%d") AS `ReceivedDate`,
                    DATE_FORMAT(`tblPlanningList`.`TrtStart`,"%Y-%m-%d") AS `TrtStart`,
                    `tblPlanningList`.`LA` AS `LA`,
                    `tblPlanningList`.`VolFieldApproval` AS `VolFieldApproval`,
                    DATE_FORMAT(`tblPlanningList`.`ReadyToPlan`,"%Y-%m-%d") AS `ReadyToPlan`,
                    `tblPlanningList`.`Planner` AS `Planner`,
                    DATE_FORMAT(`tblPlanningList`.`PlanReady`,"%Y-%m-%d") AS `PlanReady`,
                    `tblPlanningList`.`Approval` AS `Approval`,
                    DATE_FORMAT(`tblPlanningList`.`ApprovalDate`,"%Y-%m-%d") AS `ApprovalDate`,
                    DATE_FORMAT(`tblPlanningList`.`PublishDate`,"%Y-%m-%d") AS `PublishDate`,
                    `tblPlanningList`.`L1Check` AS `L1Check`,
                    `tblPlanningList`.`PlanCheck` AS `PlanCheck`,
                    DATE_FORMAT(`tblPlanningList`.`PlanCheckDate`,"%Y-%m-%d") AS `PlanCheckDate`,
                    `tblPlanningList`.`Notes` AS `Notes`
                FROM
                    (`tblPatients`
                    JOIN `tblPlanningList` ON ((`tblPatients`.`PatientID` = `tblPlanningList`.`PatientID`)))
                ORDER BY `tblPlanningList`.`TrtStart`
                """)
    recs = cur.fetchall()
    # convert 'None', 'none', and None into blanks for display
    for rec in recs:
        for [key,val] in rec.items():
            if val in ['None','none',None]:
                rec[key] = ''
    
    # execute query to retrieve usernames 
    cur.execute("""SELECT Username FROM TblPasswords""")
    staff = cur.fetchall()
    
    # parse returned dictioanry for presentation in list
    staff = [entry['Username'] for entry in staff]

    # add similar queries to pass lists of treatment sites and machines once connected to main DB

    # pass recs and staff to template 'index.html', stored in 'main_page' folder
    return render_template('main_page/index.html',recs = recs, staff = staff)

# set route in blueprint, allow get and post methods
@bp.route('/to_do',methods=('GET','POST'))
# require log in
@login_required
def to_do():
    """
    function that runs when to-do page is loaded
    """
    # establish connection to database
    db = get_db()
    db.reconnect()

    # execute post query to update staff members for groups of records
    if request.method == 'POST':
        try:
            # collect inputs from HTML form
            Dr = request.form['Dr']
            TrtSite = request.form['TrtSite']
            PH = request.form['PH']
            IMRT = request.form['IMRT']
            Trial = request.form['Trial']
            ScanDate = request.form['ScanDate']
            ReceivedDate = request.form['ReceivedDate']
            TrtStart = request.form['TrtStart']
            LA =  request.form['LA']
            VolFieldApproval = request.form['VolFieldApproval']
            ReadyToPlan = request.form['ReadyToPlan']
            Planner = request.form['Planner']
            PlanReady = request.form['PlanReady']
            Approval = request.form['Approval']
            ApprovalDate = request.form['ApprovalDate']
            PublishDate = request.form['PublishDate']
            L1Check = request.form['L1Check']
            PlanCheck = request.form['PlanCheck']
            PlanCheckDate = request.form['PlanCheckDate']
            Notes = request.form['Notes']
            RecordID = request.form['RecordID']
            
            # create list of parameters and cycle through - ensure values are SQL compatible 
            params = [PH,IMRT,Trial,ScanDate,LA,TrtStart,ReceivedDate,VolFieldApproval,ReadyToPlan,Planner,PlanReady,Approval,ApprovalDate,PublishDate,PlanCheck,PlanCheckDate,L1Check,Notes]
            for i in range(len(params)):
                if params[i] in ['',' ','None']:
                    params[i] = None 
                elif params[i] == '✔':
                    params[i] = 1
                elif params[i] == 'x':
                    params[i] = 0

            # execute SQL query for updating record
            cur.execute("""
                        UPDATE PlanningDB.tblPlanningList AS plan
                        SET plan.Dr = %s,
                            plan.TrtSite = %s,
                            plan.PH = %s,
                            plan.IMRT = %s,
                            plan.Trial = %s,
                            plan.ScanDate = %s,
                            plan.LA = %s,
                            plan.TrtStart = %s,
                            plan.ReceivedDate = %s,
                            plan.VolFieldApproval = %s,
                            plan.ReadyToPlan = %s,
                            plan.Planner = %s,
                            plan.PlanReady = %s,
                            plan.Approval = %s,
                            plan.ApprovalDate = %s,
                            plan.PublishDate = %s,
                            plan.PlanCheck = %s,
                            plan.PlanCheckDate = %s,
                            plan.L1Check = %s,
                            plan.Notes = %s
                        WHERE plan.RecordID = %s
                        """,
                    (Dr,TrtSite,params[0],params[1],params[2],params[3],params[4],params[5],params[6],params[7],params[8],params[9],params[10],params[11],params[12],params[13],params[14],params[15],params[16],params[17],RecordID)   
            )
            # display message
            flash(f'Record {RecordID} updated')
        except:
            # collect inputs from HTML form
            records_string = request.form['RecordID']
            recordIDs = [int(id.strip()) for id in records_string.split(',')]
            staff_role = request.form['staff_member']
            staff_member = request.form['todo_staff']

            cur = db.cursor(dictionary=True)
            for id in recordIDs:
                if staff_role == 'Planner':
                    cur.execute("""
                            UPDATE PlanningDB.tblPlanningList AS plan
                            SET plan.Planner = %s
                            WHERE plan.RecordID = %s
                            """,
                        (staff_member,id))
                elif staff_role == 'Approver':
                    cur.execute("""
                            UPDATE PlanningDB.tblPlanningList AS plan
                            SET plan.Approval = %s
                            WHERE plan.RecordID = %s
                            """,
                        (staff_member,id))
                elif staff_role == 'Checker':
                    cur.execute("""
                            UPDATE PlanningDB.tblPlanningList AS plan
                            SET plan.L1Check = %s
                            WHERE plan.RecordID = %s
                            """,
                        (staff_member,id))       
            db.commit()
            flash(f'{staff_member} assigned as {staff_role} for Record(s) {records_string}')
            
    # execute get query for records with missing dates and not yet started, return dictionary 
    cur = db.cursor(dictionary=True)
    cur.execute("""
                    SELECT 
                    `tblPlanningList`.`RecordID` AS `RecordID`,  
                    `tblPatients`.`HospNo` AS `HospNo`,  
                    `tblPatients`.`LastName` AS `LastName`,
                    `tblPatients`.`FirstName` AS `FirstName`,
                    `tblPlanningList`.`Dr` AS `Dr`,
                    `tblPlanningList`.`TrtSite` AS `TrtSite`,
                    `tblPlanningList`.`PH` AS `PH`,
                    `tblPlanningList`.`IMRT` AS `IMRT`,
                    `tblPlanningList`.`Trial` AS `Trial`,
                    DATE_FORMAT(`tblPlanningList`.`ScanDate`,"%Y-%m-%d") AS `ScanDate`,
                    DATE_FORMAT(`tblPlanningList`.`ReceivedDate`,"%Y-%m-%d") AS `ReceivedDate`,
                    DATE_FORMAT(`tblPlanningList`.`TrtStart`,"%Y-%m-%d") AS `TrtStart`,
                    `tblPlanningList`.`LA` AS `LA`,
                    `tblPlanningList`.`VolFieldApproval` AS `VolFieldApproval`,
                    DATE_FORMAT(`tblPlanningList`.`ReadyToPlan`,"%Y-%m-%d") AS `ReadyToPlan`,
                    `tblPlanningList`.`Planner` AS `Planner`,
                    DATE_FORMAT(`tblPlanningList`.`PlanReady`,"%Y-%m-%d") AS `PlanReady`,
                    `tblPlanningList`.`Approval` AS `Approval`,
                    DATE_FORMAT(`tblPlanningList`.`ApprovalDate`,"%Y-%m-%d") AS `ApprovalDate`,
                    DATE_FORMAT(`tblPlanningList`.`PublishDate`,"%Y-%m-%d") AS `PublishDate`,
                    `tblPlanningList`.`L1Check` AS `L1Check`,
                    `tblPlanningList`.`PlanCheck` AS `PlanCheck`,
                    DATE_FORMAT(`tblPlanningList`.`PlanCheckDate`,"%Y-%m-%d") AS `PlanCheckDate`,
                    `tblPlanningList`.`Notes` AS `Notes`
                    FROM (`PlanningDB`.`tblPatients`
                        RIGHT JOIN `PlanningDB`.`tblPlanningList` 
                        ON ((`tblPatients`.`PatientID` = `tblPlanningList`.`PatientID`)))
                    WHERE ((`tblPlanningList`.`TrtStart` > CURDATE() OR `tblPlanningList`.`TrtStart` IS NULL) #REPLACE WITH CURDATE()
                            AND (`tblPlanningList`.`ApprovalDate` IS NULL))
                    ORDER BY `tblPlanningList`.`TrtStart`
                """)
    recs = cur.fetchall()

    # convert 'None', 'none', and None into blanks for display
    for rec in recs:
        for [key,val] in rec.items():
            if val in ['None','none',None]:
                rec[key] = ''

    # execute query to retrieve usernames 
    cur.execute("""
                SELECT Username FROM tblPasswords
                """)
    staff = cur.fetchall()
    # parse returned dictioanry for presentation in list
    staff = [entry['Username'] for entry in staff]

    close_db()
    return render_template('main_page/to_do.html',recs=recs,staff=staff)

# set route in blueprint, allow get and post methods
@bp.route('/all_patients',methods=('GET','POST'))
# require log in
@login_required
def all_patients():
    """
    function that runs when patients page is loaded
    """

    # establish connection to database
    db = get_db()
    db.reconnect()
    # if posting to database, retrieve form parameters
    if request.method == 'POST':
        cur = db.cursor(dictionary=True)
        # if form has a HospNo field, it is "add patient" form - if it doesn't, it will error
        try:
            HospNo = request.form['HospNo']
            LastName = request.form['LastName']
            FirstName = request.form['FirstName']
            cur.execute("""
                        INSERT INTO PlanningDB.tblPatients(LastName, FirstName, HospNo)
                        VALUES(%s,%s,%s)
                        """,
            (LastName,FirstName,HospNo)
            )
            # push changes to database
            db.commit()
            # display message
            flash(f'Patient {HospNo} added')

        # if form doesn't have HospNo field, it is "add record" form
        except Exception as e:
            HospNo = request.form['HospNo']
            Dr = request.form['Dr']
            TrtSite = request.form['TrtSite']
            PH = request.form['PH']
            IMRT = request.form['IMRT']
            Trial = request.form['Trial']
            ScanDate = request.form['ScanDate']
            ReceivedDate = request.form['ReceivedDate']
            TrtStart = request.form['TrtStart']
            LA =  request.form['LA']
            VolFieldApproval = request.form['VolFieldApproval']
            ReadyToPlan = request.form['ReadyToPlan']
            Planner = request.form['Planner']
            PlanReady = request.form['PlanReady']
            Approval = request.form['Approval']
            ApprovalDate = request.form['ApprovalDate']
            PublishDate = request.form['PublishDate']
            L1Check = request.form['L1Check']
            PlanCheck = request.form['PlanCheck']
            PlanCheckDate = request.form['PlanCheckDate']
            Notes = request.form['Notes']
            # create list to store parameters retrieved from form and replace with SQL compatible values
            params = [PH,IMRT,Trial,ScanDate,LA,TrtStart,ReceivedDate,VolFieldApproval,ReadyToPlan,Planner,PlanReady,Approval,ApprovalDate,PublishDate,PlanCheck,PlanCheckDate,L1Check,Notes]
            for i in range(len(params)):
                if params[i] in ['','None']:
                    params[i] = None 
                elif params[i] == '✔':
                    params[i] = 1
                elif params[i] == 'x':
                    params[i] = 0   
            # execute query to find PatientID of HospNo
            cur.execute("""
                        SELECT PatientID FROM PlanningDB.tblPatients
                        WHERE HospNo = %s
                        """,(HospNo,))
            PatientID = cur.fetchone()['PatientID']
            # execute query to add record to tblPlanningList
            cur.execute("""
                        INSERT INTO PlanningDB.tblPlanningList(PatientID,Dr,TrtSite,PH,IMRT,Trial,ScanDate,LA,TrtStart,ReceivedDate,VolFieldApproval,ReadyToPlan,Planner,PlanReady,Approval,ApprovalDate,PublishDate,PlanCheck,PlanCheckDate,L1Check,Notes)
                        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);
                        """,
            (PatientID,Dr,TrtSite,params[0],params[1],params[2],params[3],params[4],params[5],params[6],params[7],params[8],params[9],params[10],params[11],params[12],params[13],params[14],params[15],params[16],params[17]))
            db.commit()
            # display message
            flash(f'Record added for Patient {HospNo}')

    # re-establish connection to database
    cur = db.cursor(dictionary=True)
    # retrieve all patients from database
    cur.execute("""
                SELECT * FROM PlanningDB.tblPatients
                """)
    # store retrieved records in variable
    pats = cur.fetchall()
    for pat in pats:
        for [key,val] in pat.items():
            if val in ['None','none',None]:
                pat[key] = ''

    # execute query to retrieve usernames 
    cur.execute("""
                SELECT Username FROM tblPasswords
                """)
    staff = cur.fetchall()
    # parse returned dictioanry for presentation in list
    staff = [entry['Username'] for entry in staff]

    # execute query to retrieve all records 
    cur.execute("""
                SELECT 
                    `tblPlanningList`.`RecordID` AS `RecordID`,  
                    `tblPatients`.`HospNo` AS `HospNo`,  
                    `tblPatients`.`LastName` AS `LastName`,
                    `tblPatients`.`FirstName` AS `FirstName`,
                    `tblPlanningList`.`Dr` AS `Dr`,
                    `tblPlanningList`.`TrtSite` AS `TrtSite`,
                    `tblPlanningList`.`PH` AS `PH`,
                    `tblPlanningList`.`IMRT` AS `IMRT`,
                    `tblPlanningList`.`Trial` AS `Trial`,
                    DATE_FORMAT(`tblPlanningList`.`ScanDate`,"%Y-%m-%d") AS `ScanDate`,
                    DATE_FORMAT(`tblPlanningList`.`ReceivedDate`,"%Y-%m-%d") AS `ReceivedDate`,
                    DATE_FORMAT(`tblPlanningList`.`TrtStart`,"%Y-%m-%d") AS `TrtStart`,
                    `tblPlanningList`.`LA` AS `LA`,
                    `tblPlanningList`.`VolFieldApproval` AS `VolFieldApproval`,
                    DATE_FORMAT(`tblPlanningList`.`ReadyToPlan`,"%Y-%m-%d") AS `ReadyToPlan`,
                    `tblPlanningList`.`Planner` AS `Planner`,
                    DATE_FORMAT(`tblPlanningList`.`PlanReady`,"%Y-%m-%d") AS `PlanReady`,
                    `tblPlanningList`.`Approval` AS `Approval`,
                    DATE_FORMAT(`tblPlanningList`.`ApprovalDate`,"%Y-%m-%d") AS `ApprovalDate`,
                    DATE_FORMAT(`tblPlanningList`.`PublishDate`,"%Y-%m-%d") AS `PublishDate`,
                    `tblPlanningList`.`L1Check` AS `L1Check`,
                    `tblPlanningList`.`PlanCheck` AS `PlanCheck`,
                    DATE_FORMAT(`tblPlanningList`.`PlanCheckDate`,"%Y-%m-%d") AS `PlanCheckDate`,
                    `tblPlanningList`.`Notes` AS `Notes`
                FROM
                    (PlanningDB.`tblPatients`
                    JOIN PlanningDB.`tblPlanningList` ON ((`tblPatients`.`PatientID` = `tblPlanningList`.`PatientID`)))
                ORDER BY `tblPlanningList`.`TrtStart`
                """)
    recs = cur.fetchall()
    # convert 'None', 'none', and None into blanks for display
    for rec in recs:
        for [key,val] in rec.items():
            if val in ['None','none',None]:
                rec[key] = ''

    # load HTML template defined in 'all_patients.html', passing in variables
    return render_template('main_page/all_patients.html',pats=pats, staff=staff, recs=recs)


"""LEGACY CODE

# function that retrieves a specific record
def get_rec(id):
    # connect to database
    db = get_db()
    db.reconnect()
    # create cursor and execute query, passing given ID to WHERE statement
    cur = db.cursor(dictionary=True)
    cur.execute(
                SELECT * FROM PlanningDB.tblPlanningList AS plan
                JOIN PlanningDB.tblPatients AS pat
                    ON plan.PatientID = pat.PatientID
                WHERE RecordID = %s
                ,
                id
    )
    rec = cur.fetchone()
    # if record with ID doesn't exist display error
    if rec is None:
        abort(404,f"Record with ID {id} does not exist")
    return rec

# ***implement with new update patient page
@bp.route('/<int:id>/delete',methods=('POST',))
@login_required
def delete(id):
    get_rec(id)
    db = get_db()
    db.reconnect()
    cur = db.cursor(dictionary=True)
    cur.execute('DELETE FROM tblPlanningList WHERE RecordID = ?',(id,))
    db.commit()
    flash('Record deleted')
    return redirect(url_for('main_page.index'))

@bp.route('/<int:id>/update',methods=('GET','POST'))
@login_required
def update_rec(id):
    id = (id,)
    rec = get_rec(id)
    db = get_db()
    db.reconnect()
    if request.method == 'POST':
        LastName = request.form['LastName']
        FirstName = request.form['FirstName']
        Dr = request.form['Dr']
        TrtSite = request.form['TrtSite']
        PH = request.form['PH']
        IMRT = request.form['IMRT']
        Trial = request.form['Trial']
        ScanDate = request.form['ScanDate']
        ReceivedDate = request.form['ReceivedDate']
        TrtStart = request.form['TrtStart']
        LA = request.form['LA']
        VolFieldApproval = request.form['VolFieldApproval']
        ReadyToPlan = request.form['ReadyToPlan']
        Planner = request.form['Planner']
        PlanReady = request.form['PlanReady']
        Approval = request.form['Approval']
        ApprovalDate = request.form['ApprovalDate']
        PublishDate = request.form['PublishDate']
        L1Check = request.form['L1Check']
        L2Check = request.form['L2Check']
        PlanCheck = request.form['PlanCheck']
        PlanCheckDate = request.form['PlanCheckDate']
        Notes = request.form['Notes']
        Error = None

        if not any([LastName,FirstName,Dr,TrtSite]):
            flash('LastName, FirstName, Dr, and TrtSite are required values')
        else:
            params = [PH,IMRT,Trial,ScanDate,LA,TrtStart,ReceivedDate,VolFieldApproval,ReadyToPlan,Planner,PlanReady,Approval,ApprovalDate,PublishDate,PlanCheck,PlanCheckDate,L1Check,L2Check,Notes]
            params = [None if not param else param for param in params]

            cur = db.cursor(dictionary=True)
            cur.execute(
                        UPDATE PlanningDB.tblPatients AS pat
                        JOIN PlanningDB.tblPlanningList AS plan 
                            ON pat.PatientID = plan.PatientID
                        SET plan.Dr = %s,
                            plan.TrtSite = %s,
                            plan.PH = %s,
                            plan.IMRT = %s,
                            plan.Trial = %s,
                            plan.ScanDate = %s,
                            plan.LA = %s,
                            plan.TrtStart = %s,
                            plan.ReceivedDate = %s,
                            plan.VolFieldApproval = %s,
                            plan.ReadyToPlan = %s,
                            plan.Planner = %s,
                            plan.PlanReady = %s,
                            plan.Approval = %s,
                            plan.ApprovalDate = %s,
                            plan.PublishDate = %s,
                            plan.PlanCheck = %s,
                            plan.PlanCheckDate = %s,
                            plan.L1Check = %s,
                            plan.L2Check = %s,
                            plan.Notes = %s
                        WHERE plan.RecordID = %s
                        ,
                    (Dr,TrtSite,params[0],params[1],params[2],params[3],params[4],params[5],params[6],params[7],params[8],params[9],params[10],params[11],params[12],params[13],params[14],params[15],params[16],params[17],params[18],id[0])   
            )
            db.commit()
            flash('Record updated')
            return redirect(url_for('main_page.index'))
    return render_template('main_page/update_rec.html',rec=rec)"""