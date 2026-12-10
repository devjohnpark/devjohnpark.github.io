---
title: "[Linux] Host와 Hosting이란?"
date: 2024-09-30 16:45:54 +0900
categories: ["Linux"]
tags: ["Hosting", "host", "localhost"]
render_with_liquid: false
thumbnail: /assets/img/posts/84/thumb.png
description: "에어비엔비에서 집주인을 host라 하고, 그 집에 잠시 상주 하는 사람을 guest라 부른다. 집주인은 집을 일정기간 빌려주어 사람들에게 서비스를 제공한다."
image: /assets/img/posts/84/thumb.png
---

## Host와 Hosting

#### Host의 개념

에어비엔비에서 집주인을 host라 하고, 그 집에 잠시 상주 하는 사람을 guest라 부른다. 집주인은 집을 일정기간 빌려주어 사람들에게 서비스를 제공한다. 마찬가지로 해당 컴퓨터 주인을 host 부르며, 조금 더 정확히는 네트워크 망에 연결된 다른 디바이스에게 데이터를 제공할 수 있는 디바이스를 호스트라 한다.

그렇다면 네트워크에 연결되어 있을려면 무엇이 필요한가? 인터넷상의 주소가 필요하다. 그것이 IP(Internet Protocol)이다. 그중에서도 인터넷 상의 고유의 주소인 Public IP가 필요하며, 디바이스가 통신망에 연결되어 있어야한다. 디바이스가 인터넷 주소가 있으면, 그 집에서 서비스를 제공할 수 있으므로 host로서 역할을 할수 있게 된다.

따라서 IP가지며 인터넷과 연결된 모든 디바이스는 **네트워크에 연결되어 있어서 서로 데이터를 주고 받을 수 있기 때문에** host이다. 그러한 디바이스는 컴퓨터, 스마트폰, 라우터 등이 될 수 있는 것이다.

#### Hosting이란?

서버를 구성한 후에 네트워크에 연결하여, 서비스를 제공하도록 하는 것이다. 물리적 서버를 설치하고 소프트웨어적 서버를 구성한 뒤, IP 대역대에 맞는 통신망에 연결시켜서 서비스를 제공할 수 있게 만든다.

---

## OS에서 host 조회

아래는 Linux(ubuntu) 서버의 host들을 조회한 결과이다. /etc/hosts 경로에 해당 파일이 존재한다. 

![OS에서 host 조회](/assets/img/posts/84/01.png)

localhost와 ubuntutestserver 두 개의 hostname이 존재하는 것을 볼 수 있다. Host는 통신을 하기 위해 각 IP를 갖는 것을 볼 수 있다. localhost는 127.0.0.1를 갖는다.

localhost는 말그대로, 로컬에서의 호스트 역할을 하는 컴퓨터(디바이스)를 의미한다.  
즉, 세션이 원격지에서 처리하는 호스트가 아니고, 해당 PC안의(로컬)에서 부터 연결된 세션이다.  
자기 자신이 호스트가 되며, 클라이언트와 서버가 동일한 세션인 것이다.

ubuntutestserver은 내가 지정해준 호스트 서버의 이름이며, **원격에서의 호스트 역할을 하는 컴퓨터(디바이스)를 의미**한다.

아래의 그림은 ip addr 명령어로 ip 및 네트워크 정보들을 조회한 결과이다. 

![OS에서 host 조회](/assets/img/posts/84/02.png)

localhost는 컴퓨터 네트워크에서 사용하는 loopback이란 이름의 이더넷(네트워크 인터페이스)의 주소를 갖는다. loopback은 OS가 **자기 자신에게 보내는 데이터를 처리하기 위한 물리 포트가 존재하지 않는 가상의 이더넷**이다. 만일 80 포트로 localhost에 대한 세션 연결시, 아래 그림 처럼 loopback을 형상화 시킨다. 

