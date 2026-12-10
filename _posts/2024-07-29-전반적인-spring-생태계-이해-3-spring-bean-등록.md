---
title: "전반적인 Spring 생태계 이해 (3) - Spring Bean 등록"
date: 2024-07-29 21:41:57 +0900
categories: ["Spring"]
tags: ["Dependency Injection", "Spring IoC Container", "compenentscan", "configuration", "spring bean"]
render_with_liquid: false
thumbnail: /assets/img/posts/59/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-3-Spring-Bean-%EB%93%B1%EB%A1%9D"
---

[전반적인 Spring 생태계 이해 (1) - 웹 애플리케이션 계층](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-1-%EC%9B%B9-%EC%95%A0%ED%94%8C%EB%A6%AC%EC%BC%80%EC%9D%B4%EC%85%98-%EA%B3%84%EC%B8%B5-%EA%B5%AC%ED%98%84)과 [전반적인 Spring 생태계 이해 (2) - 유닛 테스트(Unit Test)](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-2-%EC%9C%A0%EB%8B%9B-%ED%85%8C%EC%8A%A4%ED%8A%B8Unit-Test)에 이어서, 스프링 기반의 웹 애플리케이션에서 각 계층에 해당하는 객체를 생성하고 의존관계를 설정하는 스프링 빈(Spring Bean) 등록 방식에 대해서 작성한 글이다.

---

## Spring Bean 등록

스프링 기반의 애플리케이션 계층 구조에서 컨트롤러(Controoler)는 서비스(Service)에게 서비스를 제공받아 요청을 처리하고, 서비스는 리포지토리(Repository)로부터 데이터 처리를 통하여 비지니스 로직을 수행을 할수 있다. 그러므로 아래와 같은 객체의 의존 관계가 형성된다. 

![image1](/assets/img/posts/59/01.png)

위와 같이 각 계층 구조를 형성하도록, 각 계층의 객체를 생성하고 의존 관계를 설정해야한다. 이때, 생성된 각 객체를 'Spring Bean'이라 하고, 이것을 관리하는 Spring IoC(Inversion of Control) Container에 등록하는 방법에는 두가지가 존재한다. 컴포넌트 스캔 방식으로 자동 의존 관계를 설정하는 방식 이 있고, 자바 코드로 직접 스프링 빈을 등록하는 방법이 있다.

---

## 컴포넌트 스캔 방식으로 자동 의존 관계 설정

Spring 기반 애플리케이션에서 각 컴포넌트(Component)는 컨트롤러와 서비스 그리고 리포지토리로 구성되어 있다. 그리고 애플리케이션이 실행될때, 클래스에 @Component annotation이 붙어있으면, Spring은 Spring IoC 컨테이너에서 객체를 생성하고 관리한다. 이렇게 Spring IoC 컨테이너에서 관리되는 객체를 Spring Bean이 라고 한다.

Spring은 Spring IoC 컨테이너에 Spring Bean을 등록할 때, 기본으로 싱글톤(Singleton)으로 등록한다. 따라서 같은 스프링 빈이면 모두 같은 인스턴스다. 설정으로 싱글톤이 아니게 설정할 수 있지만, 특별한 경우를 제외하면 대부분 싱글톤을 사용한다.

**싱글톤으로 생성한 Spring Bean의 장점은 다음과 같다.**

1. 하나의 타입의 인스턴스만 생성하여 메모리가 절약된다.
2. 객체 생성에 드는 비용 감소한다.
3. 동일한 인의 데이터를 여러 컴포넌트에서 일관되게 접근과 수정이 가능하다.
4. 동일한 인스턴스의 상태를 공유하므로 동기화 문제를 감소시킨다.
5. 객체는 애플리케이션 컨텍스트가 생성될 때 초기화되고 컨텍스트가 종료될 때 소멸되는 명확한 라이프사이클을 관리할수 있다.

이처럼 스프링이 @Component annotation을 모두 스캔하여 스프링 빈을 하나씩 생성하는 방식을 'Component Scan'이라고 한다.

컨트롤러가 서비스에 대해 자동 의존 관계 설정하기 위하여 다음과 같이 코드를 작성할 수 있다.

