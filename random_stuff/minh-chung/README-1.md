Ảnh minh chứng chạy docker

```Dockerfile
docker compose up --build
```

![alt text](image.png)

Docker đã build thành công

![alt text](image-1.png)

Thử kết nối với server:

```
nc 127.0.0.1 1338
```

![alt text](image-2.png)

Tiến hành chạy script tự động kết nối với server, khai thác điểm yếu của bài và nhận được flag

![alt text](image-3.png)

Flag is: 
```
blockChainPTIT{Pseud0_R4nd0m_G3ner4t0r_1s_n0t_th4t_h4rd}
```