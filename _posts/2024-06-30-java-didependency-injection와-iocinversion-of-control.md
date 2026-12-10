---
title: "[Java] DI(Dependency Injection)와 IoC(Inversion of Control)"
date: 2024-06-30 00:10:51 +0900
categories: ["Design Pattern"]
tags: ["DI(Dependency Injection)", "Factory Pattern", "dependency inversion", "dip(dependency inversion principle)", "ioc(inversion of control)"]
render_with_liquid: false
thumbnail: /assets/img/posts/40/thumb.png
description: "의존성 주입(Dependency Injection) 및 IoC, DIP, Factory 패턴을 설명하기 위해서, Oauth를 사용한 애플, 구글, 페이스북 로그인 구현시에 필요한 인증(Authentication)을 예시로 들것이다."
image: /assets/img/posts/40/thumb.png
---

의존성 주입(Dependency Injection) 및 IoC, DIP, Factory 패턴을 설명하기 위해서, Oauth를 사용한 애플, 구글, 페이스북 로그인 구현시에 필요한 인증(Authentication)을 예시로 들것이다.

---

## 객체의 내부에서 의존성 주입

예를들어, 애플 로그인을 구현한다고 가정한다면 로그인을 수행하는 클래스를 LoginService정의하고, 로그인을 수행하기 위해서 애플 유저 인증을 수행하는 클래스 AppleAuthenticator를 정의하였다.

```java
class LoginService {  
    private Applethenticator appleAuthenticator;

    public LoginService() {  
        // LoginService 클래스의 내부에서 AppleAuthenticator 클래스의 인스턴스 직접 생성
        this.appleAuthenticator = new AppleAuthenticator();  
    }  

    public void login(String username, String useremail) {  
        appleAuthenticator.appleAuthenticate(username, useremail);  
        // 나머지 로그인 로직  
    }  
}

public class AppleAuthenticator {    
    public void appleAuthenticate(String username, String useremail) {  
        // 애플 계정 인증 조회 로직  
        System.out.println("Authentificate Apple Account With " + username + " and " + useremail);  
    }  
}

class AuthTest {  
    public static void main(String[] args) {  
        LoginService loginService = new LoginService();  
        loginService.login("john park", "devjohnpark@gmail.com");  
    }  
}
```

로그인을 수행하기 위해서는 애플 유저 인증이 필요하기 때문에, LoginService는 AppleAuthenticator의 인증 메서드 authenficate(...)를 호출하여 인증을 수행하고 결과값을 전달받아 나머지 로그인 과정을 수행하도록 하였다.

위의 코드에서 가장 눈여겨 볼것은 LoginService 클래스 내에서 AppleAuthenticator의 객체를 생성한다. 이는 AppleAuthenticator의 생성자 매개변수가 변경될때마다 LoginService 코드를 변경해줘야 된다. 즉, AppleAuthenticator 객체의 생성 및 소멸에 대한 책임이 LoginService 클래스에 있는것이다.

그리고 LoginService 클래스 내에서 AppleAuthenticator 인스턴스의 appleAuthenticate(username, useremail) 메서드를 호출하므로, 해당 메서드의 이름이나 매개변수가 변경될 경우에도 LoginService 코드를 변경해줘야 된다.

이렇게 AppleAuthenticator의 생성자 선언부와 메서드 선언부의 변경에 따라 LoginService 클래스에서 변경이 필요하다.즉, LoginService 객체 내부에 AppleAuthenticator 객체를 생성하므로써, LoginService가 AppleAuthenticator에 의존하고 있다. 아래의 그림은 의존성의 방향이다. 

![객체의 내부에서 의존성 주입](/assets/img/posts/40/01.png)

그리고 필요한 객체를 클래스 내에 생성하면, 애플 인증 외의 구글 인증과 페이스북 인증 클래스의 객체를 모두 각각 생성해야한다. LoginService 클래스 내에서 타입이 정해졌으므로, 해당 클래스가 컴파일 되는 순간 객체의 타입이 정해지게 된다.

