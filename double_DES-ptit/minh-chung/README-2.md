Challenge cung cấp file `chall.py` cho player

Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```

![alt text](image-4.png)

Docker đã build thành công

![alt text](image-5.png)

Thử kết nối với server:

```
nc 127.0.0.1 8573
```

![alt text](image-6.png)

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-7.png)

Flag is: 
```
blockChainPTIT{m33t_in_th3_m1ddl3_d0uble_d3s}
```