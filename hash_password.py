import bcrypt

password = b"LUCKY@2032"   # 👈 apna NEW password yahan likho
hashed = bcrypt.hashpw(password, bcrypt.gensalt())

print(hashed.decode())