```java
@Controller  
public class MemberController {  
    private final MemberService memberService;  

    @Autowired  
    public MemberController(MemberService memberService) {  
        this.memberService = memberService;  
    }  
}
```

위의 코드에서 @Controller annotation에는 @Component가 포함되어 있어서, 컨트롤러의 싱글톤 객체인 Spring Bean이 Spring IoC 컨테이너에 등록된다. 그리고 @Controller 은 스프링은 해당 클래스가 클라이언트로 부터 요청을 처리하는 컨트롤러(Controller)의 역할을 하도록 지정한다. 그리하여 톰켓(tomcat)으로부터 요청이 들어오면 스프링은 컨트롤러에게 먼저 요청을 처리할 권한을 줄수 있는 것이다.

생성자에 @Autowired를 사용하면 @Component가 붙여진 클래스의 객체 생성 시점에, 스프링이 생성자에 필요한 연관된 객체(Spring Bean)를 스프링 컨테이너(Spring IoC)에서 찾아서 넣어준다.

이렇게 객체 의존관계를 외부에서 넣어주는 것을 DI(Dependency Injection)이라 한다. 이전 테스트에서는 개발자가 직접 주입했고, 여기서는@Autowired에 의해 스프링이 주입해주었다. 이렇게 스프링이 자동으로 객체간의 연결될수 있도록 의존성을 주입하기 때문에 Autowired라고 한다. 참고로 클래스에 생성자가 1개만 있으면 @Autowired 는 생략할 수 있다.

나머지 컴포넌트인 서비스(Serivce)와 리포지터리(Repository)도 각 컴포넌트의 역할에 따라서 @Component가 포함된 @Service와 @Repository annotation을 붙이고 @Autowired을 사용하여 의존관계를 형성하면, 스프링의 컴포넌트들이 인스턴스화되고 자동으로 의존 관계가 설정된다.

```java
@Service  
public class MemberService {  

    private final MemberRepository memberRepository;  

    @Autowired  
    public MemberService(MemberRepository memberRepository) {  
        this.memberRepository = memberRepository;  
    }
    //...
}

@Repository  
public class MemoryMemberRepository implements MemberRepository {  
    //...
}
```

다만, 모든 클래스가 컴포넌트 스캔되는 것은 아니다. @SpringBootApplication annotation이 붙은 클래스의 static main 메서드가 Spring 애플리케이션의 실행 시작점이다. 그러므로 기본적으로 이 클래스가 저장된 패키지 하위에 저장된 클래스만 컴포넌트 스캔이 된다. 그러나 설정을 변경하면 해당 패키지 외에 저장된 클래스도 컴포넌트 스캔이 가능은 하지만 거의 쓰이지 않을 것이다.

아래의 예시에서는 com.hello_spring.hello_spring 패키지 하위의 클래스만 spring이 컴포넌트 스캔하여 spring bean으로 등록한다.

```java
package com.hello_spring.hello_spring;  

import org.springframework.boot.SpringApplication;  
import org.springframework.boot.autoconfigure.SpringBootApplication;  

@SpringBootApplication  
public class HelloSpringApplication {  

    public static void main(String[] args) {  
       SpringApplication.run(HelloSpringApplication.class, args);  
    }  

}
```

@SpringBootApplication annotation을 따라 들어가면, @ComponentScan이 포함되어 있는걸 확인할 수 있다. @SpringBootApplication가 붙은 클래스가 저장된 패키지 경로부터 하위 패키지로 트리 구조를 순회하며 @Component가 붙은 클래스(컴포넌트)를 스캔하는 것이다.

```java
@ComponentScan(  
    excludeFilters = {@Filter(  
    type = FilterType.CUSTOM,  
    classes = {TypeExcludeFilter.class}  
), @Filter(  
    type = FilterType.CUSTOM,  
    classes = {AutoConfigurationExcludeFilter.class}  
)}  
)  
public @interface SpringBootApplication {
    //...
}
```

---

## 자바 코드로 직접 스프링 빈 등록

위에서는 컴포넌트 스캔(@CompenentScan)하여 자동으로 빈에 등록하고 @Autowired를 통하여 자동으로 컴포넌트간의 의존관계도 설정하였다. 다른 방법으로는 자바 코드로 직접 스프링 빈에 등록하고 컴포넌트 간의 의존관계도 설정할 수도 있다.

