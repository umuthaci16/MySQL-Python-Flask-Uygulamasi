import app
from flask_mysqldb import MySQL # type: ignore
import mysql.connector as mysql # type: ignore

app = None
mysql = None

def init_app(application, mysql_instance):
    global app, mysql
    app = application
    mysql = mysql_instance
    
    app.secret_key = "your_secret_key"  
    app.config['MYSQL_HOST'] = 'localhost'  
    app.config['MYSQL_PORT'] = 3306         
    app.config['MYSQL_USER'] = 'root'      
    app.config['MYSQL_PASSWORD'] = '123Umut123' 
    app.config['MYSQL_DB'] = 'yurt_kayit_sistemi'    

def get_all_students():
    cur = mysql.connection.cursor() 
    cur.execute("SELECT count(*) as sayi FROM ogrenci")
    sayi=cur.fetchone()
    sayi=sayi[0]
    
    cur.execute("SELECT * FROM ogrenci ORDER BY ogrenci_adi,ogrenci_soyadi asc ")
    result=cur.fetchall()
    return result, sayi

def delete_student(tc):
    cur=mysql.connection.cursor()
    cur.execute("DELETE FROM ogrenci WHERE tc_no=%s",(tc,))
    mysql.connection.commit()
    cur.close()

def get_student(tc):
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM ogrenci where tc_no=%s",(tc,))
    result=cur.fetchone()
    return result

def update_student(tc, ad, soyad, mail, tel, adres, oda_no):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE ogrenci SET ogrenci_adi=%s, ogrenci_soyadi=%s, ogrenci_mail=%s, ogrenci_tel=%s, ogrenci_adres=%s, oda_no=%s WHERE tc_no=%s", 
                (ad, soyad, mail, tel, adres, oda_no, tc))
    mysql.connection.commit()
    cur.close()

def get_odalar():
    cur = mysql.connection.cursor() 
    cur.execute("SELECT * FROM odalar ORDER BY oda_no asc")
    result=cur.fetchall()
    return result