```java
class LoginService {  
    private Applethenticator appleAuthenticator;
    private Googlethenticator googleAuthenticator;
    private Facebookthenticator facebookAuthenticator;

    public LoginService() {  
        this.appleAuthenticator = new AppleAuthenticator();  
        this.googleAuthenticator = new GoogleAuthenticator();  
        this.facebookAuthenticator = new FacebookAuthenticator();  
    }  
}
```

이전의 객체 생성 방식이 동일하므로, LoginService가 AppleAuthenticator, GoogleAuthenticator, FacebookAuthenticator에 의존하고 있다. 

![객체의 내부에서 의존성 주입](/assets/img/posts/40/02.png)

---

## 객체의 외부에서 의존성 주입

이를 해결하고자, LoginService 클래스 외부에서 AppleAuthenticator 객체를 생성하고 전달받게 하였다.

```java
class LoginService {  
    private Applethenticator appleAuthenticator;

    public LoginService(Applethenticator appleAuthenticator) {  
        // LoginService 클래스의 외부에서 AppleAuthenticator 클래스의 인스턴스 직접 생성
        this.appleAuthenticator = appleAuthenticator;  
    }  

    public void login(String username, String useremail) {  
        appleAuthenticator.appleAuthenticate(username, useremail);  
        // 나머지 로그인 로직  
    }  
}

public class AppleAuthenticator {  
    public void appleAuthenticate(String username, String useremail) {  
        // 애플 계정 인증 조회 로직  
        System.out.println("Authentificate Apple Account With " + username + " and " + useremail);  
    }  
}

class AuthTest {  
    public static void main(String[] args) {  
        AppleAuthenticator appleAuthenticator = new AppleAuthenticator();
        LoginService loginService = new LoginService(appleAuthenticato r);  
        loginService.login("john park", "devjohnpark@gmail.com");  
    }  
}
```

**이 효과로 AppleAuthenticator의 생성자 매개변수가 변경되어도 LoginService 코드를 변경하지 않아도 된다. 게다가 의존하는 객체를 런타임에 결정할 수 있다. AuthTest 클래스의 메서드 실행시에 AppleAuthenticator의 객체를 런타임에 생성하여 LoginService 객체에 주입하기 때문이다. 이렇게 객체 간의 의존성을 외부에서 주입하는 디자인 패턴을 DI(Dependency Injection)이라고 한다.**

**이때, 이전에는 LoginService 내에서 Applethenticator 객체를 생성하여 Applethenticator의 의존성 제어권이 LoginService 에게 있었지만, 외부에서 Applethenticator 객체를 생성하여 의존성 제어권이 외부로 넘어갔기 때문에 IoC(Inversion of Control)이라고 한다.**

**DI와 IoC를 헷갈리곤 하는데, DI는 IoC를 구현하는 여러 방식중에서 하나의 디자인 패턴이다.**

**IoC을 적용하면, 여러 타입의 객체를 하나의 타입으로 주입 받을 수 있다. 즉, 런타임에 여러 타입의 객체중에서 필요한 객체를 다른 객체가 할당 받을수 있다.**

이 글의 예제에서는 애플 인증 외의 구글 인증과 페이스북 인증 클래스는 모두 동일한 역할의 클래스이므로 **추상 클래스**나 **인터페이스**의 타입으로 묶어주어 객체를 주입받을 수 있다. **클래스들의 공통된 상태(멤버 변수)와 동작(메서드 구현부)을 물려받을것이 아니라면 추상 클래스 보단 인터페이스로 구현하는 것이 더 좋다.**

추상 클래스를 사용한 클래스간의 상속관계는 하위 클래스는 상위 클래스의 멤버를 모두 상속받기 때문에 인터페이스를 사용했을때 보다 의존성이 더 높다. 상위 클래스의 멤버 변수가 변경되면 하위 클래스의 상태가 변경되고, 상위 클래스의 메서드가 변경되면 하위 클래스의 동작이 예기치 않게 변경될 수 있기 때문이다.

