import bcrypt
pwd = "winter".encode()  # change if you like
print(bcrypt.hashpw(pwd, bcrypt.gensalt()).decode())

