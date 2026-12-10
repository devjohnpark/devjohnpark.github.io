---
title: "[Java] 프록시 패턴 (Factory Pattern)"
date: 2024-07-18 13:25:43 +0900
categories: ["Design Pattern"]
tags: ["DI(Dependency Injection)", "ioc(inversion of control)", "proxy pattern"]
render_with_liquid: false
thumbnail: /assets/img/posts/51/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/%ED%94%84%EB%A1%9D%EC%8B%9C-%ED%8C%A8%ED%84%B4-Factory-Pattern"
---

[DI(Dependency Injection)와 IoC(Inversion of Control)](https://devjohnpark.tistory.com/entry/Java-DI-Dependency-Injection%EC%9D%98-%EC%9D%B4%ED%95%B4%EC%99%80-IoC-DIP-Factory-%ED%8C%A8%ED%84%B4) 글에 이어서, 프록시 패턴(proxy pattern)에 대해서 설명하려고한다. 아래의 프록시 패턴의 코드 예제는 이 링크에 이어서 작성을 한다.

[[Java] DI(Dependency Injection)와 IoC(Inversion of Control)

의존성 주입(Dependency Injection) 및 IoC, DIP, Factory 패턴을 설명하기 위해서, Oauth를 사용한 애플, 구글, 페이스북 로그인 구현시에 필요한 인증(Authentication)을 예시로 들것이다.객체의 내부에서 의존

devjohnpark.tistory.com](https://devjohnpark.tistory.com/entry/Java-DI-Dependency-Injection%EC%9D%98-%EC%9D%B4%ED%95%B4%EC%99%80-IoC-DIP-Factory-%ED%8C%A8%ED%84%B4)

---

## 프록시 패턴 (Factory Pattern)

#### 프록시 패턴 적용 예제

기존의 객체들의 의존성 관계 구조는 이랬다. 

![image1](/assets/img/posts/51/01.png)

만일, 각 Authenticator에서 IAuthenticator 인터페이스에서 정의한 authenticate 메서드의 실행시간을 측정하고 싶다면 어떻게 해야할까?

Authenticator(AppleAuthenticator, FacebookAuthticator, GoogleAuthenticator) 클래스는 authenticate 메서드가 구현되어있다. 이 각 클래스들의 authenticate 메서드 전과 후로 시간을 측정하는 일일히 넣어줄수도 있다. 그러나 이보다는 한번에 묶어서 시간 측정을 하도록해서 중복을 제거하는 것이 나중에 코드가 변경할때 반복적인 작업을 없애서 실수를 줄여준다.

**다른 클래스에서 authenticate 메서드를 오버라이딩해서 시간을 측정하는 코드로 감쌀수 있으면 가능하다.** **그러므로 authenticate 메서드를 정의한 IAuthenticator 인터페이스를 구현한 클래스를 작성하고, 이 클래스의 멤버로 Authenticator의 객체만 주입받으면 된다.**

```java
class AuthenticatorProxy implements IAuthenticator {  
    // AppleAuthenticator, FacebookAuthticator, GoogleAuthenticator 
    private final IAuthenticator realIAuthenticator;

    // Authenticator 객체 외부에서 주입
    public AuthenticatorProxy(IAuthenticator realIAuthenticator) {  
        this.realIAuthenticator = realIAuthenticator;  
    }  

    @Override  
    public void authenticate(String username, String useremail) {  
        // 실행 시간 측정을 위한 시작 시간 기록  
        long startTime = System.currentTimeMillis();  

        realIAuthenticator.authenticate(username, useremail);  

        // 실행 시간 측정을 위한 종료 시간 기록  
        long endTime = System.currentTimeMillis();  

        // 실행 시간 계산  
        long duration = endTime - startTime;  

        // 실행 시간 출력  
        System.out.println(String.format("authenticate method execution time: %dms.\n", duration));
    }  
}
```

오버라이딩한 authenticate는 해당 인증을 수행할 뿐만 아니라 시간까지 측정하므로 역할이 두개이다. 따라서 authenticate 메서드를 매개변수로 받는 measureExecutionTime 메서드에서 시간을 측정하도록 변경하였다.

```java
class AuthenticatorProxy implements IAuthenticator {  
    // AppleAuthenticator, FacebookAuthticator, GoogleAuthenticator 
    private final IAuthenticator realIAuthenticator;

    public AuthenticatorProxy(IAuthenticator realIAuthenticator) {  
        this.realIAuthenticator = realIAuthenticator;  
    }  

    @Override  
    public void authenticate(String username, String useremail) {  
        measureExecutionTime(() -> realIAuthenticator.authenticate(username, useremail));  
    }  

    private void measureExecutionTime(Runnable method) {  
        // 실행 시간 측정을 위한 시작 시간 기록  
        long startTime = System.currentTimeMillis();  

        method.run();  

        // 실행 시간 측정을 위한 종료 시간 기록  
        long endTime = System.currentTimeMillis();  

        // 실행 시간 계산  
        long duration = endTime - startTime;  

        // 실행 시간 출력  
        System.out.println(String.format("authenticate method execution time: %dms.\n", duration));  
    }
}
```

로그인을 요청(loginService.login)하는 클라이언트 클래스를 작성하여 실행 결과를 출력하였다.

```java
class LoginService {  
	private final IAuthenticator authenticator;
	
    public LoginService(IAuthenticator authenticator) {  
	    // LoginService 클래스 외부에서 AppleAuthenticator 객체 주입
        this.authenticator = authenticator;  
    }  
  
    public void login(String username, String useremail) {  
        authenticator.authenticate(username, useremail);  
        // 나머지 로그인 로직  
    }  
}

public class Client {  
    public static void main(String[] args) {  
        IAuthenticator authenticator = new AppleAuthenticator();  
        AuthenticatorProxy authenticatorProxy = new AuthenticatorProxy(IAuthenticator);  
		LoginService loginService = new LoginService(authenticatorProxy);

        // authenticate method execution time: 32ms.
        loginService.login("john park", "devjohnpark@gmail.com");  
    }  
}
```

이로써, 객체들의 의존성 관계도는 AuthenticatorProxy가 IAuthenticator의 추상 메서드 구현으로 인해 의존성이 역전된 상태이고, AuthenticatorProxy는 생성자의 매개변수로 IAuthenticator 타입의 객체인 Authenticator(AppleAuthenticator, FacebookAuthticator, GoogleAuthenticator )를 참조한다. 

![image2](/assets/img/posts/51/02.png)

이로써, 예제에서는 Authenticator의 메서드 실행 시간을 측정 작업을 여러 객체에 한번에 적용하기 위해서 AuthenticatorProxy 클래스를 추가하였다.

**이러한 방식을 프록시 패턴(Proxy Pattern)이라 하며, 실제 객체(RealSubject)와 동일한 인터페이스(Subject)를 구현하여 실제 객체에 대한 접근을 제어하거나 추가적인 기능을 제공하기 위해 대리 객체(Proxy)를 사용하는 패턴이다.** 

![image3](/assets/img/posts/51/03.png)

여기서는 실제 객체는 여러 Authenticator들이고, 실제 객체와 동일한 인터페이스는 IAuthenticator, 대리 객체는 AuthenticatorProxy이며, 메서드 실행 시간 측정 작업기능을 추가하였다.

**프록시 패턴은 객체 지향 프로그래밍에서 자주 사용되는 패턴으로, 여러 실제 객체에 대한 접근을 제어하거나 로깅, 캐싱, 권한 검사 등의 부가적인 기능을 추가할 수도 있다.**

#### 프록시 패턴 일반화

위의 그림을 좀 더 구체적으로 표현하면 다음과 같다. 

![image4](/assets/img/posts/51/04.png)

**위의 그림처럼 프록시(Proxy)가 클라이언트(Client)로부터의 실제 객체(Real Subject)의 접근을 대신해서 실제 객체의 메서드 호출 전후(Pre/Pos)로 로직을 수행할수 있다.**

이것은 프록시와 실제 객체가 **공통 인터페이스(Subject)**를 구현하여서 가능한것이다. 프록시와 실제 객체는 **공통의 인터페이스(인터페이스나 추상 클래스)**의 메서드를 구현하면, 프록시 객체에서 실제 객체를 감쌀수 있다. 그래서 클라이언트에서 프록시의 메서드에 접근하고, 프록시 메서드에서 실제 객체의 메서드를 접근할 수 있기 때문이다.

위의 그림을 코드로 나타내면 다음과 같다. Subject 공통 인터페이스를 구현한 Proxy 클래스의request 메서드에서 RealSubject의 request 메서드를 접근 하도록 구현하였다.

```java
// Subject: 프록시와 실제 객체가 구현해야 하는 공통 인터페이스  
interface Subject {  
    void request();  
}  

// RealSubject: 프록시가 대리하는 실제 객체  
class RealSubject implements Subject {  
    @Override  
    public void request() {  
        System.out.println("RealSubject: Handling request.");  
    }  
}  

// Proxy: 실제 객체에 대한 대리자  
class Proxy implements Subject {  
    priate RealSubject realSubject;  

    private void preAction() {  
        System.out.println("[실제 객체의 메서드 호출 전 작업 수행]");  
        if (realSubject == null) {  
            realSubject = new RealSubject(); // 실제 객체를 지연 초기화  
        } 
    }        

    private void postAction() {  
        System.out.println("[실제 객체의 메서드 호출 후 작업 수행]");  
    }  

    @Override  
    public void request() {   
        preAction();  
        realSubject.request(); // 실제 객체에 요청 위임  
        postAction();  
    }  
}  

// 클라이언트 코드  
public class Client {  
    public static void main(String[] args) {  
        // 클라이언트는 Proxy를 통해 RealSubject에 접근  
        Subject proxy = new Proxy();  
        proxy.request();  
    }  
}
```

**프록시 객체에서 실제 객체의 메서드 호출 전후로 로직을 수행할수 있기 때문에 다음과 같은 기능을 수행할수 있다.**

1. 예제의 RealSubject(프록시) 객체처럼 실제 객체의 생성을 지연시켜 필요한 시점에 객체를 생성할 수 있다.
2. 프록시 객체에서 권한 및 인증을 수행하여 실제 객체에 대해 접근을 제어할 수 있다.
3. 2번과 유사하게 프록시 객체에서 실제 객체를 보호하여 악의적인 접근으로부터 객체를 보호할 수 있다.
4. 실제 객체의 메서드 호출 전후에 로깅을 추가하여 시스템 동작을 모니터링하고 디버깅할 수 있다.
5. 실제 객체를 통해 자주 요청되는 데이터를 미리 저장하여, 프록시 객체에서 캐싱을 통해 빠르게 처리할수 있다.
6. 프록시 객체에서 캐싱을 통해 자주 요청되는 데이터를 미리 저장하여 성능을 향상시킬 수 있다.

---

## 프록시 패턴의 장단점

#### 장점

1. **접근 제어**: 프록시 객체에서 권한 및 인증을 수행하여 실제 객체에 대해 접근 제어할 수 있다.
2. **성능 향상**: 프록시 객체에서 캐싱을 통해 자주 요청되는 데이터를 미리 저장하여 성능을 향상시킬 수 있다.
3. **로깅 및 모니터링**: 프록시 객체에서 메서드 호출 전후에 로깅을 추가하여 시스템 동작을 모니터링하고 디버깅할 수 있다.
4. **지연 초기화**: 실제 객체의 생성을 지연시켜 필요한 시점에만 객체를 생성함으로써 리소스 사용을 최적화할 수 있다.
5. **보안 강화**: 프록시 객체는 실제 객체를 보호하여 악의적인 접근으로부터 객체를 보호할 수 있다.
6. **원격 접근 지원**: 원격 프록시를 통해 다른 주소 공간에 있는 객체에 대한 접근을 제어하고 네트워크 통신을 캡슐화하여 실제 객체 정보를 안전하게 사용할 수 있게한다.

#### 단점

1. **복잡성 증가**: 클래스 수가 늘어나고 코드 구조가 복잡해질 수 있다.
2. **성능 오버헤드**: 프록시 객체에서 추가적인 호출 스택이 발생하여 성능 오버헤드가 생길 수 있다.
3. **구현의 어려움**: 일부 프록시 패턴의 구현이 복잡할 수 있다.
4. **의존성 증가**: 시스템의 의존성이 증가하여 변경 사항이 있을 때 영향을 받는 범위가 넓어질 수도 있다.
