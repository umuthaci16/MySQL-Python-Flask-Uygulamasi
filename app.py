import ast

from sqlalchemy import Null
from db import update_student, init_app
from flask import Flask, flash, jsonify, render_template, request, redirect, session, url_for # type: ignore
from flask_mysqldb import MySQL # type: ignore
import mysql.connector as mysql # type: ignore

app = Flask(__name__)


app.secret_key = "your_secret_key"  

app.config['MYSQL_HOST'] = 'localhost'  # MySQL'in çalıştığı sunucu (genelde localhost)
app.config['MYSQL_PORT'] = 3306         # MySQL'in varsayılan portu
app.config['MYSQL_USER'] = 'root'       # MySQL kullanıcı adınız
app.config['MYSQL_PASSWORD'] = '123Umut123' # MySQL şifreniz
app.config['MYSQL_DB'] = 'yurt_kayit_sistemi'    # Kullanmak istediğiniz veritabanı

mysql = MySQL(app)

init_app(app, mysql)

global aktif_personel


@app.route('/personel-girisi')
def peronsel_girisi():

    return render_template('login.html')

@app.route('/personel-giris-yap', methods=['POST'])

def personel_giris_dogrulama():
   
    personel_no = request.form['personel_no']
    sifre = request.form['sifre']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM personel WHERE personel_no = %s AND personel_sifre = %s", (personel_no, sifre))
    personel = cur.fetchone()

    if personel:
        
        session['personel_no'] = personel_no
        return redirect(url_for('home'))
    else:
        flash('Personel numarası veya şifre yanlış.', 'error')
        return redirect(url_for('peronsel_girisi'))

@app.route('/personel-bilgisi')
def personel_bilgisi():
    if 'personel_no' not in session:
        flash('Lütfen önce giriş yapın.', 'error')
        return redirect(url_for('peronsel_girisi'))
    
    aktf_personel = session['personel_no']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM personel where personel_no=%s", (aktf_personel,))
    personel_bilgisi = cur.fetchall()
    print(personel_bilgisi)
    return render_template('personel-bilgisi.html', personel=personel_bilgisi)




@app.route('/', methods=['GET','POST'])
def home():
    cur = mysql.connection.cursor() 
    if request.method == 'POST':

     arama=request.form['arama']
     cur.execute("SELECT * FROM ogrenci WHERE tc_no LIKE '%"+arama+"%'")
     result=cur.fetchall()
     
     return render_template('anasayfa.html',liste=result)

    cur.execute("SELECT count(*) as sayi FROM ogrenci")
    sayi=cur.fetchone()
    sayi=sayi[0]
    
    cur.execute("SELECT * FROM ogrenci ORDER BY ogrenci_adi,ogrenci_soyadi asc ")
    result=cur.fetchall()

    return render_template('anasayfa.html',liste=result,sayi=sayi)

@app.route('/kullanici-sil', methods=['POST'])
def kullanici_sil():
    tc_no = request.form.get('kullanici_silme')
    print("silinen: ",tc_no)
    cur=mysql.connection.cursor()
    cur.execute("DELETE FROM ogrenci WHERE tc_no=%s",(tc_no,))
    mysql.connection.commit()
    cur.close()
    flash('Öğrenci başarıyla silindi.', 'success')
    return redirect(url_for('home'))

    
@app.route('/duzenle', methods=['POST','GET'])
def duzenle():
    tc_no = request.form.get('kullanici_degisiklik')
    cur=mysql.connection.cursor()
    cur.execute("SELECT * FROM ogrenci where tc_no=%s",(tc_no,))
    result=cur.fetchone()
   
    return render_template('duzenle.html',user=result)

@app.route('/kullanici-guncelle', methods=['POST'])
def kullanici_guncelle():
    ad = request.form.get('ad')
    soyad = request.form.get('soyad')
    mail = request.form.get('mail')
    telefon = request.form.get('telefon')
    oda_no = request.form.get('oda_no').strip()
    adres = request.form.get('adres')
    tc_no = request.form.get('degisiklik_yap')
    
    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM odalar WHERE oda_kisi_sayisi>=4")
    oda_dolu = cur.fetchall()
    oda_dolu = str(oda_dolu).strip()
    
    
    if oda_no in oda_dolu:
            flash('Seçtiğiniz oda dolu.', 'error')
            print("oda dolu!!!!!!!!!!")
            return redirect(url_for('home'))
    else:
            update_student(tc_no, ad, soyad, mail, telefon, adres, oda_no)
            print("oda dolu değil!!!!!!!!!!")
            return redirect(url_for('home'))
    
    cur.close()
    return redirect(url_for('home'))

