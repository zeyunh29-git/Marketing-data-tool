import bcrypt

# Replace with the hash from your database
stored_hash = b"$2b$12$2PSqlRSOIxwx/vOhww/c7O./MpUiD.iKdykUYPw.yt4Wt6tdZP2UC"  # must be bytes
# Replace with the password you want to check
password = b"winter"

print(bcrypt.checkpw(password, stored_hash))
