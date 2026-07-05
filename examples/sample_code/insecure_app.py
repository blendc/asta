"""Deliberately insecure Python code demonstrating vulnerabilities.

Used to verify the security scan rules (eval, shell injection, SQL
injection, weak crypto, etc.).
"""



import hashlib

import os

import pickle

import sqlite3

import subprocess

from Crypto.Cipher import DES



                            

ADMIN_API_KEY = "sk_live_51NzY2D2eFk3sL8z1"

DB_PASSWORD = "super-secret-password-123!"





def insecure_eval(user_input: str):

    """CWE-95: Dangerous eval call with user input."""

                                        

    return eval(user_input)





def safe_eval():

    """Literal eval which is lower risk."""

                                              

    return eval("[1, 2, 3]")





def execute_command(user_provided_cmd: str):

    """CWE-78: Command injection using os.system and shell=True."""

                      

    os.system(f"echo {user_provided_cmd}")



                                       

    subprocess.run(f"ping {user_provided_cmd}", shell=True)



                                          

    subprocess.run(["ping", "-c", "1", user_provided_cmd], shell=False)





def fetch_db_user(user_id: str):

    """CWE-89: SQL Injection via string formatting."""

    conn = sqlite3.connect("users.db")

    cursor = conn.cursor()



                                                  

    query = f"SELECT * FROM users WHERE id = '{user_id}'"

    cursor.execute(query)



                                                   

    cursor.execute("SELECT * FROM users WHERE username = '%s'" % user_id)



                               

    cursor.execute("SELECT * FROM users WHERE email = ?", (user_id,))

    return cursor.fetchall()





def load_user_session(session_data: bytes):

    """CWE-502: Deserialization of untrusted data via pickle."""

                         

    return pickle.loads(session_data)





def load_config_file(yaml_data: str):

    """CWE-502: Unsafe YAML deserialization."""

    import yaml



                                         

    return yaml.load(yaml_data)



                          

                                      





def hash_credentials(password: str):

    """CWE-328: Weak hashing algorithm (MD5/SHA1)."""

                  

    h1 = hashlib.md5(password.encode()).hexdigest()



                   

    h2 = hashlib.sha1(password.encode()).hexdigest()



                                                   

    h3 = hashlib.new("md5", password.encode()).hexdigest()



                  

    h4 = hashlib.sha256(password.encode()).hexdigest()



    return h1, h2, h3, h4





def use_des_cipher(key: bytes, plaintext: bytes):

    """CWE-327: Broken or risky cryptographic cipher (DES)."""

                        

    cipher = DES.new(key, DES.MODE_ECB)

    return cipher.encrypt(plaintext)

