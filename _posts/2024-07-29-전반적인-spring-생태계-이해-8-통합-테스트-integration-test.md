---
title: "전반적인 Spring 생태계 이해 (8) - 통합 테스트 (Integration Test)"
date: 2024-07-29 23:09:53 +0900
categories: ["Spring"]
tags: ["Integration Test", "rollback", "transaction", "unit test"]
render_with_liquid: false
thumbnail: /assets/img/posts/65/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-8-%ED%86%B5%ED%95%A9-%ED%85%8C%EC%8A%A4%ED%8A%B8-Integration-Test"
---

[전반적인 Spring 생태계 이해 (7) - JDBC Template를 통한 중복 제거](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-7-JDBC-Template%EB%A5%BC-%ED%86%B5%ED%95%9C-%EC%A4%91%EB%B3%B5-%EC%A0%9C%EA%B1%B0) 글에서 순수 JDBC 사용에 이어서 JDBC Template을 사용하여 중복을 제거하였다. 이제 자바 애플리케이션에서 DB 접근 로직까지 작성을 완료했으므로, 애플리케이션과 DB까지 연동하여 테스트를 수행하는 통합 테스트 (Integration Test)을 해볼것이다.

---

## Integration Test란?

일반적으로 통합 테스트(Integration Test)는 애플리케이션과 DB까지 연동하여 테스트를 수행하는 것을 말한다.

스프링 기반의 애플리케이션에서 통합 테스트는 스프링 IoC 컨테이너를 로드해서 애플리케이션과 DB 연동까지 테스트를 하는 것을 의미한다.

스프링 부트를 사용하여 통합 테스트를 수행하면, 테스트 환경에서 스프링 컨테이너가 메모리에 로드 및 실행되어, 서버 애플리케이션에서 DB로 요청한 작업까지도 테스트가 가능하다.

**일반적으로 통합 테스트시 대비하여 운영 DB외에 테스트 전용 DB를 구축해놓는다.** 간단하게는 이처럼 로컬 PC의 DB를 사용할 수도 있다.

---

## Integration Test 작성

이전까지 작성했던 코드는 순수한 자바로 작성한 테스트 코드이다. 이러한 순수 자바 코드로는 통합 테스트는 불가하다. application.properties 파일에서 입력한 DB 접속 정보를 포함한 DB 커넥션 정보를 스프링 부트가 가지고 있기 때문에 DB와 연동해서 테스트는 하지 못하였다. 그래서 스프링과 테스트 코드를 엮어서 실행하도록 변경하였다.

```java
package com.hello_spring.hello_spring.service;  

import com.hello_spring.hello_spring.domain.Member;  
import com.hello_spring.hello_spring.repository.MemberRepository;  
import com.hello_spring.hello_spring.repository.MemoryMemberRepository;  
import org.junit.jupiter.api.AfterEach;  
import org.junit.jupiter.api.BeforeEach;  
import org.junit.jupiter.api.Test;  
import org.springframework.beans.factory.annotation.Autowired;  
import org.springframework.boot.test.context.SpringBootTest;  
import org.springframework.transaction.annotation.Transactional;  

import static org.assertj.core.api.Assertions.assertThat;  
import static org.junit.jupiter.api.Assertions.assertThrows;  

@SpringBootTest 
@Transactional 
class MemberServiceIntegrationTest {  

    // 다릌 클래스에서 테스트 클래스에 대한 의존성 없이, 테스트 코드각 독립적으로 실행하므로 간편하게 필드 주입  
    @Autowired MemberService memberService;  
    @Autowired  MemberRepository memberRepository; // 빈 구성 파일에서 생성하는 빈의 타입만 의존성 주입 가능  

    @Test  
    void join() {  
        // given (주어진 상황)  
        Member member = new Member();  
        member.setName("spring");  

        // when (검증 할 메서드를 실행했을때)  
        Long resultId = memberService.join(member);  

        // then (그러면 결과가 이렇게 나와야돼)  
        Member findedMember = memberService.findOne(resultId).get();  
        assertThat(resultId).isEqualTo(findedMember.getId()); //  
    }  

    @Test  
    void duplicatedMemberException() {  
        // given (주어진 상황)  
        Member member1 = new Member();  
        Member member2 = new Member();  

        member1.setName("john");  
        member2.setName("john");  

        memberService.join(member1);  

        assertThrows(IllegalStateException.class, () -> memberService.join(member2));  
    }  
}
```

