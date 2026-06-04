Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```
![alt text](image-1.png)

Docker đã build thành công

![alt text](image.png)

Thử kết nối với server:

```
nc 127.0.0.1 7002
```

![alt text](image-3.png)

Nếu chưa có module `Crypto` thì tải:

```
pip install pycryptodome --break-system-packages
```

Tiếp tục tải các module `pwntools, fpylll, cysignals`

```
pip install pwntools cysignals fpylll --break-system-packages
```

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-2.png)

Flag is: 
```
blockChainPTIT{dlp_and_bkz_with_big_blocksize_together}
```