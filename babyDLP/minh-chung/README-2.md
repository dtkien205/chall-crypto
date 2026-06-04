Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```
![alt text](image-4.png)

Docker đã build thành công

![alt text](image-5.png)

Thử kết nối với server:

```
nc 127.0.0.1 7002
```

![alt text](image-6.png)

Nếu chưa có module `Crypto` thì tải:

```
pip install pycryptodome --break-system-packages
```

Tiếp tục tải các module `pwntools, fpylll, cysignals`

```
pip install pwntools cysignals fpylll --break-system-packages
```

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-8.png)

Flag is: 
```
blockChainPTIT{dlp_and_bkz_with_big_blocksize_together}
```