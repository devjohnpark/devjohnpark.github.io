---
title: "전반적인 Spring 생태계 이해 (2) - 유닛  테스트(Unit Test)"
date: 2024-07-29 21:23:02 +0900
categories: ["Spring"]
tags: ["Repository", "TDD", "gradle", "service", "unit test"]
render_with_liquid: false
thumbnail: /assets/img/posts/58/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-2-%EC%9C%A0%EB%8B%9B-%ED%85%8C%EC%8A%A4%ED%8A%B8Unit-Test"
---

이전의 [전반적인 Spring 생태계 이해 (1) - 웹 애플리케이션 계층](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-1-%EC%9B%B9-%EC%95%A0%ED%94%8C%EB%A6%AC%EC%BC%80%EC%9D%B4%EC%85%98-%EA%B3%84%EC%B8%B5-%EA%B5%AC%ED%98%84)에서 구현한 Repository와 Service를 구현했던 코드를 검증하기 위한 유닛 테스트 코드를 작성할 것이다.

---

## Repository 테스트 코드 구현

**개발한 코드가 정상적으로 동작하는지 확인이 필요하다. 간단한 방법은 개발한 기능을 실행해서 테스트 할 때 main 메서드를 통해서 실행하거나, 웹 애플리케이션의 컨트롤러를 통해 클라이언트의 요청을 처리하여 해당 기능을 실행한다.**

**하지만 이러한 방법은 준비하고 실행하는데 오래 걸려서 반복 실행이 어렵다. 그리고 여러 테스트를 한번 에 실행하기 어렵다는 단점이 있다. Java에서는 일반적으로 JUnit이라는 프레임워크로 작성한 테스트 코드를 실행해서 이러한 문제를 해결한다.**

위에서 MemoryMemberRepository 클래스의 메서드가 정상 동작하는지 테스트하는 클래스 MemoryMemberRepositoryTest를 구현한다.

```java
package com.hello_spring.hello_spring.repository;  

import com.hello_spring.hello_spring.domain.Member;  
import org.assertj.core.api.Assertions;  
import org.junit.jupiter.api.AfterEach;  
import org.junit.jupiter.api.Test;  

import java.util.List;  
import java.util.Optional;  

class MemoryMemberRepositoryTest {  

    MemoryMemberRepository memberRepository = new MemoryMemberRepository();  

    @Test  
    public void save() {  
        Member member = new Member();  
        member.setName("spring");  

        memberRepository.save(member);  

        memberRepository.findById(member.getId())  
                .ifPresent(foundMember -> {  
            Assertions.assertThat(foundMember).isEqualTo(member);  
        });
    }  

    @Test  
    public void findByName() {  
        Member member1 = new Member();  
        member1.setName("spring1");  
        memberRepository.save(member1);  

        Member member2 = new Member();  
        member2.setName("spring2");  
        memberRepository.save(member2);  

        Member result = memberRepository.findByName(member1.getName()).get();  
        Assertions.assertThat(result).isEqualTo(member1);
    }  

    @Test  
    public void findAll() {  
        Member member1 = new Member();  
        member1.setName("spring1");  
        memberRepository.save(member1);  

        Member member2 = new Member();  
        member2.setName("spring2");  
        memberRepository.save(member2);  

        List<Member> result = memberRepository.findAll();  
        Assertions.assertThat(result.size()).isEqualTo(2);  
    }  
}
```

#### 유닛 테스트(Unit Test) 코드 작성과 실행 결과

**junit 프레임워크의 api를 사용하여 @Test키워드를 붙여, 테스트할 리포지토리(Repository)의 메서드와 동일한 테스트 메서드 정의한다.**

**유닛 테스트(Unit Test)란, 프로그램에서 가장 작게 테스트 가능한 범위인 메서드 단위로 독립적으로 검증하는 테스트를 말한다. 이렇게 메서드 단위의 테스트를 테스트 케이스라고 한다.**

**테스트 코드의 로직은 특별한 것이 아니라, main 메서드에서 테스트를 위해 로직을 작성한는 것과 비슷하다.**

**각 테스트 케이스의 로직은 input 후에 테스트할 객체의 메서드를 실행시킨 output이 정상 작동했을경우의 기대값과 일치하는지 검증하는 것이다.**

