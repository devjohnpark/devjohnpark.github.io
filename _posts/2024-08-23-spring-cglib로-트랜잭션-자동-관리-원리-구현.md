---
title: "[Spring] CGLIB로 트랜잭션 자동 관리 원리 구현"
date: 2024-08-23 22:32:16 +0900
categories: ["Spring"]
tags: ["EntityManager", "Java Reflection", "annotation", "dynamic proxy", "jpa", "proxy pattern", "spring", "transaction"]
render_with_liquid: false
thumbnail: /assets/img/posts/70/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/Spring-CGLIB%EB%A1%9C-%ED%8A%B8%EB%9E%9C%EC%9E%AD%EC%85%98-%EC%9E%90%EB%8F%99-%EA%B4%80%EB%A6%AC-%EC%9B%90%EB%A6%AC-%EA%B5%AC%ED%98%84"
---

[JDK Dynamic Proxy로 EntityManager 생명주기 자동 관리 원리 구현](https://devjohnpark.tistory.com/entry/JPA-JDK-Dynamic-Proxy%EB%A1%9C-EntityManager-%EC%83%9D%EB%AA%85%EC%A3%BC%EA%B8%B0-%EC%9E%90%EB%8F%99-%EA%B4%80%EB%A6%AC-%EC%9B%90%EB%A6%AC-%EA%B5%AC%ED%98%84)에서 프록시 객체를 통해 EntityManager 인터페이스의 메서드가 호출될때마다, 런타임에 EntityManager 구현체를 지연 생성 후 메서드 호출이 가능하도록 구현하였다.

이어서 트랜잭션 스코프를 나타내는 @Transactional 애노테이션을 붙인 메서드 내에서 EntityManager 구현체의 생명주기가 관리될수 있도록 구현할것이다.

트랜잭션이 시작될 때 프록시 객체가 실제 EntityManager 구현체를 생성 후 트랜잭션을 마칠때 EntityManager 구현체를 닫히도록 로직을 작성하고, 트랜잭션 스코프 내에서 자동으로 트랜잭션이 처리되도록 구현하려고 한다.

이를 통해, Spring과 JPA가 통합된 애플리케이션에서 복잡한 트랜잭션 관리와 EntityManager 구현체의 생명주기 관리를 코드에 직접적으로 구현할 필요 없이, 간결하게 데이터베이스 작업이 수행되는 원리를 재현하여 이해할 수 있다.

---

## 트랜잭션 스코프 설정

#### Annotation

Annotation을 정의할 때 @interface 키워드를 사용하므로써 기본적으로 인터페이스이며, 자바의 특수한 형태의 인터페이스 형태이다. 일반 인터페이스와 마찬가지로, 애노테이션은 메서드의 기본 구현을 제공하지 않는다.

```java
public @interface MyAnnotation {
    String value();
}
```

애노테이션은 java.lang.annotation.Annotation 인터페이스를 확장을 한다. 이 확장은 컴파일 타임에 애노테이션을 메타데이터로 인식할 수 있도록 한다. 이는 메서드, 클래스 등에 추가적인 정보를 제공하기 위해서 사용되며 그 자체로 어떤 동작을 수행하지 않는다.

위의 MyAnnotation 애노테이션은 자바 컴파일러(javac)에 의해 아래의 코드와 같이 확장된다.

```java
public interface MyAnnotation extends java.lang.annotation.Annotation {
    String value();
}
```

다음 코드에서 처럼 애노테이션을 지정하면 메서드나 클래스의 메타데이터에 추가된다.

```java
@Controller  
public class HelloController {
    @GetMapping("hello")  
    public String hello(Model model) {   
        model.addAttribute("data", "Hello!"); 
        return "hello";  
    }
}
```

@Retention(RetentionPolicy.RUNTIME)을 붙이면, 애노테이션은 자바의 리플렉션을 통해 런타임에 접근하여 그 정보를 활용할 수 있다.

```java
import java.lang.annotation.Retention;  
import java.lang.annotation.RetentionPolicy;  

// 런타임에 접근할 수 있도록 설정    
@Retention(RetentionPolicy.RUNTIME)  
@interface MyAnnotation {  
    String value();  
}  

@MyAnnotation("example")  
class MyClass {  
    // 클래스 또는 메서드에 애노테이션 적용  
}  

public class AnnotationTest {  
    public static void main(String[] args) {  
        try {  
            // MyClass의 Class 객체 가져오기  
            Class<MyClass> clazz = MyClass.class;  

            // Annotation 타입 출력
            Annotation[] annotations = clazz.getAnnotations();  
            for (Annotation a : annotations) {  
                System.out.println(a.annotationType());  
            }

            // 클래스에 선언된 애노테이션 가져오기  
            MyAnnotation annotation = clazz.getAnnotation(MyAnnotation.class);  

            // 애노테이션이 적용되어 있는지 확인  
            if (annotation != null) {  
                // value 값 출력  
                System.out.println("Annotation value: " + annotation.value());  
            } else {  
                System.out.println("MyAnnotation is not present.");  
            }  
        } catch (Exception e) {  
            e.printStackTrace();  
        }  
    }  
}
```

위의 코드에서 MyAnnotation 애노테이션에 @Retention(RetentionPolicy.RUNTIME)을 붙이지 않고 main 메서드를 실행시키면, 런타임시에 MyClass.class 클래스의 애노테이션을 읽을 수 없어서 "MyAnnotation is not present."이 출력된다.

반면, @Retention(RetentionPolicy.RUNTIME)을 붙이면 아래처럼 애노테이션을 읽을 수 있게되어서 타입입과 value() 메서드 반환값이 출력된다.

```java
interface annotation.MyAnnotation
Annotation value: example
```

즉, 이러한 런타임에 읽을수 있는 애노테이션은 리플렉션을 통해 런타임에 접근하여 그 정보를 활용할 수 있다. Java의 reflection을 사용하여 동적으로 생성하는 프록시 객체는 InvocationHandler 인스턴스를 참조한다. 이 인스턴스의 inovke 메서드에서 애노테이션을 런타임에 읽을 수 있는 것이다.

#### @Transactional Annotation 구현

@Transactional을 클래스와 메서드에 적용할 수 있도록 구현하였다.

```java
import java.lang.annotation.ElementType;  
import java.lang.annotation.Retention;  
import java.lang.annotation.RetentionPolicy;  
import java.lang.annotation.Target;  

@Retention(RetentionPolicy.RUNTIME)  
@Target({ElementType.METHOD, ElementType.TYPE})  
public @interface Transactional {  
}
```

- @Retention(RetentionPolicy.RUNTIME): 애노테이션이 런타임 동안 유지되도록 하며, 리플렉션을 통해 애노테이션 정보를 조회할 수 있도록 설정 (리플렉션을 사용하면 런타임에 클래스, 메서드, 필드, 그리고 애노테이션과 같은 메타데이터에 접근 가능)
- @Target(ElementType.METHOD): 애노테이션을 특정 메서드에 타겟할 수 있도록 설정
- @Target(ElementType.TYPE): 애노테이션을 특정 클래스, 인터페이스 또는 열거형에 타겟 할수 있도록 설정

#### @Transactional 붙이기

하나의 비지니스 로직으로 묶은 메서드에서 DB 접근이 수행된다면, 트랜잭션 스코프로 설정이 필요하다. 그리하여 비지니스 로직을 수행하는 Service 클래스의 DB 접근이 필요한 메서드에 @Transactional를 붙인다.

```java
class MemberService {  

    private final MemberRepository memberRepository;  

    public MemberService(MemberRepository memberRepository) {  
        this.memberRepository = memberRepository;  
    }  

    // 해당 메서드는 DB 접근을 수행한다.
    @Transactional  
    public Long join(Member member) {  
        validateDuplicatedMember(member);  
        memberRepository.save(member);  
        return member.getId();  
    }  

    private void validateDuplicatedMember(Member member) {  
        memberRepository.findByName(member.getName());  
    }  

}
```

---

## CGLIB을 사용한 프록시 패턴 개념

#### 클래스 기반의 CGLIB

위의 트랜잭션 스코프인 Service 클래스의 메서드를 감싸기 위해서 프록시 패턴을 써야한다. 하지만 스프링에서는 MemberService의 구현을 미리 알지 못하므로 동적으로 프록시 객체를 생성해야한다.

따라서 Dynamic Proxy를 써야하는데, Service 클래스에는 구현하는 인터페이스 없으므로 JDK Dynamic Proxy를 쓸수 없다. 그래서 클래스를 대상으로 프록시 객체를 생성하는 CGLIB을 사용하였다.

이를 통해, 트랜잭션 스코프인 Service 객체의 메서드의 정보를 파악해서, 복잡한 트랜잭션 관리(시작, 커밋, 롤백, 리소스 해제)와 함께 실제 객체의 메서드를 호출 할 수 있다. 그리고 이 트랜잭션 스코프 내에서 EntityManager 구현체의 생명주기를 관리하도록 구현할수 있다.

실제로 스프링에서도 CGLIB를 사용하여 @Transactional 붙은 클래스를 프록시 객체로 생성하여 의존성을 주입한다. Spring Boot 애플리케이션의 다음 코드를 통해 MemberController 객체에 MemberService 객체를 주입하게 된다.

```java
@Controller  
public class MemberController {  
    private final MemberService memberService;  

    @Autowired  
    public MemberController(MemberService memberService) {  
        this.memberService = memberService;  
        System.out.println(memberService.getClass().getSimpleName());  
    }
```

MemberController 클래스의 생성자로부터 주입된 MemberService 객체의 타입을 출력해보면, MemberService$$SpringCGLIB$$0을 출력되는 것을 확인할 수 있다. 이는 CGLIB을 사용하여 동적으로 생성된 프록시 객체이다.

![image1](/assets/img/posts/70/01.png)

#### CGLIB를 사용한 프록시 패턴

CGLIB 라이브러리는 ASM 라이브러리를 통해 지정된 클래스를 서브 클래싱해서 프록시 객체(Proxy)를 생성한다. 다음 코드는 프록시 객체를 생성하는 Enhancer 클래스이며, asm 패키지를 쓰는 것을 알수 있다.

```java
import net.sf.cglib.asm.;  
import net.sf.cglib.asm..Type;  
import net.sf.cglib.core.AbstractClassGenerator;  
//...

public class Enhancer extends AbstractClassGenerator {  
    private static final CallbackFilter ALL_ZERO = new CallbackFilter() {  
        public int accept(Method method) {  
            return 0;  
        }  
    };  
    // ...  

    public Enhancer() {  
        super(SOURCE);  
    }  

    public void setSuperclass(Class superclass) {  
        if (superclass != null && superclass.isInterface()) {  
            this.setInterfaces(new Class[]{superclass});  
        } else if (superclass != null && superclass.equals(Object.class)) {  
            this.superclass = null;  
        } else {  
            this.superclass = superclass;  
        }  

    }
    // ...
}
```

이로써, 서브 클래싱된 프록시 객체는 부모 클래스의 타입으로 참조할수 있게된다. 이 프록시 객체는 클라이언트(Client)로부터의 실제 객체(Real Subject Action)의 접근을 대신해서 실제 객체의 메서드 호출 전후(Pre-Action/Pos-Action)로 로직을 수행할수 있다. 

![image2](/assets/img/posts/70/02.png)

**프록시 객체를 통해, 실제 객체의 DB 접근 메서드 호출 전에 트랜잭션을 시작하고, 실제 객체의 DB 접근 메서드 실행 이후에 트랜잭션을 커밋할 수 있다. 이를 통해, 트랜잭션 스코프 설정과 트랜잭션 처리(시작, 커밋, 롤백)가 자동으로 가능해진다.**

**이러한 프록시 패턴은 실제 객체의 접근을 대신하여, 실제 객체의 기능에다가 공통적인 기능을 추가하기 위한 디자인 패턴이다. 그래서 @Transactional 애노테이션이 붙은 모든 메서드에 동일하게 트랜잭션 스코프 설정과 트랜잭션 처리를 자동으로 수행하도록 할 수 잇다.**

#### Reflection

JDK Dynamic Proxy와 마찬가지로 CGLIB를 사용한 프록시 패턴에도 java의 reflection을 사용해야한다. 런타임에 프록시 객체로 메서드를 호출 하면 메서드의 메타데이터를 통해 실제 객체의 메서드를 호출해야하기 때문이다. 

![image3](/assets/img/posts/70/03.png)

#### MethodInterceptor

CGLIB을 통해 생성한 프록시 객체에서 실제 객체의 메서드 호출을 런타임에 결정하기 위해, 프록시 객체는 MethodInterceptor 인터페이스를 구현한 객체가 필요하다. 그러므로 프록시 객체를 생성할때, MethodInterceptor 구현체를 주입해주어야한다. 

![image4](/assets/img/posts/70/04.png)

MethodInterceptor 구현체에서 넘겨받은 Method 객체로, java의 reflection을 통해 실제 객체의 메서드를 호출할수 있다. 이 객체에는 메서드에 대한 메타데이터가 저장되어 있기 때문이다.

---

## CGLIB을 사용한 트랜잭션 자동 관리 구현

#### CGLIB 라이브러리 가져오기

아래의 링크에서 CGLIB 라이브러리를 다운받는다. 간단하게 쓸것이기 때문에 intellj에 JAR 파일을 의존성을 추가하도록 한다. <https://github.com/cglib/cglib/releases/tag/RELEASE_3_3_0>

[Release cglib 3.3.0 · cglib/cglib

emits code compatible with java 1.8, so we can call static interface methods.

github.com](https://github.com/cglib/cglib/releases/tag/RELEASE_3_3_0)

다음 예외는 CGLIB으로 프록시 객체를 생성하는 Enhancer 클래스를 인스턴스화 할때 발생하였다.

```java
Exception in thread "main" java.lang.ExceptionInInitializerError at proxy.dynamicproxy.gglib.test.Test.main(Test.java:50) Caused by: net.sf.cglib.core.CodeGenerationException: java.lang.reflect.InaccessibleObjectException-->Unable to make protected final java.lang.Class java.lang.ClassLoader.defineClass(java.lang.String,byte[],int,int,java.security.ProtectionDomain) throws java.lang.ClassFormatError accessible: module java.base does not "opens java.lang" to unnamed module @61832929
```

이 오류는 Java 9 이상에서 도입된 모듈 시스템에 의해 발생한 문제이다. CGLIB가 Java의 ClassLoader 클래스의 defineClass 메서드에 접근하려고 시도했지만, 이 메서드가 접근 불가능하다는 것을 나타낸다.

구체적으로, Java의 모듈 시스템은 특정 패키지나 클래스에 대한 리플렉션 접근을 기본적으로 제한하며, CGLIB와 같은 라이브러리가 제한된 메서드에 접근하려고 할 때 InaccessibleObjectException이 발생할 수 있다.

특정 경로에서 리플렉션 접근을 기본적으로 제한을 풀어주도록 해야한다. 따라서 아래의 JVM 옵션을 추가한다.

```
--add-opens java.base/java.lang=ALL-UNNAMED
```

이 옵션은 java.lang 패키지를 모든 이름 없는 외부 모듈에 대해 열어주겠다는 뜻이다. CGLIB을 사용하는 클래스에서 위의 JVM 옵션을 추가한다. 

![image5](/assets/img/posts/70/05.png)

IntelliJ 상단바 -> Run -> Edit Configurations -> Modify options -> Add VM options -> 위의 JVM 옵션을 추가한다.

#### MethodInterceptor 구현체

그래서 다음과 같이 TransactionalMethodInterceptor코드를 작성하였다.

```java
package proxy.dynamicproxy.gglib.transactional;  

import net.sf.cglib.proxy.MethodInterceptor;  
import net.sf.cglib.proxy.MethodProxy;  

import java.lang.reflect.InvocationTargetException;  
import java.lang.reflect.Method;  

public class TransactionalMethodInterceptor implements MethodInterceptor {  

    private final Object target;  
    private final JpaTransactionManager transactionManager;  

    public TransactionalMethodInterceptor(JpaTransactionManager transactionManager, Object target) {  
        this.target = target;  
        this.transactionManager = transactionManager;  
    }  

    @Override  
    public Object intercept(Object o, Method method, Object[] objects, MethodProxy methodProxy) throws Throwable {  
        Object result = null;  
        if (method.isAnnotationPresent(Transactional.class) || target.getClass().isAnnotationPresent(Transactional.class)) {  
            preAction();  
            result = interAction(method, objects);  
            postAction();  
        } else {  
            result = method.invoke(target, objects);  
        }  
        return result;  
    }  

    private void preAction() throws Throwable {  
        System.out.println("==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 전 작업 수행==========");  
        transactionManager.beginTransaction();  
    }  

    public void postAction() {  
        System.out.println("==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 후 작업 수행==========");  
        transactionManager.commitTransaction();  
    }  

    public Object interAction(Method method, Object[] args) {  
        System.out.println("==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 작업 수행==========");  
        Object result = null;  
        try {  
            result = method.invoke(target, args);  // 실제 객체의 메서드 호출  
        } catch (IllegalAccessException | InvocationTargetException e) {  
            throw new RuntimeException(e);  
        }  
        return result;  
    }  

}
```

위의 코드에서 MethodInterceptor의 intercept 메서드가 실제 객체(Service 객체)의 메서드 호출을 가로채는 메서드이다. 프록시 객체의 메서드가 호출되면, 호출된 메서드의 메타데이터인 Method 객체가 intercept 메서드의 인자로 전달된다.

실제 객체를 대신하는 프록시 객체의 @Transactional을 붙인 메서드를 유무를 확인하기 위해서, Method 객체의 isAnnotationPresent 메서드로 판별할 수 있다.

이로써, 트랜잭션 애노테이션이 있는 메서드라면, if 문 내의 코드가 트랜잭션 스코프로 지정되고 여기서 트랜잭션을 관리하면 된다. 트랜잭션 애노테이션이 없으면, 그대로 실제 객체의 메서드만 호출하도록 하였다.

이렇게 프록시 패턴을 통해 트랜잭션 스코프 내에서 트랜잭션을 시작하고, 실제 객체의 메서드 호출 후, 실행이 끝나면 커밋을 수행할 수 있다.

위의 코드에서 JpaTransactionManager 객체는 내부적으로 EntityManager 구현체의 트랜잭션(EntityTransaction 구현체)을 관리하도록 구현하였다.

```java
// EntityManager에 대한 Transaction 관리 수행 
public class JpaTransactionManager {  

    private final EntityManagerFactory entityManagerFactory;  
    private EntityManager proxyEntityManager; // EntityManager 프록시 객체  
    private EntityTransaction transaction;  
    private boolean isAutoRollback = true;  

    public JpaTransactionManager(EntityManagerFactory entityManagerFactory) {  
        this.entityManagerFactory = entityManagerFactory;  
    }  

    public EntityManager initProxyEntityManager() {  
        return proxyEntityManager = JdkDynamicProxyFactory.createProxy(EntityManager.class, new EntityManagerHandler(entityManagerFactory));  
    }  

    public void beginTransaction() {  
        transaction = proxyEntityManager.getTransaction();  
        transaction.begin();  
    }  

    public void commitTransaction() {  
        if (transaction.isActive()) {  
            try {  
                transaction.commit();  
            } catch (RuntimeException e) {  
                if (isAutoRollback) { rollbackTransaction(); }  
                else { throw e; }  
            } finally {  
                closeEntityManager();  
            }  
        }  
    }  

    public void rollbackTransaction() {  
        if (transaction.isActive()) {  
            transaction.rollback();  
        }  
    }  

    public void closeEntityManager() {  
        if (proxyEntityManager != null) {  
            proxyEntityManager.close();  // 커넥션 풀 반환
            proxyEntityManager.clear();  // Persistence Context에서 EntityManager 구현체 제거
        }  
    }  

    public void changeAutRollback(boolean isAutoRollback) {  
        this.isAutoRollback = isAutoRollback;  
    }  
}
```

위의 코드에서 JDK Dynamic Proxy를 사용한 JdkDynamicProxyFactory을 통해 EntityManager 프록시 구현체를 생성한다. 여러 EntityManager 구현체들의 생명주기를 자동으로 관리하기 위해서, JDK Dynamic Proxy를 사용하여 프록시 객체를 생성하는 것이다. 자세한 내용은 [JDK Dynamic Proxy로 EntityManager 생명주기 자동 관리 원리 구현](https://devjohnpark.tistory.com/entry/JPA-JDK-Dynamic-Proxy%EB%A1%9C-EntityManager-%EC%83%9D%EB%AA%85%EC%A3%BC%EA%B8%B0-%EC%9E%90%EB%8F%99-%EA%B4%80%EB%A6%AC-%EC%9B%90%EB%A6%AC-%EA%B5%AC%ED%98%84)에 설명되어 있다.

그리고 이 프록시 객체를 통해 EntityManager 구현체로부터 EntityTransaction 구현체를 가져와서 참조한다.

커밋에 성공하면 EntityTransaction 구현체에서 DB와의 커넥션(Connection)을 커넥션풀에 반환하도록 구현하였다. 만일, 커밋시에 예외가 발생하면 롤백이 수행하도록 default로 설정해놓았다.

#### EntityTransaction 구현체

다음 코드는 EntityTransaction 구현체이다. Connection 구현체를 사용하여 데이터베이스로 트랜잭션 처리 요청을 수행하도록 구현하였다.

```java
import java.sql.Connection;  
import java.sql.SQLException;  

public class EntityTransactionImpl implements EntityTransaction {  

    private final Connection connection;  
    private boolean active;  
    private boolean isAutoRollback = true;  

    public EntityTransactionImpl(Connection connection) {  
        this.connection = connection;  
    }  

    public void begin() {  
        System.out.println("=========>Transaction started");  
        try {  
            connection.setAutoCommit(false);  
            active = true;  
        } catch (SQLException e) {  
            throw new RuntimeException(e);  
        }  
    }  

    public void commit() throws RuntimeException {  
        System.out.println("=========>Transaction committed");  
        try {  
            connection.commit();  
            connection.setAutoCommit(true);  
            active = false;  
        } catch (SQLException e) {  
            throw new RuntimeException(e);  
        }  
    }  

    public void rollback() {  
        System.out.println("=========>Transaction rolled back");  
        try {  
            connection.rollback();  
            connection.setAutoCommit(true);  
            active = false;  
        } catch (SQLException e) {  
            throw new RuntimeException(e);  
        }  
    }  

    public boolean isActive() {  
        return active;  
    }  

    public Connection retrieveConnection() {  
        System.out.println("=========>Retreive DB Connection");  
        return connection;  
    }  

}
```

#### EntityManager 구현체

위의 EntityTransaction 구현체는 EntityManagerImpl 구현체의 getTransaction 메서드로 부터 생성된다.

```java
import java.sql.Connection;  
import java.sql.SQLException;  

public class EntityManagerImpl implements EntityManager {  

    private final SimpleConnectionPool dataSource;  
    private EntityTransactionImpl transaction;  

    public EntityManagerImpl(SimpleConnectionPool dataSource) {  
        this.dataSource = dataSource;  
    }  

    public EntityTransaction getTransaction() throws RuntimeException {  
        System.out.println("--------->getTransaction 메서드의 실제 로직 수행");  
        if (this.transaction == null || !this.transaction.isActive()) {  
            try {  
                // 트랜잭션 생성시, Connection 확보하고 트랜잭션이 종료되면 반환  
                Connection connection = dataSource.getConnection();  
                this.transaction = new EntityTransactionImpl(connection);  
            } catch (SQLException e) {  
                throw new RuntimeException("Failed to create a new transaction due to a database error.", e);  
            }  
        }  
        return this.transaction;  
    }  

    @Override  
    public void persist(Object entity) {  
        System.out.println("--------->persist 메서드의 실제 로직 수행");  
        // SQL 문 변환 후 저장 로직  
    }  

    @Override  
    public <T> T createQuery(String jpql, Class<T> entityType) {  
        System.out.println("--------->createQuery 메서드의 실제 로직 수행");
        // SQL 문 변환 후 저장 로직  
    }  

    @Override  
    public void close() {  
        dataSource.releaseConnection(transaction.retrieveConnection());  
        transaction = null;  
        System.out.println("--------->EntityManager has been closed the database connection.");  
        // persistent 상태의 entity를 비우고 모든 entity를 detached 상태로 변경한다.  
    }  

    @Override  
    public void clear() {  
        System.out.println("--------->EntityManager has been cleared in persistence context.");  
    }  
}
```

위의 EntityTransaction 구현체는 커넥션 풀인 SimpleConnectionPool 객체를 통해 EntityTransaction 구현체 생성에 필요한 Connection 구현체를 얻도록 하였다.

```java
import java.sql.Connection;  
import java.sql.DriverManager;  
import java.sql.SQLException;  
import java.util.LinkedList;  
import java.util.Queue;  

public class SimpleConnectionPool {  

    private final String url;  
    private final String username;  
    private final String password;  
    private final int maxPoolSize;  
    private final Queue<Connection> pool;  

    public SimpleConnectionPool(String url, String username, String password, int maxPoolSize) {  
        this.url = url;  
        this.username = username;  
        this.password = password;  
        this.maxPoolSize = maxPoolSize;  
        this.pool = new LinkedList<>();  
    }  

    // 커넥션을 가져오는 메서드  
    public synchronized Connection getConnection() throws SQLException {  
        if (pool.isEmpty() && pool.size() < maxPoolSize) {  
            return DriverManager.getConnection(url, username, password);  
        } else {  
            return pool.poll();  
        }  
    }  

    // 커넥션을 반환하는 메서드  
    public synchronized void releaseConnection(Connection connection) {  
        if (connection != null && pool.size() < maxPoolSize) {  
            pool.offer(connection);  
        } else {  
            try {  
                connection.close();  
            } catch (SQLException e) {  
                e.printStackTrace();  
            }  
        }  
    }  

    // 모든 커넥션을 닫는 메서드  
    public synchronized void closeAllConnections() {  
        while (!pool.isEmpty()) {  
            try {  
                pool.poll().close();  
            } catch (SQLException e) {  
                e.printStackTrace();  
            }  
        }  
    }  
}
```

#### CGLIB을 사용하여 동적으로 프록시 객체 생성

다음은 CGLIB를 사용해서 지정된 객체에 대해서 프록시 객체를 생성하는 팩토리 클래스이다.

```java
import net.sf.cglib.proxy.Enhancer;  
import net.sf.cglib.proxy.MethodInterceptor;  

// @Transactional 애노테이션을 붙은 클래스를 위한 프록시 객체  
public class CglibDynamicProxyFactory {  

    public static <T> T createProxy(Class<T> targetClass, MethodInterceptor interceptor, Class<?>[] argumentTypes, Object[] arguments) {  
        Enhancer enhancer = new Enhancer();  

        enhancer.setSuperclass(targetClass);  // 런타임에 타겟 클래스를 상속하여 하위 클래스의 바이트코드를 직접 생성해서 다이나믹 프록시 클래스 구현  
        enhancer.setCallback(interceptor);    // 프록시 객체의 오버라이드된 메서드에서 인터셉터에 전달되어 부가기능 수행과 함께 실제 객체의 메서드 호출 (쉽게 말해 인터셉트가 실제 객체 호출 가로챔)  
         return targetClass.cast(enhancer.create(argumentTypes, arguments)); // 바이트 코드 직접 생성하여 프록시 객체 생성후 타입 캐스팅  
    }  
}
```

**일반적인 객체는 컴파일 타임에 이미 정적으로 정의된 클래스를 기반으로 생성되지만, Dynamic Proxy는 런타임에 새로운 클래스를 생성해서 프록시 객체를 만드는 것이다.**

#### Client

**스프링 프레임워크에서 의존성 주입시 @Transactional이 붙은 클래스를 읽여들인다면, 클래스 기반의 CGLIB를 사용해서 생성한 프록시 객체로 주입해주어 자동으로 트랜잭션이 관리될수있다.**

```java
public class Client {  
    public static void main(String[] args) {  

        EntityManagerFactory emf = EntityManagerFactory.getInstance();

        // EntityManager에 대한 Transaction 관리자 구현
        JpaEntityTransactionManager jpaTransactionManager = new JpaEntityTransactionManager(emf);  

        // JDK Dynamic Proxy를 사용해서 EntityManager 프록시 객체 생성
        EntityManager entityManager = jpaTransactionManager.initProxyEntityManager();  

        // EntityManager 구현체의 생명주기를 자동 관리 하기 위한 Dynamic Proxy 객체 주입  
        JpaMemberRepository jpaMemberRepository = new JpaMemberRepository(entityManager); 

        // 회원가입 비지니스 로직을 담당하는 Service Layer 객체 생성
        MemberService memberService = new MemberService(jpaMemberRepository);  

        // CGLIB을 사용해서 트랜잭선을 자동 관리하기 위한 Dynamic Proxy 객체 생성
        MemberService proxyMemberService = CglibDynamicProxyFactory.createProxy(  
                MemberService.class, // 해당 클래스의 기능을 대신할 프록시 객체 생성 (서브 클래싱할 클래스 타입)  
                new TransactionalMethodInterceptor(jpaTransactionManager, memberService), // Interceptor  
                new Class<?>[]{MemberRepository.class},  // 서브 클래싱할 객체의 생성자 매개변수의 타입 배열  
                new Object[]{jpaMemberRepository}        // 서브 클래싱할 객체의 생성자에 전달할 실제 인자 배열  
        );  

        // 프록시 객체의 타입 조회
        System.out.println(proxyMemberService.getClass().getSimpleName() + "\n");;  

        // 비즈니스 로직 실행 1        Member member1 = new Member();  
        member1.setId(1L);  
        member1.setName("john park");  
        proxyMemberService.join(member1);  
        System.out.println();  

        // 비즈니스 로직 실행 2        Member member2 = new Member();  
        member2.setId(2L);  
        member2.setName("john park");  
        proxyMemberService.join(member2);  

        emf.closeAllEntityManagers();  
    }  
}
```

위의 Client의 main 메서드 실행 결과는 다음과 같다.

```
MemberService$$EnhancerByCGLIB$$dae75642

==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 전 작업 수행==========
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->새로운 EntityManger 구현체 생성
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->getTransaction 메서드의 실제 로직 수행
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
=========>Transaction started
==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 작업 수행==========
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->createQuery 메서드의 실제 로직 수행
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->persist 메서드의 실제 로직 수행
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 후 작업 수행==========
=========>Transaction committed
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
=========>Retreive DB Connection
--------->EntityManager has been closed the database connection.
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->EntityManager has been cleared in persistence context.
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음

==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 전 작업 수행==========
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->새로운 EntityManger 구현체 생성
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->getTransaction 메서드의 실제 로직 수행
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
=========>Transaction started
==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 작업 수행==========
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->createQuery 메서드의 실제 로직 수행
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->persist 메서드의 실제 로직 수행
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
==========TransactionalMethodInterceptor: 실제 객체의 메서드 호출 후 작업 수행==========
=========>Transaction committed
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
=========>Retreive DB Connection
--------->EntityManager has been closed the database connection.
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
----------EntityManagerHandler: 실제 객체의 메서드 호출 전 작업 수행----------
--------->기존 EntityManger 구현체 사용
----------EntityManagerHandler: 실제 객체의 메서드 호출----------
--------->EntityManager has been cleared in persistence context.
----------EntityManagerHandler: 실제 객체의 메서드 호출 후 작업 수행----------
--------->없음
```

**위의 코드에서 @Transactional로 정의된 proxyMemberService.join 메서드를 두번 실행하므로써, 두개의 트랜잭션 스코프가 생성되었다. 이렇게 트랜잭션 스코프 내에서 다음 작업들이 자동으로 수행된다.**

**트랜잭션이 시작되면 EntityManager 구현체가 생성되고, 트랜잭션을 마치면 EntityManager를 닫힌다. 또한 트랜잭션이 컨텍스트에 맞게 처리되고, 트랜잭션이 종료됨으로써 DB와의 커넥션 반환되는 것도 확인된다.**

#### Spring과 JPA의 트랜잭션과 EntityManager 구현체의 생명주기 관리

**Java의 Reflection과 Dynamic Proxy(JDK Dynamic Proxy, CGLIB)를 사용해서 트랜잭션 스코프를 지정하고, EntityManager 구현체 생명주기와 트랜잭션 처리가 자동 관리되는 원리를 알 수있었다.**

EntityManager 구현체 생명주기 관리는 인터페이스 기반의 JDK Dynamic Proxy를 사용하였고, 트랜잭션 관리는 클래스 기반의 CGLIB를 사용하였다.

**Dynamic Proxy는 java의 reflection으로 런타임에 호출할 메서드를 결정할수 있엇기 때문에 기능한 것이였다. 그래서 동적으로 생성된 프록시 객체에서 실제 호출할 메서드를 런타임에 결정할 수 있었다. 그러므로 실제 객체의 메서드 실행 전후로 공통적인 리소스 관리 로직을 추가할수 있으므로, EntityManager 구현체 생명주기와 트랜잭션 처리의 자동 관리가 가능한 것이다.**

이러한 원리로 Spring과 JPA를 통합되어 복잡한 트랜잭션 관리와 EntityManager 구현체의 생명주기 관리가 자동화되었다. 이로써, 개발자는 이에 대한 코드를 직접적으로 구현할 필요없이 간결하게 데이터베이스 작업을 수행할수 있게된다.

---

## JDK Dynamic Proxy와 CGLIB의 비교

#### 공통점

- **JDK Dynamic Proxy**: 간접적으로 바이트코드를 생성한다. Proxy 클래스를 통해 인터페이스를 구현한 프록시 객체를 생성하는데, 이때 바이트코드 조작 라이브러리(JDK의 ASM)를 사용해서 Proxy 클래스를 서브 클래싱한 프록시 객체를 생성한다.
- **CGLIB**: 직접적으로 바이트코드를 생성한다. ASM(Abstract Syntax Tree Manipulation)을 사용해서 타켓 클래스를 서브 클래싱한 프록시 객체를 생성한다.

#### 차이점

- **JDK Dynamic Proxy**: 인터페이스 기반으로 프록시 객체를 생성한다. 따라서 JDK Dynamic Proxy는 오직 인터페이스 기반의 프록시만 생성할 수 있다.
- **CGLIB**: 클래스 기반으로 프록시 객체를 생성한다. 그러므로 구체적인 클래스(인터페이스가 없는 클래스 포함)에 대해서도 프록시 객체를 생성할 수 있습니다.

이러한 차이로 인해, JDK Dynamic Proxy는 인터페이스 기반의 프록시에 적합하고, CGLIB는 구체적인 클래스에 대한 프록시가 필요할 때 사용된다.