@SpringBootTest: 스프링 부트 애플리케이션 통합 테스트 지정 (스프링 컨테이너와 테스트 함께 실행) @Transactional: 각 테스트 케이스 마다 트랜잭션을 시작하고 테스트 완료 후에 롤백 수행하여 DB 변경 사항이 반영되지 않는다. 이를 통해, 각 테스트 케이스마다 독립적으로 수행되면 반복적으로 테스트 코드를 실행할 수 있다.

이미 H2 데이터베이스에서 member 객체의 name과 중복되는 데이터가 존재했어서, AssertionError 에러를 에러가 발생하였다. 

![image1](/assets/img/posts/65/01.png)

다음 sql문으로 H2 DB member 테이블 삭제 후 다시 join 테스트 코드 실행하면 정상적으로 수행된다.

```sql
delete from member;
```

이전의 순수 자바 테스트 코드를 실행했을때와 다르게, Spring Boot 애플리케이션의 컨텍스트가 실행되고 테스트 코드도 실행되는 것을 볼수있다. @SpringBootTest으로 지정하여 스프링 컨테이너가 메모리에 로드되어 빈 구성 파일(@Configration)에서 생성한 빈을 의존성 주입해주고 통합 테스트를 실행시키는 것이다. 

![image2](/assets/img/posts/65/02.png)

**이전에 통합 테스트에 실패하였을때는, 날린 쿼리에서 DB에 중복된 데이터가 존재하였기 때문이다. 그러면 테스트 코드 실행으로 DB에 삽입된 데이터가 누적되면, 테스트 코드를 실행시마다 시나리오가 변경되어 테스트 코드를 반복적으로 실행할 수 없다.**

#### 반복적인 DB 변경 테스트를 위한 트랜잭션 롤백

**그리하여 테스트 코드는 반복적으로 실행할 수 있어야하므로, 테스트 코드가 실행되어 변경된 DB작업을 원상 복구가 필요하다. 이를 위해, @AfterEach를 지정해서 트랜잭션을 시작하고 테스트 케이스 실행 완료마다 DB를 커밋(Commit) 하지 않고 롤백(Rollback)하여 DB 변경 사항을 반영시키지 않도록 할수 있다. 이것을 @Transactional 지정하면, 이 과정을 스프링이 자동으로 수행해준다. @Transactional 지정하게 되면 테스트 케이스 실행 완료 후 커밋되어 DB에 변경사항이 반영된다.**

#### Integration Test의 단점

**순수 자바로 실행한 테스트 코드는 JVM에서 바로 실행되고 종료되서 테스트 실행 시간이 매우 빠르다. 그러나 스프링 부트를 사용한 통합 테스트는 스프링 컨테이너가 메모리에 로드하므로 시간이 오래걸린다. 게다가 테스트 케이스가 많아 질수록 의존관계인 빈들이 많아져서 로드 시간은 증가하게된다. 그리고 데이터베이스, 파일 시스템, 네트워크 등 외부 리소스의 복잡한 초기화 작업은 시간이 오래걸린다. 통합 테스트는 외부 시스템(API, 데이터베이스, 메시징 시스템 등)과 상호작용할 수 있기 때문에, 네트워크 지연이나 외부 시스템의 응답 시간에 따라 테스트 실행 시간을 증가시키기도한다.**

#### Unit Test의 장점

**반면에, 순수 자바로만 실행하는 [유닛테스트](https://devjohnpark.tistory.com/entry/%EC%A0%84%EB%B0%98%EC%A0%81%EC%9D%B8-Spring-%EC%83%9D%ED%83%9C%EA%B3%84-%EC%9D%B4%ED%95%B4-7-JDBC-Template%EB%A5%BC-%ED%86%B5%ED%95%9C-%EC%A4%91%EB%B3%B5-%EC%A0%9C%EA%B1%B0)는 최소 단위로 테스트 케이스를 쪼개서 한다. 그러므로 테스트 속도가 매우 빠르고 테스트 실패시에 디버깅이 쉬워진다. 그리고 유닛 테스트는 다른 코드나 외부 시스템( 데이터베이스, 네트워크)에 의존하지 않아서 독립적으로 실행되며, 이는 테스트가 실패할 경우 문제를 쉽게 추적하고 해결할 수 있게 해준다. 그리하여 유닛테스트를 잘 짜야하며, 테스트를 하는데 스프링 컨테이너의 로드가 필요한 상황이라면 테스트 설계가 잘못될 확률이 높다.**

---

**참고**

- 김영한 스프링 입문 - 코드로 배우는 스프링 부트, 웹 MVC, DB 접근 기술