```java
@Test  
public void save() {  
    // input할 객체
    Member member = new Member();  
    member.setName("spring");  

    // 테스트할 객체의 메서드 실행
    memberRepository.save(member);  

    // output 검증
    Member result = memberRepository.findMemberById(member.getId()).get();  
    Assertions.assertThat(result).isEqualTo(member);  
}
```

위의 테스트 코드 save()에서 Member 객체를 생성하여 멤버 변수를 변경한 것을, save 메서드의 인자값으로 input한 후에, 이 output 값인 result을 가져와서 assertThat 메서드로 기대값 member와 일치하는지 비교한다.

**테스트 케이스 검증으로 출력문을 사용하면 서버 실행시에 매번 볼수 없다. 그러므로 예상대로 동작하지 않으면 에러를 뱉어내서 즉각 프로그램을 종료하도록 해야한다. java에서는 이러한 상황에서 AssertionError 타입의 에러를 제공한다. 이 에러를 반환하는 java 진영의 테스트 관련 프레임워크나 라이브러리에 구현되어 있는 assert 관련 메서드를 쓸수 있다. assert 는 "~이 되야한다" 라는 주장한다는 뜻이며, "코드의 논리가 예상한 대로 작동해야한다" 라는것을 의미한다. 그래서 assert 관련 메서드로 테스트 코드에서 로직으로 수행한 결과값과 기대값을 일치하는지 확인하여, 일치하면 넘어가고 불일치하면 AssertionError 에러를 반환한다.**

위의 코드에서는 assertj 라이브러리의 Assertions 객체의 assertThat 메서드를 사용하였다. 기대값인 Expected와 실제값 Actual이 달라서 에러가 발생하는 것을 볼수 있으며, 어느 테스트 코드에서 에러가 발생했는지도 알수 있다. 

![image1](/assets/img/posts/58/01.png)

기대값인 Expected와 실제값 Actual이 같아 예상대로 동작하면, intellij 왼쪽에 체크가 된다. 

![image2](/assets/img/posts/58/02.png)

#### 빌드 툴에서 테스트 케이스 실패

**실무에서는 빌드 툴에서 테스트 케이스가 통과 되지못하면 빌드를 실패가 되고, 다음 단계인 패키징과 배포를 하지 못하도록한다. 이를 통해 코드의 품질을 유지하고, 버그가 포함된 코드가 서버 리포지토리에 배포되거나 병합되는 것을 방지할 수 있다.**

Gradle로 빌드시에 테스트 케이스 통과 못하면 빌드 실패(BUILD FAILED)되는 것을 볼 수 있다. 

![image3](/assets/img/posts/58/03.png)

**빌드 후 패키징된 JAR 파일에는 테스트 코드가 포함되지 않는다. 테스트 코드는 배포 되기전에 에러를 검출하는 코드이기 때문이다.**

그리고 빌드 실패시에 test summary를 html 파일로도 볼수 있다. 

![image4](/assets/img/posts/58/04.png)

#### 각 테스트 케이스의 독립적인 실행의 필요성

**테스트를 클래스 단위로 실행할때는 테스트 케이스(메서드)의 실행 순서 보장은 안되기 때문에, 테스트할 객체의 데이터가 예상치 못한 값이 도출될수 있다. 그리고 테스트 케이스의 실행 순서를 떠나서 테스트 케이스 실행시마다 테스트에 사용되는 리포지터리의 멤버 변수에 저장되는 값이 달라지기 때문에, 테스트 케이스의 시나리오가 변경되어 잘못된 결과가 도출될수 있게된다.**

**그러므로 테스트 케이스의 실행이 완료될때마다, 테스트케이스 실행시에\ 변경되는 객체의 데이터를 비어주어, 각 테스트 케이스가 독립적으로 실행되어서 테스트가 올바르게 동작하도록해야한다.**

junit의 api에는 @AfterEach 키워드를 사용하여, 각 테스트 메서드를 실행을 마칠때마다 호출하는 메서드를 정의할 수 있다. 그리하여 테스트에서 변경되는 MemoryMemberRepository 객체의 멤버 변수를 테스트 메서드의 실행이 완료될때마다 클리어 해주었다.

```java
class MemoryMemberRepositoryTest {  
    MemoryMemberRepository memberRepository = new MemoryMemberRepository();

    // 각 테스트 코드 실행 종료시마다 실행됨
    @AfterEach  
    public void afterEach() {  
        // 리포지토리 객체의 멤버 변수 클리어  
        memberRepository.clearStore();  
    }  
}
```

