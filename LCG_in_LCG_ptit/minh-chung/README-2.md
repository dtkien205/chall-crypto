Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```

![alt text](image-4.png)

Docker đã build thành công

![alt text](image-5.png)

Thử kết nối với server:

```
nc 127.0.0.1 1337
```

![alt text](image-6.png)

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-7.png)

Flag is: 
```
blockChainPTIT{0h_n0_cycl1c_lc6_br34k_my_lc6}
```