이전에 작성했던, 회원 서비스와 회원 리포지토리의 @Service, @Repository, @Autowired annotation을 제거하고 진행 한다. 다만, Spring MVC 애플리케이션에서 Controller는 클라이언트의 요청을 처리하는 진입점 역할하기 때문에, 스프링이 관리해서 직접 스프링 빈에 등록하진 못한다. 따라서 Controller에는 @Controller를 붙이고 생성자에 @Autowired을 붙여 Service와의 의존관계는 설정해주어야한다.

그리고 스프링 빈을 직접 등록을 정확히 완료해야, @Autowired가 붙은 생성자에서 의존성이 주입이된다. Spring IoC 컨테이너에서 관리하는 스프링 빈만 의존성 주입할 수 있기 때문이다.

먼저, 스프링 빈을 정의하여 구성한다는 @Configuration을 붙여 클래스를 작성한다. Service 객체를 반환하는 메서드와 Repositry 객체를 반환하는 메서드를 구현한다. 그리고 각 메서드에 @Bean 붙이면 스프링 빈으로 등록될 수 있다. 각 메서드에서 반환하는 객체가 스프링 컨테이너 내에 스프링 빈이 등록된다.

```java
package com.hello_spring.hello_spring;  

import com.hello_spring.hello_spring.repository.MemberRepository;  
import com.hello_spring.hello_spring.repository.MemoryMemberRepository;  
import com.hello_spring.hello_spring.service.MemberService;  
import org.springframework.context.annotation.Bean;  
import org.springframework.context.annotation.Configuration;  

@Configuration  
public class SpringConfig {  
    @Bean  
    public MemberService memberService() {  
        return new MemberService(memberRepository());  
    }  

    @Bean  
    public MemberRepository memberRepository() {  
        return new MemoryMemberRepository();  
    }  
}
```

위의 코드는 다음 컨텍스트로 실행된다.

1. 스프링에서 @Configuration을 붙인 SpringConfig 클래스에서 빈 정의(@Bean)를한 메서드를 처리한다.
2. @Controller를 붙인 MemberController의 객체가 생성될때, 이 클래스의 @Autowired를 붙인 생성자 매개변수인 MemberService의 객체가 필요하여, SpringConfig 객체의 memberService 메서드가 호출된다.
3. 이전과 동일한 맥락으로 MemberService 객체가 생성될때도 memberRepository 메서드가 호출되어MemoryMemberRepository 빈이 생성되고 MemberService 생성자에서 주입된다. **그러나, 각 객체(빈)는 싱글톤으로 생성되므로 의존성을 주입할때마다 주입할 객체가 이미 저장되어 있는지 확인이 필요하다.**

스프링에서는 아래의 내용과 동일한 원리로 의존성을 주입할때마다 주입할 객체가 이미 저장되어 있는지 확인한다.

애플리케이션이 시작되는 시점(startup-time)에 스프링은 CGLIB(Compile-time Code Generation Library)을 사용하여, @Configuration 클래스를 상속하는 서브클래스를 생성한다. 그리고 @Bean 메서드가 호출될 때 실제로는 CGLIB에 의해 생성된 서브 클래스의 객체에서 해당 메서드를 호출하게 된다.

만일, 스프링에서 @Configuration을 붙인 빈 구성을 정의하는 클래스를 상속하고 기존의 메서드를 오버라이드해서 메서드를 한번 감싸준다면, 주입할 객체가 이미 저장되어 있는지 확인하는 로직을 덫붙일수 있다.

이러한 원리에 대한 개념적 예시로, 위의 SpringConfig 클래스를 서브 클래싱하였다.

```java
public class SpringConfigByCGLIB extends SpringConfig {  
    private MemberService memberServiceBean;  
    private MemberRepository memberRepositoryBean;  

    @Override  
    public MemberService memberService() {  
        if (memberServiceBean == null) {  
            memberServiceBean = super.memberService();  
        }  
        return memberServiceBean;  
    }  

    @Override  
    public MemberRepository memberRepository() {  
        if (memberRepositoryBean == null) {  
            memberRepositoryBean = super.memberRepository();  
        }  
        return memberRepositoryBean;  
    }  
}
```

