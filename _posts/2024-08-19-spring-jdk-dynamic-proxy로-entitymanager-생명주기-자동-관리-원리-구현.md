---
title: "[Spring] JDK Dynamic Proxy로 EntityManager 생명주기 자동 관리 원리 구현"
date: 2024-08-19 17:42:24 +0900
categories: ["Spring"]
tags: ["EntityManager", "Interface", "Java Reflection", "dynamic proxy", "java", "jpa", "persistencecontext", "proxy pattern", "spring", "transaction"]
render_with_liquid: false
thumbnail: /assets/img/posts/69/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/Spring-JDK-Dynamic-Proxy%EB%A1%9C-EntityManager-%EC%83%9D%EB%AA%85%EC%A3%BC%EA%B8%B0-%EC%9E%90%EB%8F%99-%EA%B4%80%EB%A6%AC-%EC%9B%90%EB%A6%AC-%EA%B5%AC%ED%98%84"
---

이전에 [EntityManger와 Persistence Context](https://devjohnpark.tistory.com/entry/JPA-EntityManger%EC%99%80-Persistence-Context) 내용에 이어서, JPA를 사용한 스프링 부트 애플리케이션([전반적인 Spring 생태계 이해 (9) - JPA](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-9-JPA))에서 트랜잭션을 시작하면, **런타임 시점**에 어떻게 주입했던 EntityManager 구현체를 다시 생성해서 주입하는지 알아보기 위해서 작성한 내용이다. 그리하여 JPA에서는 이를 java로 어떻게 구현했는지 알아보았다.

---

## 동적으로 객체 생성과 주입

#### 인터페이스로 동적으로 EntityManager 구현체 생성 및 주입

웹 애플리케이션 계층구조에서 일반적으로 Service 클래스의 메서드를 트랜잭션 범위로 설정하며, Repository 객체 생성에 EntityManager 구현체를 주입한다. 이 트랜잭션 범위 마다 **런타임 시점**에 새로운 EntityManager 구현체를 생성하고 Repository 객체가 참조할수 있도록 해야한다.

트랜잭션 범위 설정 이전에, Repository 객채에서 참조하는 EntityManager 구현체의 메서드를 실행할때마다, 런타임 시점에 EntityManager 구현체를 교체할수있도록 구현할것이다. 간단하게 기존의 주입했던 EntityManager 구현체의 교체하는 원리를 재현해보기 위해서이다.

생각나는 방식은 EntityManager 인터페이스를 구현한 EntityManagerProxy객체를 JpaMemberRepository 객체에 주입한다. 그리고 EntityManagerProxy 객체 내에서 EntityManager 구현체를 참조하고, EntityManager 구현체의 생성과 해제를 반복할수 있는 메서드를 실행하도록 코드를 작성하면 된다. 앞서 말한 EntityManagerProxy 객체는 EntityManager 구현체의 대리 역할을 하는 프록시 객체이다.

```java
// EntityManager 인터페이스
public interface EntityManager {
    void persist(Object entity);
}

// 실제 EntityManager 구현체
ppublic class RealEntityManager implements EntityManager {  
    @Override  
    public void persist(Object entity) {  
        System.out.println("persist 메서드의 실제 로직 수행");  
        // SQL 문 변환 후 저장 로직  
    }  
}

// EntityManager 프록시 클래스
public class EntityManagerProxy implements EntityManager {  
    private EntityManager realEntityManager;  

    @Override  
    public void persist(Object entity) {  
        System.out.println("[실제 객체의 메서드 호출 전 작업 수행]");  
        if (realEntityManager == null) {  
            realEntityManager = new RealEntityManager();  
            System.out.println("새로운 EntityManger 구현체 생성");  
        }  
        System.out.println("[실제 객체의 메서드 호출]");  
        realEntityManager.persist(entity);  
        System.out.println("[실제 객체의 메서드 호출 후 작업 수행]");  
    }  
}

// JpaMemberRepository JPA를 적용한 Member 객체 Repository 클래스
public class JpaMemberRepository implements MemberRepository {  

    private EntityManager entityManager;  

    public JpaMemberRepository(EntityManager entityManager) {  
        this.entityManager = entityManager;  
    }  

    @Override  
    public Member save(Member member) {  
        entityManager.persist(member);  
        return member;  
    }  
}

// Member 클래스
public class Member {  
    private Long id;  
    private String name;
    //...
}

// EntityManager 구현체를 사용하는 Client 코드
public class EntityManagerClient {  
    public static void main(String[] args) {  
        // 프록시 객체 생성
        EntityManager entityManager = new EntityManagerProxy();  

        // 프록시 객체 주입
        JpaMemberRepository jpaMemberRepository = new JpaMemberRepository(entityManager);  

        Member member = new Member();  
        jpaMemberRepository.save(member); // 프록시 객체를 통해 RealEntityManager의 persist 메서드가 호출됨  
    }  
}
```

EntityManagerClient에서 EntityManager 구현한 EntityManagerProxy 클래스의 객체를 JpaMemberRepository에 주입하고, EntityManagerProxy 클래스에서 EntityManager 인터페이스의 실제 로직이 구현된 RealEntityManager 객체를 참조하도록 구현하였다.

EntityManager 타입의 참조변수로 EntityManagerProxy 객체를 참조할수있어서, JpaMemberRepository 생성자의 인자로 EntityManagerProxy 객체를 전달할수 있다.

JpaMemberRepository 객체의 save 메서드 실행으로 EntityManagerProxy 객체의 persist 메서드 내에서 RealEntityManager 객체가 생성되지 않았으면, 동적으로 생성한 후에 실제 동작을 수행할 RealEntityManager 객체의 persist 메서드를 호출하도록 구현하였다.

```
// 출력 결과
[실제 객체의 메서드 호출 전 작업 수행]
새로운 EntityManger 구현체 생성
[실제 객체의 메서드 호출]
persist 메서드의 실제 로직 수행
[실제 객체의 메서드 호출 후 작업 수행]
```

이로써, JPA에서 EntityManager 구현체가 트랜잭션을 마쳐서 Persistence Context에서 소멸되어도, EntityManagerProxy 프록시 객체에서 EntityManager 구현체를 다시 생성 및 참조하여 사용될 수 있다.

EntityManagerProxy, RealEntityManager는 EntityManager 인터페이스를 구현하였으므로, 클라이언트(EntityManagerClient)에서 실제 객체(RealEntityManager)의 접근을 EntityManagerProxy 프록시 객체가 대신할수있다. 

![image1](/assets/img/posts/69/01.png)

**이렇게 프록시 객체와 실제 객체는 공통 인터페이스(인터페이스 또는 추상 클래스)를 구현하고 이 인터페이스를 통해 프록시 객체와 실제 객체에 접근할 수 있다.**

#### 프록시 패턴 일반화

**프록시 패턴은 실제 객체의 접근을 대신하여, 실제 객체의 기능에다가 공통적인 기능을 추가하기 위한 디자인 패턴이다.** 

![image2](/assets/img/posts/69/02.png)

**위의 그림처럼 프록시(Proxy)가 클라이언트(Client)로부터의 실제 객체(Real Subject)의 접근을 대신해서 실제 객체의 메서드 호출 전후(Pre/Pos)로 로직을 수행할수 있다.**

이것은 프록시와 실제 객체가 **공통 인터페이스(Subject)**를 구현하여서 가능한것이다. 프록시와 실제 객체는 **공통의 인터페이스(인터페이스나 추상 클래스)**의 메서드를 구현하면, **프록시 객체에서 실제 객체를 감쌀수 있다**. 그래서 클라이언트에서 프록시의 메서드에 접근하고, 프록시 메서드에서 실제 객체의 메서드를 접근할 수 있기 때문이다.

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

1. 위에서 EntityManager처럼 실제 객체의 생성을 지연시켜 필요한 시점에 객체를 생성할 수 있다.
2. 프록시 객체에서 권한 및 인증을 수행하여 실제 객체에 대해 접근을 제어할 수 있다.
3. 2번과 유사하게 프록시 객체에서 실제 객체를 보호하여 악의적인 접근으로부터 객체를 보호할 수 있다.
4. 실제 객체의 메서드 호출 전후에 로깅을 추가하여 시스템 동작을 모니터링하고 디버깅할 수 있다.
5. 실제 객체를 통해 자주 요청되는 데이터를 미리 저장하여, 프록시 객체에서 캐싱을 통해 빠르게 처리할수 있다.
6. 프록시 객체에서 캐싱을 통해 자주 요청되는 데이터를 미리 저장하여 성능을 향상시킬 수 있다.

#### Static Proxy Pattern의 한계

**이제까지 설명한 프록시 패턴은 정적인(static) 방식이다. 이러한 방식은 EntityManagerProxy 클래스에 EntityManager 인터페이스의 추상 메서드에 대한 코드를 일일히 모두 작성해야한다. 그리고 각 추상 메서드의 구현부마다 EntityManager 구현체가 null값일 때 객체 생성 코드와 EntityManager 구현체의 메서드 호출 코드를 모두 일일히 구현해야하고 코드 중복이 발생한다. 실제로 EntityManager 인터페이스에는 많은 entity 상태 변경 메서드가 정의되어있다.**

```java
// EntityManager 인터페이스
public interface EntityManager {
    void persist(Object entity);
    <T> T createQuery(String sql, Class<T> entityType);
    void clear();
    //...
}

// 실제 EntityManager 구현체
public class RealEntityManager implements EntityManager {  
    @Override  
    public void persist(Object entity) {  
        System.out.println("[실제 객체의 메서드 호출]"); 
        System.out.println("persist 메서드의 실제 로직 수행.");  
        // SQL 문 변환 후 저장 로직  
    }  

    @Override  
    public <T> T createQuery(String jpql, Class<T> entityType) {  
        System.out.println("[실제 객체의 메서드 호출]");  
        System.out.println("createQuery 메서드의 실제 로직 수행");  
        // 객체에 대한 검색 작업
    }

    @Override  
    public void clear() {  
        System.out.println("Persistent Context에서 EntityManager 소멸");
        // persistent context에서 entity를 비우고 모든 entity를 detached 상태로 변경한다. 
    }
}

// EntityManager 프록시 클래스
public class EntityManagerProxy implements EntityManager {  
    private EntityManager realEntityManager;  

    private void preAction() {  
        System.out.println("[실제 객체의 메서드 호출 전 작업 수행]");  
        if (realEntityManager == null) {  
            realEntityManager = new RealEntityManager();  
            System.out.println("새로운 EntityManger 구현체 생성.");  
        }  

    }  

    private void postAction() {  
        System.out.println("[실제 객체의 메서드 호출 후 작업 수행]");
        System.out.println("작없 없음.");  
    }  

    @Override  
    public void persist(Object entity) {  
        preAction(); 
        realEntityManager.persist(entity);  
        postAction(); 
    }  

    @Override  
    public <T> T createQuery(String jpql, Class<T> entityType) {  
        preAction();
        List<Member> result =realEntityManager.createQuery("select m from Member m where m.name = :name", Member.class)
        postAction();
        return result.stream().findAny();
    }  

    @Override  
    public void clear() {  
        preAction(); 
        realEntityManager.clear();  
        postAction(); 
    }  
}
```

**정리해보면, 프록시 객체에서 구현한 공통 인터페이스의 모든 메서드 실행 전후에, 공통적인 로직을 추가하기 위해서 일일히 코드를 삽입해야하고 코드의 중복도 발생한다. 이는 작성된 프록시 클래스의 코드의 동작이 컴파일 타임에 결정되었기 때문이다.**

---

## Java의 Reflection을 사용한 JDK Dynamic Proxy

#### Reflection

위의 문제를 java의 Reflection API(java.lang.reflect)를 사용해서 실제 객체의 메서드 호출을 런타임에 결정할수 있다.

프록시 객체(Proxy)와 실제 객체(RealSubject)의 공통 인터페이스(Subject)의 메서드를 프록시 객체에서 호출하면, 실제 객체의 메서드 호출을 결정하는 메서드(invoke)가 호출되도록 할수 있다. 이러한 실행의 흐름은 그림과 같이 반사되는 형태여서 Reflection이라 부른다.

![image3](/assets/img/posts/69/03.png)

invoke 메서드에서 실제 객체의 메서드를 런타임에 호출하도록 결정하고 객체 생성 및 초기화 지연과 같은 추가적인 기능을 수행한다.

구제적인 Reflection 동작은 다음 그림과 같다. 위의 그림에서 invoke 메서드가 정의된 인터페이스가 InvocationHandler이다. 

![image4](/assets/img/posts/69/04.png)

InvocationHandler 인터페이스는 프록시가 대리하는 실제 객체의 메서드 호출을 처리한다. 이는 런타임에 실제 객체의 메서드 호출을 결정하는 역할을 수행한다.

Proxy 객체는 InvocationHandler 구현체를 참조하며, Proxy 객체에서 발생한 Subject의 메서드 호출을 InvocationHandler 구현체로 위임한다. 이때, Proxy 객체에서 호출된 메서드의 메타데이터(Metadata)가 InvocationHandler 구현체의 invoke 메서드의 인자로 전달된다. 이를 토대로 invoke 메서드 구현부에서 실제 객체(RealSubject)의 메서드를 동적 호출(Dynamic Call)한다. 이는 런타임에 호출할 메서드를 JVM의 메서드영역(Method Area)에서 찾고 호출한다.

#### InvocationHandler

다음 코드는 InvocationHandler 인터페이스를 구현하여 객체의 생성을 지연하는 LazyInitializationHandler 클래스의 예시이다.

```java
package proxy.generalization;  

import java.lang.reflect.InvocationHandler;  
import java.lang.reflect.Method;  
import java.lang.reflect.Proxy;  

public class LazyInitializationHandler implements InvocationHandler {  

    private Object realObject;  
    private Class<?> realObjectClass;  

    public LazyInitializationHandler(Class<?> realObjectClass) {  
        this.realObjectClass = realObjectClass;  
    }  

    private void preAction() throws Throwable {  
        System.out.println("[실제 객체의 메서드 호출 전 작업 수행]");  
        if (realObject == null) {  
            realObject = realObjectClass.getDeclaredConstructor().newInstance(); 
            System.out.println("새로운 EntityManger 구현체 생성");  
        }  
    }  

    private void postAction() {  
        System.out.println("[실제 객체의 메서드 호출 후 작업 수행]");  
    }  

    private Object interAction(Method method, Object[] args) {  
        System.out.println("[실제 객체의 메서드 호출]");  
        Object result = null;  
        try {  
            result = method.invoke(realObject, args);  
        } catch (IllegalAccessException | InvocationTargetException e) {  
            throw new RuntimeException(e);  
        }  

        // Persistence Context에서 EntityManager 제거
        if (method.getName().equals("clear")) {  
            realObject = null;  
        }  
        return result;  
    }

    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {  
        preAction();  
        Object result = interAction(method, args); // 메서드 실행 결과를 result 변수에 저장  
        postAction();  
        return result; // 실제 객체의 메서드 실행 결과 반환  
    }  
}
```

LazyInitializationHandler 클래스에서 RealEntityManager 객체의 생성 지연 기능을 수행하기 위해서, 클래스 타입(realObjectClass)을 생성자의 인자로 받는다. 그리고 realObject 멤버 변수는 실제 객체의 참조변수로, null 값일때 realObjectClass 타입의 객체를 생성하기 위해서 선언하고 사용한다.

LazyInitializationHandler 클래스의 invoke 메서드에서, 호출된 메서드의 메타데이터가 저장된 Method 객체의 invoke가 호출되면, 메서드 영역에서 실제 객체(realObject) 메서드를 찾아서 호출한다.

LazyInitializationHandler 클래스의 invoke 메서드의 매개변수인 Method 객체로 invoke를 호출하면 메서드 영역에서 실제 객체(realObject)의 메서드를 찾아서 호출한다.

Method는 실제로 호출된 메서드를 나타내는 클래스이며, 호출된 메서드 메타데이터(메서드의 이름, 반환 타입, 매개변수 타입, 접근 제어자 등)를 저장한다.

Method 객체를 사용하여 프록시 객체에서 EntityManager 인터페이스의 clear 메서드가 호출되면, realObject 변수의 값을 null로 저장하도록 하였다. 이것으로 EntityManager 구현체가 Persistence Context에서 소멸되도록 할수있다는것을 암시한다.

위의 interAction 메서드에서 Method 객체(method)를 사용해서 inovke 메서드에 실제 객체(realObject)와 실제 객체의 메서드 인자(args)을 넘겨서 호출하면, JVM의 Method Area에서 호출할 실제 객체의 메서드를 찾고 호출한다. 이로써, 호출할 실제 객체의 메서드를 런타임에 결정이 가능한것이다.

마지막으로, 실제 객체의 메서드 실행을 마치면 결과값(result)을 클라이언트에게 반환한다.

#### 동적으로 Proxy 객체 생성

다음은 프록시 객체만 생성만을 담당하도록 ProxyFactory 클래스를 작성하였다.

```java
import java.lang.reflect.InvocationHandler;  
import java.lang.reflect.Proxy;  

public class ProxyFactory {  
    // 제네릭을 사용하여 다양한 인터페이스 타입에 대한 프록시를 생성 가능  
    public static <T> T createProxy(Class<T> primaryInterface, InvocationHandler handler, Class<?>... additionalInterfaces) {  
        // 모든 인터페이스를 합치기 위한 배열 생성  
        Class<?>[] allInterfaces = new Class<?>[additionalInterfaces.length + 1];  
        allInterfaces[0] = primaryInterface;  
        System.arraycopy(additionalInterfaces, 0, allInterfaces, 1, additionalInterfaces.length);  

        // Proxy.newProxyInstance()는 지정된 인터페이스들을 구현하는 프록시 객체를 생성
        Object proxyInstance = Proxy.newProxyInstance(  
                primaryInterface.getClassLoader(), // 프록시 클래스의 로딩에 사용할 클래스로더  
                allInterfaces, // 프록시가 구현해야 하는 인터페이스 배열  
                handler // 프록시가 대리하는 실제 객체의 메서드 호출을 처리할 InvocationHandler        );  

        // 제네릭 타입으로 캐스팅 후 반환  
        return primaryInterface.cast(proxyInstance);  
    }  
}

public class Client {  
    public static void main(String[] args) {  
        // Proxy 객체 생성
        EntityManager entityManager = ProxyFactory.createProxy(EntityManager.class, new LazyInitializationHandler(RealEntityManager.class));
        }
}
```

프록시 객체 생성을 하는 createProxy 메서드를 보면, Proxy 클래스의 newProxyInstance 메서드의 인자로 공통 인터페이스들(primaryInterface, additionalInterfaces)을 지정한것을 볼수 있다. 이는 지정한 인터페이스들을(EntityManager) 구현한 프록시 객체를 생성하도록한다.

primaryInterface는 해당 인터페이스 타입으로 캐스팅하기 위해서이다. 그리고 프록시 클래스의 로딩에 사용할 클래스 로더를 primaryInterface 인터페이스를 로딩한 클래스 로더로 지정해주었다. 또한 프록시 객체에서 InvocationHandler 구현체를 참조하도록 인스턴스(handler)를 인자로 넘겨준다.

그리하면 createProxy 메서드 실행의 결과 값으로, 아래와 같이 프록시 객체 $Proxy0가 생성된다.

#### $Proxy0 Class

$Proxy0 클래스는 Proxy 클래스를 상속받아 프록시 객체의 역할을 물려받으며, EntityManager인터페이스를 구현하고 InvocationHandler 구현체를 참조하는 $Proxy0 클래스의 객체가 생성된다. 즉, **런타임**에 동적으로 프록시 클래스의 바이트 코드를 생성하여 로드한다.

```java
public final class $Proxy0 extends Proxy implements EntityManager {

    public $Proxy0(InvocationHandler handler) {
        super(handler);
    }

    @Override
    public void persist(Object entity) {
        try {
            Method method = EntityManager.class.getMethod("persist", Object.class);
            // InvocationHandler의 invoke 메서드를 호출하여 메서드 실행
            return super.h.invoke(this, method, new Object[]{entity});
        } catch (Throwable e) { 
            throw new RuntimeException(e); 
        }
    }
}
```

프록시 객체에서 구현된 인터페이스의 persist 메서드를 보면, 메서드명("persist")으로 메서드 영역에 로드된 EntityManager 클래스의 메타데이터에서 persist 메서드에 대한 정보를 가져온다. 그리고나서 공통의 로직이 구현된 InvocationHandler 인터페이스의 invoke 메서드로 호출할 메서드의 정보를 전달한다.

이는 프록시 객체에서의 메서드 호출에 의한 실제 메서드 호출을 가로채기 위해서 invoke 메서드를 호출하는 것이다. 그러면 프록시 객체의 메서드 호출은 공통의 로직이 구현된 invoke 메서드로 넘어가게 되고, 실제 객체의 메서드 호출은 공통의 로직과 함께 로직을 수행할수 있게된다.

위의 클래스는 실제로 java.lang.reflect.ProxyGenerator 클래스에 의해 동적으로 생성된다. 이때, 프록시 객체가 구현한 인터페이스의 각 메서드에 InvocationHandler 인터페이스의 invoke 메서드 호출 코드가 삽입된다. $Proxy0 클래스 내에 각 메서드는 다음과 같은 형태로 코드가 작성된다. 아래의 코드 예시가 위의 persist 메서드이다.

```java
public 리턴타입 메서드이름(매개변수...) {
    try {
        return (리턴타입) super.h.invoke(this, 메서드객체, new Object[]{매개변수...});
    } catch (Throwable t) { 
        throw new RuntimeException(t); 
    }
}
```

아래의 generateMethod 메서드에서 의해, 프록시 객체의 인터페이스 메서드 호출하는 명령어인 INVOKEINTERFACE가 실행되면, InvocationHandler 인터페이스의 invoke 메서드를 호출되도록 JLR_INVOCATION_HANDLER(java.lang.reflect.InvocationHandler) 명령어를 실행시키도록 바이트 코드를 생성한다.

```java
import static jdk.internal.org.objectweb.asm.Opcodes.*;

final class ProxyGenerator extends ClassWriter {
    //...

    private void generateMethod(ClassWriter cw, String className) {  
        MethodType mt = MethodType.methodType(returnType, parameterTypes);  
        String desc = mt.toMethodDescriptorString();  
        int accessFlags = ACC_PUBLIC | ACC_FINAL;  
        if (method.isVarArgs()) accessFlags |= ACC_VARARGS;  

        MethodVisitor mv = cw.visitMethod(accessFlags,  
                method.getName(), desc, null,  
                typeNames(Arrays.asList(exceptionTypes)));  

        // ...

        mv.visitMethodInsn(INVOKEINTERFACE, JLR_INVOCATION_HANDLER,  
                "invoke",  
                "(Ljava/lang/Object;Ljava/lang/reflect/Method;" +  
                        "[Ljava/lang/Object;)Ljava/lang/Object;", true);  

        // ...
    }
}
```

이는 ProxyGenerator 클래스에서 JDK의 바이트코드 생성 라이브러리인 ASM(Abstract Syntax Tree Manipulation)을 사용되어서 가능한것이다. ASM 저수준의 바이트코드 조작 라이브러리로 JDK 내의 jdk.internal.org.objectweb.asm 패키지에서 가져오며, JDK 내부에서 사용되고 외부 사용자가 직접 사용하는 용도는 아니다. 이를 사용하기 위해서는 사용자가 JVM 바이트코드에 대한 깊은 이해가 필요하다.

그리하여 실제 객체를 대리하는 프록시 객체의 모든 메서드가 호출되면, InvocationHandler 구현체의 invoke메서드가 호출된다. 이 메서드가 실행되면 넘겨받은 메서드의 메타데이터(method)와 매개변수(entity) 메서드 영역에서 메서드를 찾아 실제 객체의 메서드를 호출하게된다.

이로써 , Proxy 클래스를 서브 클래싱한 $Proxy0 클래스를 생성은 JDK의 ASM 라이브러리를 사용해서 생성되었던것이다. 이 라이브러리는 Java 바이트코드를 생성하고 분석하는 데 사용되며, Java 클래스 파일을 동적으로 조작할 수 있도록 해준다.

#### 프록시 객체 메서드 호출

이제 Client에서 EntityManager 인터페이스를 구현하고 LazyInitializationHandler 객체를 의존하는 프록시 객체를 생성한다. 프록시 객체를 의존하는 JpaMemberRepository 객체에서 entity를 저장하는 save 메서드를 호출하면, 이 메서드 구현부에서 프록시 객체의 persist 메서드가 호출된다.

```java
public class Client {  
    public static void main(String[] args) {  
        EntityManager entityManager = ProxyFactory.createProxy(EntityManager.class, new LazyInitializationHandler(RealEntityManager.class));  

        JpaMemberRepository jpaMemberRepository = new JpaMemberRepository(entityManager);  
        Member member1 = new Member();  

        jpaMemberRepository.save(member1); // 프록시 객체를 통해 RealEntityManager의 persist 메서드가 호출됨  
        System.out.println();  

        entityManager.clear(); // RealEntityManager 객체 null값 설정  
        System.out.println();  

        Member member2 = new Member();  
        jpaMemberRepository.save(member2); // 프록시 객체를 통해 RealEntityManager 객체 재생성  
        System.out.println(); 
        System.out.println(entityManager.getClass().getSuperclass().getSimpleName());  
        System.out.println(entityManager.getClass().getSimpleName());  
    }  
}
```

결국, 프록시 객체의 persist 메서드는 LazyInitializationHandler 객체의 공통 로직(객체 생성 지연)을 수행하는 invoke 메서드 내에서 호출된다. 이후 프록시가 대리하는 RealEntityManager 객체(EntityManger 구현체)를 지연 생성뒤에, 이 객체를 통해 persist 메서드를 호출하게 된다.

위의 Client 클래스의 main 메서드를 호출한 순서이며, 메서드 실행 결과로 아래와 같이 출력된다.

1. jpaMemberRepository 객체의 save 메서드를 호출
2. entityManager 객체의 clear()를 호출
3. jpaMemberRepository 객체의 save 메서드를 호출

```
[실제 객체의 메서드 호출 전 작업 수행]
새로운 EntityManger 구현체 생성
[실제 객체의 메서드 호출]
persist 메서드의 실제 로직 수행
[실제 객체의 메서드 호출 후 작업 수행]

[실제 객체의 메서드 호출 전 작업 수행]
기존 EntityManger 구현체 사용
[실제 객체의 메서드 호출]
Persistent Context에서 EntityManager 소멸
[실제 객체의 메서드 호출 후 작업 수행]

[실제 객체의 메서드 호출 전 작업 수행]
새로운 EntityManger 구현체 생성
[실제 객체의 메서드 호출]
persist 메서드의 실제 로직 수행
[실제 객체의 메서드 호출 후 작업 수행]

Super Class Proxy
Class $Proxy0
```

위의 출력 결과로 EntityManger 구현체가 생성되지 않았을 경우에 동적으로 생성하고 할당하는 것을 알 수있다. 또한 프록시 객체의 타입과 부모 클래스 타입을 출력해보면, Proxy 타입과 $Proxy0 타입이란것을 확인할수있다.

#### JDK Dynamic Proxy 일반화와 실행 흐름

다음 코드는 java.lang.reflect 사용한 JDK Dynamic Proxy 구현을 일반화한것이다.

```java
import java.lang.reflect.InvocationHandler;  
import java.lang.reflect.Method;  
import java.lang.reflect.Proxy;  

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

// 프록시 객체가 대리하는 실제 객체의 메서드 호출을 핸들링하는 객체  
class InitializationHandlerImpl implements InvocationHandler {  

    private Object realObject;  

    public InitializationHandlerImpl(Object realObject) {  
        this.realObject = realObject;  
    }  

    public void preAction() throws Throwable {  
        System.out.println("[실제 객체의 메서드 호출 전 작업 수행]");  
        System.out.println("없음.");  
    }  

    public void postAction() {  
        System.out.println("[실제 객체의 메서드 호출 후 작업 수행]");  
        System.out.println("없음.");  
    }  

    public Object interAction(Method method, Object[] args) {  
        System.out.println("[실제 객체의 메서드 호출]");  
        Object result = null;  
        try {  
            result = method.invoke(realObject, args);  
        } catch (IllegalAccessException | InvocationTargetException e) {  
            throw new RuntimeException(e);  
        }  
        return result;  
    }

    @Override  
    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {  
        preAction();  
        Object result = interAction(method, args);
        postAction();  
        return result;  
    }  
}  

// 프록시 객체를 생성하는 클래스  
class ProxyFactory {  
    public static <T> T createProxy(Class<T> primaryInterface, InvocationHandler handler, Class<?>... additionalInterfaces) {  
        // 모든 인터페이스를 합치기 위한 배열 생성  
        Class<?>[] allInterfaces = new Class<?>[additionalInterfaces.length + 1];  
        allInterfaces[0] = primaryInterface;  
        System.arraycopy(additionalInterfaces, 0, allInterfaces, 1, additionalInterfaces.length);  

        // 프록시 객체 생성
        Object proxyInstance = Proxy.newProxyInstance(  
                proxy.dynamicproxy.jdk.lazyinit.ProxyFactory.class.getClassLoader(), // 프록시 클래스의 로딩에 사용할 클래스로더  
                allInterfaces, // 프록시가 구현해야 하는 인터페이스 배열  
                handler // 프록시가 대리하는 실제 객체의 메서드 호출을 처리할 InvocationHandler        );  

        // 제네릭 타입으로 캐스팅 후 반환  
        return primaryInterface.cast(proxyInstance);  
    }  
}  

// 서비스(메서드)를 제공받는 클라이언트  
public class Client {  
    public static void main(String[] args) {  
        Subject subject = ProxyFactory.createProxy(Subject.class, new InitializationHandlerImpl(new RealSubject()));  
        subject.request();  
    }  
}
```

위의 코드와 아래의 그림과 함께 실행의 흐름을 설명해보겠다. 

![image5](/assets/img/posts/69/05.png)

1. Client 객체에서 **InvocationHandler 구현체**와 **Proxy와 RealSubject 객체의 공통 인터페이스(Subject)** 를 인자로 전달하여 Proxy 객체의 static newProxyInstance 메서드를 호출한다.
2. 동적으로 생성된 Proxy 객체를 반환받고, 이 객체로 공통 인터페이스의 메서드(request)를 호출하면 InvocationHandlerImpl 객체의 invoke 메서드가 호출된다.
3. invoke 메서드에서 공통 인터페이스의 메서드를 호출 전후로 로직(preAction, posAction)을 수행하며, 호출하려는 RealSubject 객체의 메서드 실행 후에 Client 객체로 반환되게 된다.

#### Reflection 단점

**이렇게 java의 Reflection API를 사용하여 JDK Dynamic Proxy를 구현하고 런타임에 호출할 메서드를 결정할수 있다. 그 덕분에 실제 객체를 대신하는 프록시 객체의 메서드에 공통적인 로직을 코드 중복 없이 적용할 수 있었다. 그래서 공통적인 로직에서 추가 적인 기능과 실제 객체의 메서드를 호출하였다. 물론, 이또한 java의 인터페이스를 사용해서 프록시 객체와 실제 객체의 공통인터페이스를 구현했기 때문에 가능했다.**

**하지만 Reflection 사용하면 trade off도 생긴다. 런타임에 호출할 메서드 결정한 뒤에, JVM의 메서드 영역에서 메서드를 찾아서 올바르게 호출될 수 있는지 분석도 해야한다. 따라서 메서드 호출 속도가 느려지고, 타입 체크가 컴파일 타임에 불가능해서 런타임에 예외가 발생할 수 있다.**

**그리고 JIT(Just-In-Time) 컴파일러는 코드의 실행이 결정된 정적 코드에 대해 Inlining와 같은 최적화를 수행한다. 이는 자주 호출되는 작은 용량의 메서드를 호출하지 않고, 해당 메서드의 코드를 직접 호출한 위치에 삽입하여 메서드 호출 오버헤드를 줄일수있다. 하지만 Reflection을 사용하면 호출할 메서드의 코드가 어디있는지 모르기 때문에 Inlining 등의 최적화가 어렵거나 불가능해져 성능상 손해를 본다.**

이러한 단점들 때문에 **정말 필요한 곳에만 리플렉션을 한정적으로 사용**해야한다. 일반적으로 라이브러리나 프레임 워크를 개발할 때 사용된다. 애플리케이션 전반에 여러 부분에서 공통적으로 필요한 로직을 적용하기 위해서이다. 그외에는 리플렉션을 사용할일이 거의 없을것이다. 이 주제도 어떻게 스프링에서 트랜잭션을 시작할때마다 EntityManager 객체를 새로 생성해서 주입하는지 궁금해서 여기까지 왔다.

---

## Spring과 JPA의 EntityManager 구현체의 생명주기 관리

이로써 스프링 프레임워크에서 EntityManager 객체를 직접 주입하는 것이 아니라, **EntityManager 객체를 감싸는 프록시 객체를 주입한다는 것을 알수 있다.** 이 프록시 객체는 실제 EntityManager의 동작을 제어하여, 필요할 때마다 새로운 EntityManager 객체 생성하고 사용하도록 한다.

그래서 EntityManager 구현체를 사용하는 Repository 객체(데이터 접근 객체)에 프록시 객체를 주입하기 때문에, EntityManager 구현체를 동적으로 생성하고 주입하는 것처럼 사용할 수 있는 것이다.

스프링 프레임워크에서 JPA와의 통합을 지원하는 org.springframework.orm.jpa 패키지가 있다. Spring 기반의 애플리케이션에서 JPA를 더욱 쉽게 사용할 수 있도록 다양한 유틸리티 클래스와 기능을 제공한다. 특히, Spring의 트랜잭션 관리 기능과 JPA를 결합하여 개발자가 JPA를 사용하는 데 필요한 반복적인 작업을 줄여준다.

아래의 코드는 앞서 말한 패키지에 SharedEntityManagerCreator 클래스의 createSharedEntityManager 메서드이다. EntityManager 구현체의 프록시 객체를 생성을 수행하고 있음을 확인할 수 있다.

```java
package org.springframework.orm.jpa;  

public abstract class SharedEntityManagerCreator {
    public static EntityManager createSharedEntityManager(EntityManagerFactory emf, @Nullable Map<?, ?> properties, boolean synchronizedWithTransaction, Class<?>... entityManagerInterfaces) {  
        ClassLoader cl = null;  
        if (emf instanceof EntityManagerFactoryInfo emfInfo) {  
            cl = emfInfo.getBeanClassLoader();  
        }  

        Class<?>[] ifcs = new Class[entityManagerInterfaces.length + 1];  
        System.arraycopy(entityManagerInterfaces, 0, ifcs, 0, entityManagerInterfaces.length);  
        ifcs[entityManagerInterfaces.length] = EntityManagerProxy.class;  
        return (EntityManager)Proxy.newProxyInstance(cl != null ? cl : SharedEntityManagerCreator.class.getClassLoader(), ifcs, new SharedEntityManagerInvocationHandler(emf, properties, synchronizedWithTransaction));  
    }
}
```

그리고 스프링에서는 빈을 정의하는 구성 클래스(@Configuration)에서 @PersistenceContext 애노테이션을 사용하여 EntityManager 프록시 구현체를 주입할 때, EntityManager 구현체 대신 프록시 객체가 주입된다. 이 프록시 객체는 트랜잭션 스코프 내에서 동작하며, EntityManager 구현체의 동작을 제어한다.

```java
@Configuration  
public class SpringConfig {  

    // 생략가능  
    @PersistenceContext 
    private EntityManager entityManager;  

    @Autowired  
    public SpringConfig(EntityManager entityManager) {  
        this.entityManager = entityManager;  
        System.out.println(entityManager.getClass().getSimpleName());
    }  

    @Bean  
    public MemberService memberService() {  
        return new MemberService(memberRepository());  
    }  

    @Bean  
    public MemberRepository memberRepository() {  
        return new JpaMemberRepository(entityManager);  
    }  
}
```

실제로 주입된 entityManager 객체의 타입을 출력해보면, 아래와 같이 $Proxy101으로 출력된다. 

![image6](/assets/img/posts/69/06.png)

이러한 방식으로 스프링은 트랜잭션의 시작과 종료 시점에 따라 EntityManager 구현체를 관리할 수 있다. 프록시 객체는 트랜잭션 경계에서 EntityManager 구현체의 생명주기를 관리하기 위해 사용된다. 트랜잭션이 시작될 때 프록시 객체가 실제 EntityManager 구현체를 생성하고, 트랜잭션이 종료될 때 이를 닫는다. 이를 통해 개발자는 트랜잭션 스코프내에서 EntityManager 구현체의 생명주기 관리를 코드에 직접적으로 구현할 필요 없이 간결하게 데이터베이스 작업을 수행할 수 있다.