#### 유닛 테스트의 장점

**유닛 테스는 프로그램 전체를 생행해서 테스트 하지 않고 테스트 코드만 실행시킬 수 있어 시간이 굉장히 단축된다. 그리하여 여러번 반복적으로 실행하기 쉽다.**

**테스트 케이스(메서드)를 하나씩만 실행할 수도 있지만, 테스트 클래스에 포함된 모든 메서드를 한번에 실행이 가능하다.** 

![image5](/assets/img/posts/58/05.png)

**게다가 패키지 단위로 실행시킬 수 있어서 수십 수백개의 테스트 클래스를 한번에 테스트를 할수도 있다.** 

![image6](/assets/img/posts/58/06.png)

#### 테스트 코드의 효과와 중요성

이렇게 junit을 사용하여, 유닛 테스트를 작성하고 실행하는 법에 대해서 간략하게 알아보았다.

**유닛 테스트는 코드의 품질을 높이고, 버그를 배포전 조기에 발견하여 안정적인 서버를 운영할 수 있게 한다. 또한 코드 리팩토링 시 유닛 테스트가 있으면 변경된 코드가 기존 기능을 제대로 유지하는지 검증할 수도 있다.**

이처럼 테스트 코드가 매우 중요하므로, 테스트 클래스를 작성 후에 구현 클래스를 작성하고 실행시켜 검증하는 개발 프로세스가 존재한다.이러한 방식을 테스트 주도 개발이라고 해서 TDD(Test Driven Development)이라고 한다. 테스트 코드를 처음 작성해봐서 아직은 와닿지 않는 말이긴하다. 위험한 일을 하기전에 안전수칙을 먼저 만들어 놓고 일을 진행하는 것과 비슷해보인다. 다만, 어떠한 기능을 수행하는 메서드의 에러가 발생할만한 모든 경우의 수를 검증하도록 테스트 코드를 작성하는 것은 동일할 것이다.

---

## Service 테스크 코드 구현

위에서 MemberService 클래스의 메서드가 정상 동작하는지 테스트하는 클래스 MemberServiceTest를 구현한다.

```java
package com.hello_spring.hello_spring.service;  

import com.hello_spring.hello_spring.domain.Member;  
import com.hello_spring.hello_spring.repository.MemberRepository;  
import com.hello_spring.hello_spring.repository.MemoryMemberRepository;  
import org.assertj.core.api.Assertions;  
import org.junit.jupiter.api.AfterEach;  
import org.junit.jupiter.api.BeforeEach;  
import org.junit.jupiter.api.Test;  

import java.util.Optional;  

// static import  
import static org.assertj.core.api.Assertions.*; // assertThat
import static org.junit.jupiter.api.Assertions.*; // assertThrow

class MemberServiceTest {  

    MemberService memberService = new MemberService();  
    MemoryMemberRepository memberRepository = new MemoryMemberRepository();  

    // 각 테스트 메서드 실행 후 실행하여 MemoryMemberRepository 객체의 멤버 변수 클리어  
    @AfterEach  
    public void afterEach() {  
        memberRepository.clearStore();  
    }  

    @Test  
    void join() {  
        // given (주어진 상황)  
        Member member = new Member();  
        member.setName("jun");  

        // when (검증 할 메서드를 실행했을때)  
        Long resultId = memberService.join(member);  

        // then (그러면 결과가 이렇게 나와야돼)  
        Member findedMember = memberService.findOne(resultId).get();  
        assertThat(resultId).isEqualTo(findedMember.getId()); //  
    }  

}
```

#### 정상적인 동작을 확인하는 테스트 코드 구현

테스트 코드를 짤때는 다음 세가지의 부분으로 나누어 짜는 것이 좋다. 보통 given(주어진 상황), when(검증 할 메서드를 실행했을때), then(그러면 결과가 이렇게 나와야돼) 이렇게 나누고 상황에 따라 조금씩 변형하면 된다.

```java
@Test  
void join() {  
    // given (주어진 상황)  
    Member member = new Member();  
    member.setName("jun");  

    // when (검증 할 메서드를 실행했을때)  
    Long resultId = memberService.join(member);  

    // then (그러면 결과가 이렇게 나와야돼)  
    Member findedMember = memberService.findOne(resultId).get();  
    assertThat(resultId).isEqualTo(findedMember.getId()); 
}
```

