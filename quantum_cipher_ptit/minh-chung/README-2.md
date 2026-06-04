Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```

![alt text](image-4.png)

Docker đã build thành công

![alt text](image-5.png)

Thử kết nối với server:

```
nc 127.0.0.1 9100
```

![alt text](image-6.png)

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-7.png)

Flag is: 
```
blockChainPTIT{1NV4R14N7_5U85P4C35_4ND_UN174R17Y}
```