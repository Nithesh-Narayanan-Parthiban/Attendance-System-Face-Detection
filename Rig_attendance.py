import sqlite3
from datetime import datetime

class RigDB():
    def __init__(self):

            self.sql_connect()            
            self.table_setup()
            
            # j=int(input("1.admin/2.member"))
            # if j==1:
            #     self.admin_control()
                
            # elif j==2:
            #     self.member_control()

    def say_hi(self):
        print('hi')
    
    def sql_connect(self):
        with sqlite3.connect("rig.db") as con:
            self.con = con
            self.cursor = con.cursor()

    def member_control(self):
        while True:
            c=int(input("1.Login\n2.Logout"))
            if c==1:
                self.login()
                break
            if c==2:
                self.logout()
                break

    def admin_control(self):
        while True:
            c=int(input("1.register\n2.View"))
            if c==1:
                self.reg()
                if not self.continue_request():
                    break
                
            if c==2:
                self.view()
                if not self.continue_request():
                    break

    def continue_request(self):
        ch=(input("Do you want to continue?\n(YES/NO)")).lower()
        if ch=="no":
            return False
        return True

    def table_setup(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            studentid varchar PRIMARY KEY , 
            name varchar NOT NULL, 
            dob varchar,branch varchar not null, embedding BLOB)''')
        
        self.cursor.execute('CREATE TABLE IF NOT EXISTS log (logid INTEGER Primary key AUTOINCREMENT, studentid varchar not null, name varchar not null, date varchar, checkintime varchar,  checkouttime varchar, duration varchar);')

        self.cursor.execute('''CREATE TABLE IF NOT EXISTS signin (studentid varchar PRIMARY KEY, password varchar)''')

    def reg(self,id,name,branch,dob):
        
        self.cursor.execute("INSERT INTO members (studentid,  name,dob,branch ) VALUES (?,  ?, ?, ?);",  (id,  name,str(dob), branch))            
        self.con.commit()
        print("baba")

    def login(self, id):
        # id = input("id:")
        # print(f"id shown in database: {id}")
        query = "SELECT name FROM members WHERE studentid=?"
        self.cursor.execute(query, (id,))
        n = self.cursor.fetchone()
        d = str(datetime.now().strftime(r'%Y-%m-%d'))
        print(d,id,'for login')
        if n:
            n = n[0]
            print(n)
            self.cursor.execute("INSERT INTO log (studentid,  name, date, checkintime) VALUES (?,  ?,  ?,  ?);", ( id,  str(n),  str(datetime.now().strftime(r'%Y-%m-%d')),  str(datetime.now().strftime('%H:%M:%S'))))
            self.con.commit()

            # self.cursor.execute("SELECT * From log")
        else:
            print("No member found with the given ID.")

    def logout(self,id):

        d = str(datetime.now().strftime(r'%Y-%m-%d'))  # Current date (YYYY-MM-DD)
        t1 = datetime.now()  # Current datetime
        query = f'SELECT checkintime FROM log WHERE studentid="{id}" and date="{d}" and checkouttime is NULL;'

        print(d,id,'for logout')
        print(query)
        print(d == '2025-04-06', id=='b241030pe')
        

        self.cursor.execute(query)
        r = self.cursor.fetchone()
        print(r)

        # self.cursor.execute('select * from log')
        # r = self.cursor.fetchall()
        # print(r)

        if r:  # If there is a check-in time
            checkin_time_str = r[0]
            checkin_time = datetime.strptime(checkin_time_str, '%H:%M:%S').replace(year=t1.year, month=t1.month, day=t1.day)

            duration = t1 - checkin_time
            total_seconds = int(duration.total_seconds())

            # Get hours and remainder
            hours, remainder = divmod(total_seconds, 3600)  

            # Get minutes and seconds from remainder
            minutes, seconds = divmod(remainder, 60) 

            duration_str = f"{hours:02}:{minutes:02}:{seconds:02}"
            query = "UPDATE log SET checkouttime=?,  duration=? WHERE studentid=? AND date=? AND checkouttime IS NULL"

            self.cursor.execute(query, (t1.strftime('%H:%M:%S'),duration_str , id, d))
            self.con.commit()
            return False
        else:
            self.login(id)
            return True
            print("No check-in record found for the given student ID and date.")

    def view(self):
        date = input('date YYYY-MM-DD')
        query = 'SELECT * FROM log WHERE  date=? '
        self.cursor.execute(query,  (date,))
        r = self.cursor.fetchall()
        print(r)

    def add_credentials(self,id,password):
         self.cursor.execute("INSERT INTO signin (studentid, password ) VALUES (?,  ?);",  (id,  password))            
         self.con.commit()
    
    def get_credentials(self, id):
         query = "select password from signin where studentid=?"
         self.cursor.execute(query, (id,))
         password=self.cursor.fetchone()
         if password:
             password = password[0]
         return password
    
    def get_person_id(self, person):
        query = "SELECT studentid FROM members WHERE name=?"
        self.cursor.execute(query, (person,))
        person_id=self.cursor.fetchone()
        # print(f'type of person_id: {type(person_id)}')
        if person_id:
            person_id = person_id[0]
        return person_id