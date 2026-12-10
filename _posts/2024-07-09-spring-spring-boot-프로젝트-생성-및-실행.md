---
title: "[Spring] Spring Boot 프로젝트 생성 및 실행"
date: 2024-07-09 23:28:03 +0900
categories: ["Spring"]
tags: ["Spring Boot", "Spring Web", "Thymeleaf", "Tomcat", "gradle", "jarlauncher", "spring", "spring initializr"]
render_with_liquid: false
thumbnail: /assets/img/posts/47/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/Spring-Boot-%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8-%EC%83%9D%EC%84%B1-%EB%B0%8F-%EC%8B%A4%ED%96%89"
---

## Spring Boot 프로젝트 생성

먼저, Spring Boot 프로젝트를 생성전에 java를 설치해줘야한다.

Spring initializr은 spring boot 프로젝트를 생성하는 웹 기반 도구이다. 해당 사이트 주소이다. <https://start.spring.io/> 

![image1](/assets/img/posts/47/01.png)

옛날에는 spring 프로젝트를 밑바닥부터 만들었지만, 현재는 spring boot로 프로젝트를 생성한다. 그리고 Spring Initiallizer로 프로젝트를 생성하면 해당 프로젝트에 gradle이 자동으로 설치되지만, 원래는 수동으로 해줘야했었다.

#### Spring 프로젝트 생성시 필요한 초기 설정값 저장

- Project: 어떠한 빌드 시스템으로 프로젝트를 빌드할지 선택
- Spring Boot: Spring Boot Version(3.3.1)
- Project MetaData
  - Group: com.[company_name]
  - Artifact: 빌드 되고 나온 결과물
  - Descpription
  - Name이나 Package name은 Artifact에 따라 자동완성된다.
  - Packaging: 압축할 파일 형식
  - Java: 자바 버전 (21)
- Dependencies: 필요한 라이브러리
  - Spring Web: 웹 프로젝트 만들기 위해 필요한 라이브러리 (RESTful API 내장, Spring MVC을 사용한 애플리케이션, 톰켓 웹서버를 컨테이너에 실어서 사용)
  - Thymeleaf: 서버에서 HTML 파일을 렌더링하는 엔진 (웹 브라우저에 정적 웹페이지를 보여주기 위한 서버 사이드 자바 템플릿 엔진)

**참고**

- Spring Boot 설치: <https://start.spring.io/>
- Spring Boot 버전별 서포트: <https://spring.io/projects/spring-boot#support>

---

## Spring Boot 프로젝트 디렉터리 구조

1. 다운로드한 압축파일을 특정 경로에 풀고, intellij에서 build.gradle 파일을 Open as a project로 열기
2. 프로젝트를 열면, 원격으로 필요한 라이브러리를 수십 MB(MegaByte)를 다운받는다. (네트워킹 필요하고 로딩 시간 소요)

다음은 빌드된 spring 프로젝트의 디렉터리 구조이다. 

![image2](/assets/img/posts/47/02.png)

- **.idea**: intellij IDEA의 설정 파일
- **src** (source code)
  - **main**
    - java: 자바로 작성한 소스코드 저장하는 디렉토리
  - **resource**: 자바 소스코드 파일을 제외한 xml, html, properties와 같은 설정 파일을 저장하는 디렉토리
  - **test**: 테스트 코드를 저장하는 directory
- **gitignore**: spring 프로젝트에서 소스코드 파일만 git에 업로드 할수 있게끔 자동으로 설정해준다.