MemberService 클래스의 회원 가입 로직인 join 메서드 실행시에 validateDuplicatedMember 메서드가 호출되어 회원이 중복될 경우 IllegalStateException 예외가 발생할 수도 있다.

#### 예외 발생 테스트 코드 구현

**위에는 join메서드의 정상적인 동작을 확인하는 테스트 코드이다. 하지만 validateDuplicatedMember 메서드에서 예외가 정상적으로 발생되는지 확인하는 테스트 코드가 훨씬 더 중요하다. 지정한 예외가 발생하지 않고 다른 예외가 발생했다면, 예외가 처리되지 못하고 프로그램이 비정상 종료되기 때문이다. 따라서 예외를 일부러 발생시켜서 예상대로 지정한 예외가 발생하는지 테스트 코드를 짜야한다.**

먼저, 지정한 예외가 발생되었는지 확인하기위해서 try-catch문을 사용할 수 있다. 예외를 일부러 발생시키는 상황에서 try문에는 예외가 발생되는 메서드를 실행시키고, 어떤 예외도 발생되지 않을시에는 테스트 케이스 실패를 처리하는 메서드인 fail을 호출한다. 그리고 catch 문의 블럭 괄호 내에 선언된 참조변수의 타입으로 지정된 예외 설정한다. 그러면 지정된 예외 발생시 catch 문이 실행되고, 다른 예외 발생시 프로그램이 비정상 종료된다. 그러나 catch문에는 아무 코드도 작성하지 않거나, assertThat 메서드로 발생한 지정된 예외 객체의 메세지를 검증해서 일치한다면 패스하고 불일치하면 에러를 발생시킬수도 있다.

```java
@Test  
void duplicatedMemberException() {  
    // given (주어진 상황)  
    Member member1 = new Member();  
    Member member2 = new Member();  

    member1.setName("jun");  
    member2.setName("jun");  

    // when (검증 할 메서드를 실행했을때)  
    memberService.join(member1);  

    try {  
        memberService.join(member2); // 에외 발생  
        fail("An exception should occur."); // 예외 발생 안할시, 테스트 케이스 실패 처리되어 에러 발생  
    } catch (IllegalStateException e) {  // then (그러면 결과가 이렇게 나와야돼)
        // 작성하지 않아도됨 (발생한 지정된 예외 객체의 메세지가 일치하는지 검증해서 일치한다면 패스하고 불일치하면 출력)
        assertThat(e.getMessage()).isEqualTo("Already existing member.");  
    }
}
```

catch 문 내의 코드도 사실 필요가 없기 때문에, try-catch문을 사용하는 것 보다 junit 프레임워크의 assertThrows 메서드를 사용하는 것이 좋다.

**assertThrows 메서드는 발생해야될 예외와 해당 예외를 발생시킬 로직을 인자값으로 넣어서 예외가 일치하는지 검증할 수 있다. 그리고 예외 객체를 반환받을 수 있다.**

join 메서드를 타고 validateDuplicatedMember 메서드로 부터 발생하는 예외 객체의 타입은 IllegalStateException이다. 그러므로 아래의 코드에서는 발생해야될 예외는 IllegalStateException.class 이고, 해당 예외를 발생시킬 로직은 () -> memberService.join(member2)이다.

```java
@Test  
void duplicatedMemberException() {  
    // given (주어진 상황)  
    Member member1 = new Member();  
    Member member2 = new Member();  

    member1.setName("jun");  
    member2.setName("jun");  

    // when (검증 할 메서드를 실행했을때)  
    memberService.join(member1);  

    // then (그러면 결과가 이렇게 나와야돼)
    assertThrows(IllegalStateException.class, () -> memberService.join(member2)); 
}
```

**assertThrows 메서드는 지정된 예외 객체와 실제 발생한 예외 객체의 타입이 일치하지 않으면, AssertionError 에러가 발생된다.**

그리고 assertThrows 메서드로 부터 반환받는 예외 객체와 assertThat 메서드의 isEqualTo로 동일한 예외 메세지인지 검증도 가능하다.

```java
// 발생한 지정된 예외 객체의 메세지가 일치하는지 검증해서 일치한다면 패스하고 불일치하면 출력
IllegalStateException e = assertThrows(IllegalStateException.class, () -> memberService.join(member2)); 
assertThat(e.getMessage()).isEqualTo("Already existing member.");
```

