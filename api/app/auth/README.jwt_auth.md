### Issue RSA private key + public key pair

Для запуска контейнера необходимо в директории <project>/backend/app/certs создать ключи:

```bash
# Generate an RSA private key, of size 2048
openssl genrsa -out jwt-private.pem 2048
```

```bash
# Extract the public key from the key pair, which can be used in a certificate
openssl rsa -in jwt-private.pem -outform PEM -pubout -out jwt-public.pem
```