나머지 gradle 관련 파일은 [Gradle 구성요소와 빌드 과정](https://devjohnpark.tistory.com/entry/Gradle-%EA%B5%AC%EC%84%B1%EC%9A%94%EC%86%8C%EC%99%80-%EB%B9%8C%EB%93%9C-%EA%B3%BC%EC%A0%95)에 설명하였다.

---

## Spring Boot Library 구조

#### Spring Boot Library

- spring-boot-starter-web
  - spring-boot-starter-tomcat: tomcat (web application server)
  - spring-webmvc: spring web mvc
- spring-boot-starter-thymeleaf: thymeleaf template engine(view)
- spring-boot-starter(공통): spring boot + spring core framework + logging library
  - spring-boot
    - spring-core
  - spring-boot-starter-logging
    - logback, slf4

과거에는 tomcat WAS(Web Application Server)를 설치하여, java 코드를 넣는 방식으로 하여서 웹서버와 라이브러리와 완전히 분리된 방식이었다. 그리나 현재는 소스 라이브러리(spring-boot-starter-web)에서 tomcat을 embed되어있어서, spring boot 애플리케이션을 실행만하여도 웹서버가 실행된다. 

![image3](/assets/img/posts/47/03.png)

spring-boot-starter 라이브러리를 가져오면, 의존성에 의하여 logging 라이브러리인 logback와 slf4까지 땡겨온다. println을 쓰는 것이 아닌, 로그를 저장하고 관리하기 위하여 해당 라이브러리들을 쓴다. 

![image4](/assets/img/posts/47/04.png)

#### Test Library

- spring-boot-starter-test
  - junit: 유닛 테스트(unit test) 프레임워크
  - mockito: mock library
  - assertj: 테스트 코드를 좀 더 편하게 작성하게 도와주는 라이브러리
  - spring-test: spring 통합 테스트 (integration test) 지원

![image5](/assets/img/posts/47/05.png)

---

## IDE에서 Spring Boot로 웹 서버 실행

HelloApplication.main 메서드 실행를 실행시키면, Spring Boot 애플리케이션이 실행되면서 Spring Web에 내장된 tomcat 웹 서버를 로드하고 실행시킨다.

```java
import org.springframework.boot.SpringApplication;  
import org.springframework.boot.autoconfigure.SpringBootApplication;  

@SpringBootApplication  
public class HelloApplication {  

    public static void main(String[] args) {  
       SpringApplication.run(DemoApplication.class, args);  
    }  

}
```

Tomcat started on port 8080 (http) with context path '/'을 보면, tomcat이 실행되면서 8080 port 열리고 웹서버 실행되는 것을 확인할 수 있다. 

![image6](/assets/img/posts/47/06.png)

현재 로컬(컴퓨터)에서 웹 서비스를 제공하는 호스트 역할을 하므로, 브라우저에서 통해 [http://localhost:8080으로](http://localhost:8080%EC%9C%BC%EB%A1%9C/) 접속하여 웹 서버가 실행되고 있는지 확인이 가능하다. 

![image7](/assets/img/posts/47/07.png)

---

## CLI에서 Spring Boot로 웹 서버 실행

Spring Boot 애플리케이션을 빌드 후 실행하는 내용이다. 앞선 빌드 내용은 [Gradle 구성요소와 빌드 과정](https://devjohnpark.tistory.com/entry/Gradle-%EA%B5%AC%EC%84%B1%EC%9A%94%EC%86%8C%EC%99%80-%EB%B9%8C%EB%93%9C-%EA%B3%BC%EC%A0%95)에 설명되어있다.

**Spring Boot 애플리케이션과 함께 필요한 모든 의존 라이브러리와 리소스 파일 그리고 개발자가 작성한 클래스까지 단일 jar 파일에 포함하여 패키징된다. 이를 통해, 별도의 라이브러리 파일을 설정하거나 배포할 필요 없이, 단일 파일만으로 애플리케이션을 쉽게 배포할 수 있다.**

그러나 과거에는 tomcat을 서버에 설치하고, 웹 애플리케이션을 패키징하여 war(web application archive) 파일을 생성하고 war 파일을 tomcat의 webapps 디렉터리에 배포하였다. 그리고 tomcat 설치 디렉터리 내의 bin 디렉터리에서 startup.sh 명령어로 웹 서버 실행시켰다.

**하지만 Spring Boot 애플리케이션을 서버에 배포할때, 패키징된 단일 JAR 파일만 서버에 저장시키고 명령어로 **JAR** 파일만 실행시키면되므로 매우 간편하다.**

다음 명령어로 Gradle 빌드 툴로 빌드까지 마쳐서 생성된, hello-spring-0.0.1-SNAPSHOT.jar 파일을 실행 시킬 수 있다.

```
java -jar hello-spring-0.0.1-SNAPSHOT.jar
```

java 프로그램은 자바 애플리케이션을 실행하기 위해 자바 가상 머신(JVM)을 메모리를 시작하고 관리하는 프로그램이다. 위의 명령어를 실행시키면, JVM을 메모리에로드시키고 JVM에게 지정된 JAR 파일을 실행하라고 지시한다. JVM은 JAR 파일을 압축된 상태로 유지하면서 그 내부의 클래스 파일과 리소스를 직접 읽고 실행할 수 있다.

이렇게 Spring Boot 애플리케이션이 패키징된 JAR 파일을 JVM이 실행하게되면, 다음과 같은 순서로 수행된다.

#### 1. META-INF/MANIFEST.MF 파일에서 실행할 클래스 결정

JVM이 JAR 파일을 열고 META-INF/MANIFEST.MF 파일을 읽어서, JAR 파일에서 실행해야 할 클래스를 결정한다. 

![image8](/assets/img/posts/47/08.png)

#### 2. JarLauncher 클래스 로드

Main-Class 속성에 지정된 org.springframework.boot.loader.launch.JarLauncher 클래스가 로드된다. JarLauncher는 Spring Boot의 부트스트랩 클래스이며, JAR 파일을 실행하고 Spring Boot **애플리케이션을 초기화**하는 역할을 한다.

#### 3. SpringApplication 클래스 로드

JarLauncher는 META-INF/MANIFEST.MF 파일에서 Start-Class 속성에 지정된com.hello_spring.hello_spring.HelloSpringApplication 클래스를 찾으며, 이 클래스는 로드 되게 된다.

#### 4. 메인 메서드 실행

JarLauncher는 com.hello_spring.hello_spring.HelloSpringApplication 클래스의 main 메서드를 실행하여, Spring Boot 애플리케이션이 시작되면서 Spring Web에 내장된 tomcat 웹 서버를 로드하고 실행시킨다.

![image9](/assets/img/posts/47/09.png)

---

## 가상 머신 띄워서 웹 서버 실행하기

VMWare 가상 머신을 띄어놓고 우분투 서버를 설치 후에 temurin-21-jdk을 설치하였다. temurin jdk 설치 방법은 다음 링크에 있다. <https://adoptium.net/installation/linux/>

로컬에서 우분투 서버의 /usr/local/src 경로에 hello-spring-0.0.1-SNAPSHOT.jar 파일을 전송하였다. 

![image10](/assets/img/posts/47/10.png)

간단하게 로컬에서 SCP (Secure Copy Protocol)을 통하여 원격 컴퓨터(서버)에 파일을 전송할 수 있다. SCP는 파일을 원격 호스트 간에 안전하게 전송하기 위해 SSH(Secure Shell)를 사용하는 네트워크 프로토콜이다.

다음 명령어는 scp [옵션] [로컬 파일 경로] [사용자 이름]@[서버 IP 주소]:[원격 경로]이다. 파일 전송이 안될경우, -v 옵션으로 디버깅할 수 있다.

```
scp hello-spring-0.0.1-SNAPSHOT.jar root@192.168.23.128:/usr/local/src
```

hello-spring-0.0.1-SNAPSHOT.jar 파일을 실행만시키면 배포된다. 그리고나서 브라우저에서 서버의 http 프로토콜을 통해, 웹서버가 정상적으로 동작되어 웹 서비스를 제공할수 있는 상태인지 확인할 수 있다.

```
java -jar hello-spring-0.0.1-SNAPSHOT.jar
```

![image11](/assets/img/posts/47/11.png)

`http://[ip]:8080`으로 접속하여 웹서버 정삭 작동 확인 

![image12](/assets/img/posts/47/12.png)

서버가 외부에서 통신할 수만 있도록 호스팅만 한다면, Spring Boot 애플리케이션은 패키징된 단일 JAR 파일만 서버에 저장시키고  명령어로 JAR 파일만 실행시키면 매우 간편하게 배포되는 것을 알 수 있다.

---

**참고**

- 김영한 스프링 입문 - 코드로 배우는 스프링 부트, 웹 MVC, DB 접근 기술