반면에, 인터페이스는 오직 추상 메서드와 상수만을 멤버로 가질 수 있수 있기 때문에, 인터페이스를 사용하면 추상 클래스를 사용한것보다 의존성이 더 낮아진다. 그리하여 추상 클래스보다 인터페이스를 사용하는 것이 더 유연하고 결합도를 낮추는 데 도움이 된다.

---

## 추상화된 매개체로 의존성 역전

그리하여 여러 타입의 인증 클래스를 하나의 타입으로 받기 위해서 인터페이스 IAuthenticator를 정의하였고, 각 인증 클래스 AppleAuthenticator, FacebookAuthticator, GoogleAuthenticator에서 IAuthenticator를 구현(implements)해주었다.

```java
interface IAuthenticator {  
    void authenticate(String username, String useremail);  
}

class LoginService {  
    private IAuthenticator authenticator;

    public LoginService(IAuthenticator authenticator) {  
        // LoginService 클래스 외부에서 AppleAuthenticator 객체 주입
        this.authenticator = authenticator;  
    }  

    public void login(String username, String useremail) {  
        authenticator.authenticate(username, useremail);  
        // 나머지 로그인 로직  
    }  
}

public class AppleAuthenticator implements IAuthenticator {  
    @Override  
    public void authenticate(String username, String useremail) {  
        appleAuthenticate(username, useremail);  
    }  

    private void appleAuthenticate(String username, String useremail) {  
        // 애플 계정 인증 조회 로직  
        System.out.println("Authentificate Apple Account With " + username + " and " + useremail);  
    }  
}

class FacebookAuthticator implements IAuthenticator {  
    @Override  
    public void authenticate(String username, String useremail) {  
        facebookAuthenticate(username, useremail);  
    }  

    private void facebookAuthenticate(String username, String useremail) {  
        // 페이스북 계정 인증 조회 로직  
        System.out.println("Authentificate Facebook Account With " + username + " and " + useremail);  
    }  
}

class GoogleAuthenticator implements IAuthenticator {  
    @Override  
    public void authenticate(String username, String useremail) {  
        googleAuthenticate(username, useremail);  
    }  

    private void googleAuthenticate(String username, String useremail) {  
        // 구글 계정 인증 조회 로직  
        System.out.println("Authentificate Google Account With " + username + " and " + useremail);  
    }  
}

class AuthTest {  
    public static void main(String[] args) {  
        IAuthenticator authenticator = new AppleAuthenticator();  
        LoginService loginService = new LoginService(authenticator);  
        loginService.login("john park", "devjohnpark@gmail.com");
    }  
}
```

이로써, LoginService 클래스에서 IAuthenticator 인터페이스 타입의 참조변수로 여러 인증 클래스의 객체를 참조할 수 있게되었다. 그리고 **LoginService 클래스에서 인증 클래스의 메서드를 호출하는 것이 아니라 인터페이스의 메서드를 호출하게 되었다. 따라서 인증 클래스들의 메서드 선언부가 변경되어도 LoginService 클래스에서는 변경할것이 없다.**

이 코드 구조는 IAuthenticator 인터페이스의 메서드 선언부가 변경되면, LoginService 클래스에서 인터페이스 메서드를 호출하는 코드를 변경해야하고 인증 클래스에서 오버라이딩하는 인터페이스의 메서드의 선언부를 변경해야한다. **단, 한 클래스에서 변경이 생겨도 다른 클래스에서 변경이 생기지 않는다.**

결국, 두 클래스 사이에서 IAuthenticator 인터페이스가 존재하며, 각 클래스가 인터페이스를 의존하는 상태가 된다. 

![추상화된 매개체로 의존성 역전](/assets/img/posts/40/03.png)

**기존에는 LoginService 클래스가 여러 인증 클래스들을 의존하였지만, 인증 클래스들이 IAuthenticator 인터페이스를 의존하도록 바뀌어 의존성의 방향이 반전되었다. 그래서 이러한 방식을 Dependency Inversion이라 부른다. **