@app.route('/ogrenci-islemleri', methods=['GET','POST'])
def ogrenci_kayit():
 if request.method == 'POST':
    adi = request.form['adi'].strip()
    email = request.form['email'].strip()
    soyadi = request.form['soyadi'].strip()
    tc = request.form['tc_no'].strip()
    tel = request.form['telefon'].strip()
    oda_no = request.form['oda_no'].strip()
    adres = request.form['adres'].strip()
    dogum_tarih = request.form['dogum_tarihi'].strip()
    

    cur = mysql.connection.cursor()  

    if tel[0] != '5' or len(tel) != 10 or not tel.isdigit():
        flash('Telefon numarası 10 haneli olmalı ve 5 ile başlamalıdır.', 'error')
        return redirect(url_for('ogrenci_kayit'))

    if len(tc) != 11 or not tc.isdigit():
        flash('TC kimlik numarası 11 haneli ve sadece rakamlardan oluşmalıdır.', 'error')
        return redirect(url_for('ogrenci_kayit'))
    
    cur.execute("SELECT COUNT(*) FROM ogrenci WHERE ogrenci_mail = %s", (email,))
    mail_check=cur.fetchone()
   
    if mail_check[0] > 0:
        flash('Bu mail adresi zaten kayıtlı.', 'error')
        return redirect(url_for('ogrenci_kayit'))
    
    cur.execute("SELECT * FROM odalar WHERE oda_kisi_sayisi>=4")
    oda=cur.fetchall()
    for i in oda:
        if i[0]==oda_no:
            flash('Bu oda dolu.', 'error')
            return redirect(url_for('ogrenci_kayit'))

    cur.execute(
            "INSERT INTO ogrenci (ogrenci_adi, tc_no, ogrenci_soyadi, ogrenci_mail,ogrenci_adres,ogrenci_tel,oda_no,ogrenci_dogum) VALUES (%s, %s, %s, %s,%s,%s,%s,%s)",
            (adi, tc, soyadi, email,adres,tel,oda_no,dogum_tarih)
        )
    flash('Öğrenci başarıyla eklendi.', 'success')
    mysql.connection.commit() 

 return render_template('ogrenci-islemleri.html')



@app.route('/odalar', methods=['GET','POST'])
def odalar():
    cur = mysql.connection.cursor()
    
    #for  i in range(1,100):
      #cur.execute("INSERT INTO odalar (oda_no) VALUES (%s)",(i,))
      #mysql.connection.commit()
    
    cur.execute("SELECT * FROM odalar ORDER BY oda_no asc")
    result=cur.fetchall()
   
    return render_template('odalar.html',liste=result)

@app.route('/siralama', methods=['POST','GET'])
def sirala():
   
    selected_option = request.form.get('selected_option')
   
    

    cur = mysql.connection.cursor()
    if selected_option == "option1":

        cur.execute("SELECT * FROM odalar WHERE oda_kisi_sayisi = 4")
        result = cur.fetchall()
       
       
        return render_template('odalar.html',liste=result)
    
    elif selected_option == "option2":
        
        cur.execute("SELECT * FROM odalar WHERE oda_kisi_sayisi < 4")
        result = cur.fetchall()
      
        
        return render_template('odalar.html',liste=result)
    
    

@app.route('/test')
def test_connection():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT DATABASE();")
        db_name = cur.fetchone()
        return f"Bağlantı başarılı! Kullanılan veritabanı: {db_name[0]}"
    except Exception as e:
        return f"Bağlantı hatası: {str(e)}"

@app.route('/ogrenci_bilgileri/<tc_no>', methods=['GET'])
def ogrenci_bilgileri(tc_no):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM ogrenci where tc_no=%s",(tc_no,))
    bilgiler=cur.fetchall()
     
    cur.callproc('OgrenciDisiplinKayitlariniGetir', [tc_no])
    disiplin_kayitlari = cur.fetchall()
    cur.close()
    return render_template('ogrenci-bilgileri.html',bilgiler=bilgiler, disiplin_kayitlari=disiplin_kayitlari)


@app.route('/disiplin_kaydi_ekle', methods=['POST'])
def disiplin_islemleri():
    tc_no = request.form.get('tc_no')
    aciklama = request.form.get('aciklama')
    
    cur = mysql.connection.cursor()
    try:
     cur.callproc('DisiplinKaydiEkle', [tc_no, aciklama])
     mysql.connection.commit()
     flash('Disiplin kaydı başarıyla eklendi.', 'success')
    except mysql.connect.Error as err:
        # Hata durumunda hata mesajını döndür
        flash('Hata: ' + str(err), 'error')

    cur.execute("SELECT * FROM ogrenci where tc_no=%s",(tc_no,))
    bilgiler=cur.fetchall()
    return render_template('ogrenci-bilgileri.html',bilgiler=bilgiler)

@app.route('/odadaki_kisiler/<oda_no>')
def odadaki_kisiler(oda_no):
    cur = mysql.connection.cursor()
   
    cur.callproc('OdaOgrencileriListele', [oda_no])
    odadaki_kisiler=cur.fetchall()
    return render_template('odadaki-kisiler.html',liste=odadaki_kisiler)

if __name__ == '__main__':
    app.run(debug=True)