#### 서로 다른 객체를 테스트하는 문제점

MemberServiceTest는 MemberService 클래스의 동작이 예상대로 동작하는지 테스트하는 클래스이다. 그런데 아래와 같이, 두 클래스에서 각각 다른 MemoryMemberRepository 객체를 참조하고 잇다.

```java
class MemberServiceTest {  

    MemberService memberService = new MemberService();  
    MemoryMemberRepository memberRepository = new MemoryMemberRepository(); 

    // 각 테스트 메서드 실행 후 실행하여 MemoryMemberRepository 객체의 멤버 변수 클리어  
    @AfterEach  
    public void afterEach() {  
        memberRepository.clearStore();  
    }  

    //...
}

public class MemberService {  
    private final MemberRepository memberRepository = new MemoryMemberRepository();

    // 회원 가입  
    public Long join(Member member) {  
        // 동일한 이름의 회원 중복 X        
        validateDuplicatedMember(member);  
        memberRepository.save(member);  
        return member.getId();  
    }  

    //...
}
```

**MemoryMemberRepository 클래스의 store 멤버 변수가 클래스 변수이라서 클래스 단위로 공유하지만, MemberService 클래스를 테스트 할 MemberServiceTest에서 서로 다른 객체를 참조하는 것은 테스트의 일관성이 없다.**

```java
public class MemoryMemberRepository implements MemberRepository {  
    public static Map<Long, Member> store = new HashMap<>(); // 회원 저장소  

    public void clearStore() {  
        store.clear();  
    }  
}
```

**따라서 MemberServiceTest와 MemberService 클래스에서 동일한 MemoryMemberRepository 객체를 참조하므로써, 데이터의 일관성이 보장된 테스트 코드가 수행되어야한다.**

MemberServiceTest 객체에서는 테스트 케이스가 독립적으로 실행하기 위해서, 테스트 실행마다 변경되는 MemoryMemberRepository 객체를 초기화하기 위해 MemoryMemberRepository 객체의 참조가 필요했다.

그리고 MemberService 객체는 Member 도메인 객체의 처리를 요청하기 위해MemoryMemberRepository 객체의 참조가 필요했다. **그러므로, MemberService 클래스의 생성자 매개변수로 MemoryMemberRepository 객체를 주입시켜주면된다.**

이렇게 클래스 외부에서 의존성을 주입 시키는 것을 [DI(Dependency Injection)](https://devjohnpark.tistory.com/entry/Java-DI-Dependency-Injection%EC%9D%98-%EC%9D%B4%ED%95%B4%EC%99%80-IoC-DIP-Factory-%ED%8C%A8%ED%84%B4)라고한다.

```java
class MemberServiceTest {  

    MemoryMemberRepository memberRepository = new MemoryMemberRepository();
    MemberService memberService = new MemberService(memberRepository);

    @AfterEach  
    public void afterEach() {  
        // 리포지토리 객체의 멤버 변수 클리어  
        memberRepository.clearStore();  
    }  
    ...
}
```

이로써, MemberService 객체에 저장된 MemoryMemberRepository 객체를 MemberServiceTest에서 참조하므로, MemberServiceTest와 MemberService 모두 동일한 MemoryMemberRepository 객체를 참조하게 된다.

**그러나 각 테스트 케이스가 실행될때마다, 객체의 상태가 변경될 수 있으므로 테스트 케이스 실행 전 마다 객체를 새로 생성하는 것이 좋다.**

junit 프레임워크의 api에는 @BeforeEach 키워드를 사용하여, 각 테스트 메서드를 실행을 전마다 호출하는 메서드를 정의할 수 있다. 이를 통해, 테스트 케이스 실행 전 마다 객체 새로 생성하여, 각 테스트의 독립적인 수행이 가능해졌다.

```java
class MemberServiceTest {  

    MemberService memberService;  
    MemoryMemberRepository memberRepository;  

    @BeforeEach  
    public void beforeEach() {  
        memberRepository = new MemoryMemberRepository();  
        memberService = new MemberService(memberRepository);  
    }  

    @AfterEach  
    public void afterEach() {  
        // 리포지토리 객체의 멤버 변수 클리어  
        memberRepository.clearStore();  
    }  
    ...
}
```

---

**참고**

- 김영한 스프링 입문 - 코드로 배우는 스프링 부트, 웹 MVC, DB 접근 기술