**하나의 인터페이스 타입의 참조 변수에 객체를 외부에서 할당했기 때문에, 인증 클래스들에게 서비스를 제공받는 LoginService 클래스는 인터페이스 참조변수를 통해 인증 클래스들의 이름도 몰라도 되고 구현된 클래스가 존재하지 않아도 문제가 없다.**

**그리고 기존의 인증 클래스를 IAuthenticator 인터페이스를 구현한 다른 클래스로 대체하거나 추가 혹은 삭제가되어도 문제가 되지않는다. 그리고 인터페이스를 구현한 클래스의 내부 구현이 변경 되어도 다른 클래스에게 영향을 미치지 않는다. 이렇게 클래스간의 결합도를 많이 낮춰서 유연한 구조로 만들어 유지보수가 수월해진다.**

**Dependency Inversion 개념을 모듈단위의 객체 지향 설계 원칙으로 구체화한 것을 DIP(Dependency Inversion Principle)라고 한다. 그리고 일반적으로 DI 패턴은 DIP를 적용한다는 것을 뜻한다.**

**예를 들어, 위의 예제의 클래스를 모듈로 가정한다면, DIP는 추상화된 매개체(인터페이스나 추상 클래스)를 통하여, 상위 개념의 모듈(LoginService)가 하위 개념의 모듈(AppleAuthenticator, FacebookAuthticator, GoogleAuthenticato)에 의존하지 않도록 설계하는 객체 지향 원칙이다.**

**이는 기존의 하위 모듈 구현을 변경하거나 새로운 하위 모듈을 추가나 삭제를 하여도, 다른 모듈을 변경하지 않아도된다. 이렇게 모듈간의 결합도를 많이 낮춘 유연한 구조로 유지보수에 굉장한 효과를 발휘한다.**

---

## 팩토리 패턴 (Factory Pattern)

**이전에는 인증 클래스의 종류를 클래스명을 직접 지정하여 객체를 생성했기 때문에 클래스에 대한 의존성이 있었다. 사용하던 인증 클래스가 다른 클래스로 대체가 필요할 경우에, 대체할 클래스명으로 코드 변경이 필요하기 때문이다.**

그리하여 이전 코드에서 객체 생성 공장(factory) 역할을 수행하는 AuthenticatorFactory 클래스를 구현하여 해결할 수 있다.

```java
enum AuthenticatorType { Apple, Google, Facebook }

class AuthenticatorFactory {  
    private static IAuthenticator authenticator;  

    public static IAuthenticator getAuthenticator(AuthenticatorType authenticatorType) {  
       switch (authenticatorType) {  
           case Apple:  
               authenticator =  new AppleIAuthenticator();  
               break;  
           case Google:  
               authenticator =  new GoogleIAuthenticator();  
               break;  
           case Facebook:  
               authenticator = new FacebookIAuthenticator();  
               break;  
           default:  
               throw new IllegalArgumentException("Unknown IAuthenticator type: " + authenticatorType);  
       }  
       return authenticator;  
    }
}

class AuthTest {  
    public static void main(String[] args) {  
        LoginService loginService = new LoginService(AuthenticatorFactory.getAuthenticator(AuthenticatorType.Apple));  
        loginService.login("john park", "devjohnpark@gmail.com");    
    }  
}
```

AuthenticatorFactory는 팩토리 클래스이며 의존성을 주입할 객체의 생성을 관리하며, static 메서드를 통해 팩토리 클래스의 인스턴스를 생성하지 않고 즉각 객체를 제공한다. **팩토리 클래스는 객체 생성에 대한 책임만 갖고있기 때문에 인스턴스화가 필요없기 때문이다.**

사용자가 여러 구글, 애플, 페이스북 인증 중에서 하나만 선택하여 인증하면 되므로, static 변수 authenticator에 Authenticator 객체를 저장해서 하나의 인스턴스만 다른 클래스에 제공하도록히였다.