위의 코드에서 빈 생성은 부모 클래스의 메서드 호출하여 수행하고, 빈이 등록되어있는지는 자식 클래스에서 수행하고 빈을 반환하도록 할 수 있다. 이로써, 싱글 톤으로 어떻게 빈이 생성 가능한지를 알 수 있었다.

이렇게 빈을 구성하는 기존의 객체에대가, 등록된 빈을 확인하는 추가적인 기능을 더해서 수행하는 대리 객체를 생성하여 사용하는 방식은 [Proxy Pattern](https://devjohnpark.tistory.com/entry/%ED%94%84%EB%A1%9D%EC%8B%9C-%ED%8C%A8%ED%84%B4-Factory-Pattern)의 일종이다.

---

## Spring Bean을 의존성 주입(DI)하는 3가지 방식

#### Field Injection

필드에다가 @Autowired를 붙여서 필드에 빈을 주입하여 자동 의존관계 설정할 수 있다.

```java
@Autowired private MemberService memberService;
```

필드 주입은 스프링 기반의 애플리케이션이 실행될때 의존성이 주입되고, 그 이후로는 다른 빈으로 변경할 수 없어서 유연하지 않다. 그래서 간단하게 테스트 코드에서는 쓰며, 테스트 코드는 객체를 대체할 이유가 없으므로 쓰는 것이다.

#### Setter Injection

setter 메서드에 @Autowired를 붙여서 인자로 들어온 빈을 주입하여 자동 의존관계를 설정할 수 있다.

```java
private MemberService memberService;  

@Autowired
public void setMemberService(MemberService memberService) {  
    this.memberService = memberService;
}
```

애플리케이션 로딩시점에만 의존성을 주입하고 이후 동적으로 다른 빈으로 변경하는 경우는 없다. 그런데 setter는 객체를 생성하기 위해 public 접근 지정자로 지정되어야하는 메서드이므로, 런타임에 무분별하게 호출될수 있는 메서드이기 때문에 다른 빈으로 변경될수 있어서 위험하다.

#### Constructor Injection

생성자 호출을 통하여 인자로 들어온 빈을 주입하여 자동 의존관계 설정할 수 있다.

```java
private final MemberService memberService;  

@Autowired  
public MemberController(MemberService memberService) {  
    this.memberService = memberService;  
}
```

클래스를 인스턴스화하는 과정은 new연산자로 객체가 생성 되면서 생성자가 호출되어 초기화된다. 즉, 생성자는 객체 생성 시점에 딱 한번만 호출될수있다. 따라서 런타임에 의존 관계인 빈을 변경하지못하여 안전하므로 가장 권장되는 방법이다.

---

## 컴포넌트 스캔 혹은 직접 스프링 빈 등록이 필요한 상황

**주로 정형화된 컨트롤러, 서비스, 리포지토리 같은 코드는 컴포넌트 스캔을 사용하고, 정형화 되지 않거나 상황에 따라 구현 클래스를 변경해야 하면 설정을 통해 직접 스프링 빈으로 등록한다.**

**스프링 빈을 직접 등록하였다면, 구현 클래스를 변경하지 않고 빈을 정의하는 구성 클래스(@Configuration 붙은 클래스)에서 대체할 클래스명으로만 변경해주면된다. 단, 대체될 빈을 참조하던 타입으로 대체할 객체를 참조할 수 있어야한다.**

다음 코드에서 MemberRepository 인터페이스 타입으로 빈을 참조하여서, 기존의 MemoryMemberRepository 와 동일하게 인터페이스를 구현하였지만 다른 클래스인 DBMemberRepository 으로 변경할 수 있다.

```java
@Configuration  
public class SpringConfig {  
    @Bean  
    public MemberService memberService() {  
        return new MemberService(memberRepository());  
    }  

    @Bean  
    public MemberRepository memberRepository() {  
        // return new MemoryMemberRepository();
        return new DBMemberRepository();   
    }  
}
```

---

**참고**

- 김영한 스프링 입문 - 코드로 배우는 스프링 부트, 웹 MVC, DB 접근 기술
- <https://docs.spring.io/spring-framework/reference/core/beans/java/configuration-annotation.html>
