Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```

![alt text](image-5.png)

Docker đã build thành công

![alt text](image-6.png)

Thử kết nối với server:

```
nc 127.0.0.1 7005
```

![alt text](image-7.png)

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-8.png)

![alt text](image-9.png)

Flag is: 
```
blockChainPTIT{1_R34lly_1n_l0v3_w17h_crypt0}
```