![OS에서 host 조회](/assets/img/posts/84/03.png)

**따라서 해당 서버에서 localhost의 대한 네트워크 작업 요청시, 위의 그림처럼 네트워크 스택에서 Application layer에서 Ethernet의 계층인, Data link layer에 도달후에 다시 Application layer로 순회하기 때문에, loopback이라 부른다.**

localhost의 ethernet은 Virtual ethernet이므로, MAC 주소는 00:00:00:00:00:00이고 브로드 캐스트때 MAC 주소 또한 00:00:00:00:00:00이다. 반면에, ens160의 ethernet은 MAC 주소가 존재하고 브로드 캐스트때 MAC 주소는 ff:ff:ff:ff:ff:ff이다.

---

## Localhost 관점에서 웹서버 살펴보기

아래의 예시는 Node.js와 express, javascript로 간단한 로컬환경에서 돌아가는 아주 간단한 웹서버이다. **Socket이 Listening 하게되면, 3000 포트를 열고 해당 포트로 들어오는 패킷에 대해서 localhost(127.0.0.1)가 담당하게 하게 된다.**

```java
// ts : import http from 'http';

const http = require('http');

// localhost=127.0.0.1, loopback=virtual ethernet name, loopback value=00:00:00:00:00:00
const host = 'localhost'; 
const port = 3000;

// create web server

// return {...}

const server = http.createServer((req, res) => {
    res.writeHead(200, {'Content-Type': 'text/html'});
    res.end('<h1>Hello World<h1/>');
});

server.listen(port, host, () => {
    console.log('Sever running on http://localhost:3000');
});
```

이제 웹서버를 실행시켜. 리눅스에서 netstat(network statics) 명령어로 Listen 상태에 있는 모든 네트워크 소켓의 목록을 출력할수 있다. 

![Localhost 관점에서 웹서버 살펴보기](/assets/img/posts/84/04.png)

127.0.0.1와 3000번 포트가 맵핑된 소켓이 Listen 상태이므로 정상 실행중이다.

---

## Linux에서 Host 조회 , 변경

#### 1. Hostname을 보는 방법

 /etc/hosts에 hosname과 ip가 맵핑된 파일이 존재한다.

![1. Hostname을 보는 방법](/assets/img/posts/84/05.png)

아래의 명령어를 사용하면 현재 내 컴퓨터의 Hostname 을 볼 수 있다.

```
hostname
```

#### 2. Hostname 변경하기

아래의 명령어를 통해 내가 현재 사용하고 있는 컴퓨터의 hostname 을 변경할 수 있다. 하지만 명심해야 할 것은 해당 명령어는 /etc/hostname 파일과 /etc/hosts 파일의 내용을 둘 다 변경한다. 따라서 만일 파일을 직접 수동으로 편집할 경우에는 vi /etc/hostname → hostname 변경과 vi /etc/hosts → host를 지칭하고 있는 ip주소 변경이 필요하다.

```bash
sudo hostnamectl set-hostname [NEW_NAME]
```

---

## Virtual Host란?

웹 서버를 운영하다 보면, **여러 서비스들을 한 물리적 서버에서 운영해야 하는 경우**가 생긴다. 모든 서비스마다 각자 배정된 서버(호스트)가 있다면 좋겠지만 그러기엔 비용이 많이든다.

하나의 IP로 여려 웹사이트를 운영하는 방법이 있다. 여러 서비스를 제공할때, 도메인 네임별로 다른 웹서비스를 제공하는 것이다. 간단한 예로 아파치에서, 서브 도메인 네임별로 다른 root 디렉터리를 클라이언트에게 보여줄수 있다.

```html
<VirtualHost *:80> 
    DocumentRoot /home/example/sub1
    ServerName sub1.example.com 
</VirtualHost> 

<VirtualHost *:80>
    DocumentRoot /home/example/sub2
    ServerName sub2.w114srv.com 
</VirtualHost>
```
