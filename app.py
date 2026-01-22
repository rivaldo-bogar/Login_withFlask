from flask import Flask, render_template, request,redirect,url_for,session,flash
import mysql.connector
import os
from dotenv import load_dotenv
app = Flask(__name__)
app.secret_key = 'valdodeveloper'

# 1. Load variabel dari file .env
load_dotenv()
def get_database_connection():
     return mysql.connector.connect(
     host=os.getenv("DB_HOST"),
     user=os.getenv("DB_USER"),
     password=os.getenv("DB_PASSWORD"),
     database=os.getenv("DB_NAME")   
     )
     

# Route untuk halaman utama (form)
@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST','GET'])
def login():
    conn = get_database_connection()
    cursor = conn.cursor(buffered=True)
    if 'percobaan' not in session:
        session['percobaan'] = 0
        status_button = ""
    if request.method == "POST":
            val_username = request.form['username']
            val_password = request.form['password']
            if not val_username or not val_username.strip() or not val_password or not val_password.strip():
                    status = "kosong"    
                    error_massage = "Anda belum mengisi apapun"
                    print(f"{error_massage}")
                    return render_template('login.html',form_status = status,wajib="required")
            else :
                    query_cek = "SELECT email FROM user_login WHERE email=%s AND pass=%s"
                    #-------- proses dibugging
                    pasing = (val_username,val_password)
                    cursor.execute(query_cek,pasing)
                    result = cursor.fetchone()
                        
                    # --------- batas dibugging
                    if result:
                        query_takeid = """SELECT produk.id_user FROM produk JOIN user_login ON produk.id_user=user_login.id_user WHERE email = %s AND is_delete = 0"""
                        cursor.execute(query_takeid,(val_username,))
                        takeking_id = cursor.fetchall()
                        print(takeking_id)
                        print("Login anda sukses...")
                        session['wel_txt']= val_username
                        session['percobaan'] = 0
                        return redirect(url_for('home_produk'))
                    else:
                        if session['percobaan'] >= 3:
                            status_button ="disabled"
                            print("Anda diblokir karena spam..")
                            return render_template('login.html',btn_info=status_button) 
                        else:
                            session['percobaan'] +=1
                            print("Sepertinya ada yang salah password atau email..") 
                            print("REQUEST USER = ",session['percobaan'])
                            status_button = ""
                            return render_template('login.html') 
        # else:             
        #     session['percobaan'] +=1
        #     print("REQUEST FROM ANOTHER PEOPLE")
        #     if session['percobaan'] >=3:
        #         status_button ="disabled"
        #         return render_template('login.html',btn_info=status_button)

    elif request.method == "GET":
        return render_template('login.html')
    cursor.close()
    conn.close()
    
    

@app.route('/register', methods=['POST','GET'])
def register():
    conn = get_database_connection()
    cursor = conn.cursor(buffered=True)
    
    if request.method == "POST":
        showinfo = True 
        reg_email = request.form['emailreg']
        reg_pass = request.form['passreg']
        if not reg_email or not reg_email.strip() or not reg_pass or not reg_pass.strip():
            print("belum mengisi apapun..")
            return render_template('register.html')

        else:
            cursor.execute("SELECT email FROM user_login WHERE email=%s",(reg_email,))
            cek_email = cursor.fetchone()
            global chemail
            chemail = cek_email
            
            if cek_email:
                print("email itu sudah terdaftar..")
                return render_template('register.html')
                
        
            else:
                register_query = "INSERT INTO user_login(email,pass) VALUES(%s,%s)"
                value_regis = (reg_email,reg_pass)
                cursor.execute(register_query,value_regis)
                conn.commit()       
                return redirect(url_for('login'))
    cursor.close()
    conn.close()
    return render_template('register.html')
    
@app.route('/home_produk', methods=['POST','GET'])
def home_produk():
    conn = get_database_connection()
    cursor = conn.cursor(dictionary=True)
    welcome_text = session.get('wel_txt')

    if not welcome_text:
         return redirect(url_for('login'))
    else:
         
        query_base = """
    SELECT produk.nama_produk,produk.harga_produk,produk.deskripsi_produk,user_login.email FROM produk JOIN user_login ON produk.id_user=user_login.id_user
""" 
        cursor.execute(query_base)
        data_produk = cursor.fetchall()
        return render_template('home_produk.html',mentahan_produk=data_produk,welcome_text=welcome_text)
    return render_template('home_produk.html',welcome_text=welcome_text)

@app.route('/tambah_produk', methods=['POST','GET'])
def tambah_produk():
    conn = get_database_connection()
    cursor = conn.cursor(dictionary=True)
    email_log = session.get('wel_txt')
    print((email_log,))
    mylist_produk = """
    SELECT produk.id_produk,produk.nama_produk,produk.harga_produk,produk.deskripsi_produk FROM produk JOIN user_login ON produk.id_user=user_login.id_user WHERE user_login.email = %s AND produk.is_delete = 0
    """
    cursor.execute(mylist_produk,(email_log,))
    list_product = cursor.fetchall()
    print(list_product)
    cursor = conn.cursor(buffered=True)
    cursor.execute("SELECT id_user FROM user_login WHERE email=%s",(email_log,))
    id_user = cursor.fetchone()
    convert_id = str(id_user[0])
    session['user_id']=id_user[0]
    #print(cover['id_produk'])
    if not email_log:

         return redirect(url_for('login')) 
    else :
         if request.method == "POST":
            
            name_produk = request.form['name_produk']
            harga_produk = request.form['harga_produk']
            deskripsi_produk = request.form['deskripsi_produk']
            

            if id_user:
                 if not name_produk or not name_produk.strip or not harga_produk or not harga_produk.strip():
                        print("Belum mengisi: nama produk dan harga")
                        return render_template('tambah_produk.html',email_log=email_log)
                 else :
                      
                        add_product = "INSERT INTO produk(id_user,nama_produk,harga_produk,deskripsi_produk) VALUES(%s,%s,%s,%s)"
                        nil_product = (convert_id,name_produk,harga_produk,deskripsi_produk)
                        cursor.execute(add_product,nil_product)
                        conn.commit()
                        return redirect(url_for('tambah_produk'))

            else:
                 print(f"Gagal memuat id..sepertinya ada masalah.")

    cursor.close()
    conn.close()     
    return render_template('tambah_produk.html',email_log=email_log,tpproduk=list_product)
    
@app.route('/logout')
def logout():
     session.clear()
     print("anda telah logout")
     return redirect(url_for('login'))

@app.route('/delete/<int:id_target>')
def delete_btn(id_target):  
    conn = get_database_connection()
    cursor = conn.cursor(buffered=True)
    take_id = session.get('user_id')
    print(id_target)
    print(f"ID berhasil ditemukan : {take_id}")
    delete_query = "UPDATE produk SET is_delete = 1,deleted_at=NOW(),deleted_by = %s WHERE id_produk = %s AND id_user = %s"
    cursor.execute(delete_query,(take_id,id_target,take_id))
    conn.commit() 
    return redirect(url_for('tambah_produk'))





if __name__ == '__main__':
    # Debug=True agar server otomatis restart jika ada perubahan kode
    app.run(debug=True, port=5000)