**팩토리 클래스 AuthenticatorFactory에서 의존성을 주입할 객체의 생성을 관리하고 생성할 객체를 enum 타입이나 문자열로 맵핑시켜서 클래스명에 의존되지 않게 할 수 있다.**

기존의 AppleAuthenticator 클래스가 개선되어 새로운 클래스로 변경할 경우, 다른 클래스의 코드 변경없이 AuthenticatorFactory 클래스에서만 변경할 클래스(AppleAuthenticatorV2)의 객체로 대체하여 할당해주면된다.

```java
class AuthenticatorFactory {  
    private static IAuthenticator authenticator; 

    public static IAuthenticator getAuthenticator(AuthenticatorType authenticatorType) {  
       switch (authenticatorType) {  
           case Apple:  
               authenticator =  new AppleIAuthenticatorV2();  
               break;  
           case Google:  
               authenticator =  new GoogleIAuthenticator();  
               break;  
           case Facebook:  
               authenticator = new FacebookIAuthenticator();  
               break;  
           default:  
               throw new IllegalArgumentException("Unknown IAuthenticator type: " + authenticatorType);  
       }  
       return authenticator;  
    }  
}
```

그리고 새로운 Oauth를 도입하기위해 카카오 인증 클래스(KakaoAuthticator)를 추가한다면, AuthenticatorFactory에 추가할 클래스에 대한 코드만 작성하면된다.

```java
enum AuthenticatorType { Apple, Google, Facebook, Kakao }

class AuthenticatorFactory {  
    private static IAuthenticator authenticator; 

    public static IAuthenticator getAuthenticator(AuthenticatorType authenticatorType) {  
       switch (authenticatorType) {  
           case Apple:  
               authenticator =  new AppleIAuthenticatorV2();  
               break;  
           case Google:  
               authenticator =  new GoogleIAuthenticator();  
               break;  
           case Facebook:  
               authenticator = new FacebookIAuthenticator();  
               break;  
          . case Kakao:
                authenticator = new KakaoAuthticator();
               break;
           default:  
               throw new IllegalArgumentException("Unknown IAuthenticator type: " + authenticatorType);  
       }  
       return authenticator;  
    }  
}
```

**따라서 의존성을 주입할 객체를 추가 혹은 삭제나 다른 객체로 변경한다면, 다른 클래스에서 코드 수정 없이 팩토리 클래스에서만 코드 수정을 하면된다.**

**팩토리 패턴은 객체의 인터페이스의 참조변수에 팩토리 클래스에서 의존성을 주입할 객체를 제공하여, 객체를 제공받는 클래스에서는 필요한 객체 생성 방법에 대해 알 필요가 없고 단순하게 메서드를 통해 필요한 객체를 요청만 하면 된다.**

**이러한 방식은 의존성을 주입할 객체가 추가 혹은 삭제되거나 다른 객체로 대체될 경우에도 다른 클래스에는 영향을 받지 않는다. 이는 프로그램의 변경에 따른 수정할 부분이 많이 줄어들어 유지보수가 용이해진다. 또한 객체 생성에 대한 책임을 팩토리 클래스에 위임함으로써 코드의 재사용성도 높일 수 있다.**

---

## DI의 장점과 단점

#### 장점

- 외부에서 모듈(객체)를 생성하고 주입하기 때문에 모듈을 쉽게 교체할수 있고, **모듈 내의 변경 사항에 따른 영향이 적어진다.**
- 위와 같은 원리로 **유닛 테스트**와 **DB 마이그레이션**에 용의하다.

#### 단점

- **모듈이 추가되어 복잡성이 증가한다.** 이에 따라 객체 생성과 관리 비용이 증가하여 컴퓨팅 성능에 영향을 미칠수 있다. 또한 구현 복잡도도 증가하여 개발 시간이 늘어날 수 잇다.
- 의존성 주입은 **런타임**에 일어나기 때문에 컴파일 할때 의존성 주입에 대한 버그를 잡기 어려울수 있다.
