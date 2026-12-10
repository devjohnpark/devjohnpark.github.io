---
title: "[Tomcat] Coyote부터 Catlina까지 동작 흐름과 원리"
date: 2026-07-26 22:57:35 +0900
categories: ["Spring"]
render_with_liquid: false
thumbnail: /assets/img/posts/182/01.png
tistory_url: "https://devjohnpark.tistory.com/entry/Tomcat%EC%9D%98-Coyote%EB%B6%80%ED%84%B0-Catlina%EA%B9%8C%EC%A7%80-%EB%8F%99%EC%9E%91-%ED%9D%90%EB%A6%84%EA%B3%BC-%EC%9B%90%EB%A6%AC-Spring%EA%B3%BC%EC%9D%98-%EC%A0%91%EC%A0%90"
---

## 전체 아키텍처: Coyote와 Catlina 2개의 레이어

Tomcat의 요청 처리는 크게 **2개의 레이어**, 네트워크/프로콜 처리(Coyote)와 서블릿 컨테이너(Catalina)로 나뉜다.  
![Coyote와 Catalina 2계층 구조](/assets/img/posts/182/01.png)

요청을 처리하기 위해서는 네트워크단의 처리와 애플리케이션단의 처리가 필요하다.

네트워크 처리는 특정 프로토콜(HTTP/1.1, HTTP2.0)에 종속된다. 그러나 서버 개발자에게 특정 프로토콜에 상관없이 비지니스 로직만 집중할수 있도록 공통으로 처리할수있도록 제공해야한다.

따라서 **특정 프로토콜에 종속되는 저수준의 네트워크 처리**와 **개발자에게 제공하는 고수준의 서블릿**을 두 계층으로 나눈것이다.

### Coyote에서 Catailna까지 주요 작업 흐름

실제 다음 플로우로 요청이 처리된다. `coyote.http11.Http11Processor`은 요청을 처리하는 객체이며 `catalina.connector.CoyoteAdapter`을 거쳐서 고수준의 서블릿 컨테이너(`Engine` ~ `Wrapper`)로 요청 처리 주체가 넘어가게된다.

```
Http11Processor.service()
  └─ CoyoteAdapter.service()
       ├─ connector.getService().getMapper().map(decodedURI, ...)  
       └─ connector.getService().getContainer().getPipeline().getFirst().invoke()
            └─ StandardEngineValve
                 └─ StandardHostValve
                      └─ StandardContextValve 
                           └─ StandardWrapperValve
                                └─ ApplicationFilterChain.doFilter()
                                     ├─ Filter1.doFilter(req,res,chain)
                                     ├─ Filter2 ...
                                     └─ servlet.service(req, res)
```

실제 Tomcat 코드를 살펴보면 아래의 로직으로 진행된다. 코드는 가시성을 위해 실제 코드의 핵심만 간략화했다.

#### 1. `Http11Processor.service()`: `CoyoteAdapter`을 통해 저수준의 요청을 고수준으로 위임

```java
// Http11Processor.java
// 저수준 요청을 Catalina로 전달
getAdapter().service(request, response);   
```

#### 2. `CoyoteAdapter.service()`: 고수준 요청/응답 객체로 변환 + URL 매핑 + Engine 파이프라인 진입

```java
// CoyoteAdapter.java

// 저수준 요청/응답 객체를 고수준 요청/응답 객체로 변환
request = connector.createRequest(req);  
response = connector.createResponse(res);

// URL: http://localhost/order/12
// URL을 매핑시켜 Host(localhost), Context(/order), Wrapper(OrderServlet) 결정
connector.getService().getMapper().map(serverName, decodedURI, ...);  

// 서블릿 컨테이너인 Engine으로 실행 주체 위임
connector.getService().getContainer().getPipeline().getFirst().invoke(request, response); 
```

#### 3. `StandardEngineValve`: 매핑된 `Host`로 위임

```java
// StandardEngineValve.java
public void invoke(Request request, Response response) {
    // localhost
    Host host = request.getHost(); 

    // Host 파이프라인으로 위임
    host.getPipeline().getFirst().invoke(request, response);  
}
```

#### 4. `StandardHostValve`: 매핑된 `Context`로 위임

```java
// StandardHostValve.java
public void invoke(Request request, Response response) {
    // order
    Context context = request.getContext(); 

    // Context 파이프라인으로 위임
    context.getPipeline().getFirst().invoke(request, response);
}
```

#### 5. `StandardContextValve`: `Wrapper` 위임

```java
// StandardContextValve.java
public void invoke(Request request, Response response) {
    // OrderServlet를 감싼 Wrapper
    Wrapper wrapper = request.getWrapper(); 

    // Wrapper 파이프라인으로 위임
    wrapper.getPipeline().getFirst().invoke(request, response);
}
```

#### 6. `StandardWrapperValve`: 서블릿 확보 + 필터체인 생성/실행

서블릿 인스턴스는 한번 로드되면 캐싱되어 사용된다.

```java
// StandardWrapperValve.java
public void invoke(Request request, Response response) {
    Servlet servlet = wrapper.allocate(); 

    // OrderServlet 접근 전 펄터링을 위한 필터 체인 생성
    ApplicationFilterChain filterChain =
        ApplicationFilterFactory.createFilterChain(request, wrapper, servlet); 

    // OrderServlet 접근 전 필터링 후 실행
    filterChain.doFilter(request.getRequest(), response.getResponse());

    wrapper.deallocate(servlet); 
}
```

- `allocate()`: 서블릿 인스턴스 참조 카운트 증가
- `deallocate()`: 서블릿 인스턴스 참조 카운트 감소

> 서블릿 인스턴스 참조 카운트를 하는 이유?

- 서블릿 인스턴스를 언로드(`Servlet.destroy()`)해야 할 때, 이 인스턴스가 실행 중인 다른 스레드가 있는지 안전하게 판단 할수있다. 만일, 카운터가 0이 아니면 `destroy()` 호출을 미루고 기다린다.
- 서블릿 인스턴스를 몇번 호출되었는지 계산하므로 자주 사용되는 API인지 판단할수있다.

#### 7. `ApplicationFilterChain.doFilter()`: 등록된 필터들을 모두 순회 후 서블릿 실행

```java
// ApplicationFilterChain.java
public void doFilter(ServletRequest request, ServletResponse response) {
    if (pos < n) {
        filters[pos++].getFilter().doFilter(request, response, this);  // 다음 필터 실행
        return;
    }
    servlet.service(request, response); // 필터 소진시 서블릿 실행
}
```

### Coyote의 주요 작업 흐름

저수준의 네트워크(프로토콜) 처리 계층인 Coyote는 크게 아래처럼 4단계의 작업을 나눌수있다.

1. ProtocolHandler: 특정 프로토콜에 맞게 요청을 처리하도록 핸들링한다.
2. Protocol: 특정 포트/프로콜콜에 맞는 요청 처리자에 위임한다.
3. Endpoint: 요청을 네트워크 단위에서 애플리케이션 처리 단위로 변환한다.
4. Processor: TCP 소켓과 애플리케이션간에 I/O를 위해 HTTP 파싱과 직렬화해서 요청을 처리한다.
   - 파싱(Parsing): 요청을 읽을 때, 바이트 스트림에서 구조화된 객체로
   - 직렬화(Serialization): 응답을 보낼 때, 구조화된 객체에서 바이트 스트림으로

### Coyote에서 Catailna 사이의 주요 연결 작업 흐름

다음은 Catalina의 구조이며, 서블릿 컨테이너 파이프라인(Egine ~ Context) 이전에 Service와 Connector가 객체가 더 있다. `CoyoteAdapter`와 `Connector` 객체는 `catalina.connector` 패키지에 포함된다.  
![image2](/assets/img/posts/2026-07-26-tomcat-coyote부터-catlina까지-동작-흐름과-원리/wWxPOaP.png)

1. `Service`: `Connector`들과 서블릿 컨테이너의 엔진인 `Engine`을 묶고 라이프사이클을 관리하는 서비스이다. 하나의 `Service`가 AJP, HTTP, HTTPS(SSL) 등 여러 프로토콜을 동시에 열어 같은 `Engine`을 공유시킬 수 있으므로 `Connector` 객체는 배열로 저장된다.
2. `Connector`: 어떤 포트/프로토콜로 받을지 설정되며, Service를 들고 있어서 저수준의 요청을 서블렛 컨테이너로 위임되어 서블렛 컨테이너에 도달할수있다.
3. `CoyoteAdapter`: coyote의 저수준을 고수준 요청/응답 변환, URL 매핑 트리거, 요청 처리 실행 주체를 서블릿 컨테이너로 넘긴다. `Connector` 객체를 통해 `Service`에 접근해서 `Engine`을 호출한다.

### Catalina의 주요 작업 흐름

Catalina는 개발자가 공통으로 처리 가능한 구조를 제공하는 고수준의 계층이다. 핵심은 서블릿 컨테이나 부르는 4단계의 계층형 컨테이너(`Engine` -> `Host` -> `Context` -> `Wrapper`)으로 처리된다.

1. `Engine`: 하나의 서블렛 컨테이너의 엔진이며, 여러 가상 `Host`들을 자식으로 가지는 컨테이너
2. `Host`: 하나의 가상 호스트(도메인)이며, 여러 `Context`들을 자식으로 가지는 컨테이너
3. `Context`: 하나의 웹 애플리케이션이며, 여러 서블릿중에서 URL에 맞게 매핑시키는 컨테이너
4. `Wrapper`: 하나의 서블릿과 필터체인을 감싸며, 서블릿 인스턴스를 생명주기를 관리하고 서블릿에 대한 필터 체인으로 필터링 후 실행시키는 컨테이너

> 왜 계층형 컨테이너를 착안했을까?

"이 요청을 어디로 보낼 것인가?"에 대한 문제를 풀고했기 때문이다.

HTTP 요청은 Host 헤더 + URL 경로로 구성된다. 이 문제는 "어느 도메인(`Host`)? -> 어느 웹앱(`Context`)? -> 어느 서블릿(`Wrapper`)?" 으로 이어진다.

예시를 들자면, `http://www.shop.com/order/history` 요청이 들어왔을 때 URL 매핑은 다음 파이프라인으로 처리된다.

```http
GET /order/history HTTP/1.1
Host: www.shop.com
```

1. `CoyoteAdapter`: URL 매핑 트리거 후 `www.shop.com`으로 Host 결정, `/order`로 Context 결정, 나머지 경로 `/history`로 Wrapper(OrderHistoryServlet) 결정
2. `Engine`: 이미 결정된 Host(`www.shop.com`)를 조회 후 파이프라인으로 위임
3. `Host`: 이미 결정된 Context(`/order`)를 조회 후 파이프라인으로 위임
4. `Context`: 나머지 경로(`/history`)와 일치하는 Wrapper(OrderHistoryServlet) 조회 후 위임
5. `Wrapper`: OrderHistoryServlet 서블릿 접근에 대한 필터링 후 실행

```
Engine: 서버 전체
│
├── Host: www.shop.com 
│   │
│   ├── Context: /order
│   │   ├── Wrapper: OrderServlet (url-pattern "")
│   │   └── Wrapper: OrderHistoryServlet (url-pattern "/history") 
│   │
│   └── Context: /member 
│       ├── Wrapper: MemberServlet (url-pattern "")
│       └── Wrapper: MemberProfileServlet (url-pattern "/profile")
│
└── Host: www.admin.shop.com
    │
    └── Context: /dashboard
        ├── Wrapper: AdminDashboardServlet
        └── Wrapper: UserManageServlet
```

| 분기 | 무엇이 여러 개로 갈라지는가 |
| --- | --- |
| 1. `Engine -> Host` | 한 서버가 `www.shop.com`, `www.admin.shop.com` 등 **여러 도메인**으로 갈라짐 |
| 2. `Host -> Context` | 한 도메인이 `/order`, `/member` 등 **여러 웹앱**으로 갈라짐 |
| 3. `Context -> Wrapper` | 한 웹앱이 `OrderServlet`, `OrderHistoryServlet` 등 **여러 서블릿**으로 갈라짐 |
| 4. `Wrapper` | 더 이상 갈라지지 않음 (leaf, 자식 불가) |

---

## 2. 서블릿과 필터 체인 동작 원리

### 1. StandardWrapperValve: ApplicationFilterChain 조립

요청이 서블릿 컨테이너 파이프라인을 거쳐, 요청에 매핑되는 서블릿과 필터 체인을 감싼 마지막 Valve인 `StandardWrapperValve`에 도달한다.

```java
// StandardWrapperValve.java 
public void invoke(Request request, Response response) {
    // 요창에 매핑되는 서블릿 인스턴스 확보
    Servlet servlet = wrapper.allocate(); 

    // 해당 요청에 대한 매칭되는 모든 Filter + 최종 서블릿을 모아 체인 하나로 조립
    ApplicationFilterChain filterChain =
            ApplicationFilterFactory.createFilterChain(request, wrapper, servlet);

    // 필터 순회 후 서블릿 실행
    filterChain.doFilter(request, response); 
}
```

### 2. ApplicationFilterChain 필터링 후 서블릿 실행

Tomcat에서는 `FilterChain`을 구현한 `ApplicationFilterChain` 인스턴스만 생성한다. `Filter` 구현체는 개발자가 구현하는 쪽이다.

```java
public final class ApplicationFilterChain implements FilterChain {
    // jakarta.servlet.FilterChain: 컨테이너가 구현해서 각 Filter.doFilter()의 3번째 인자로 넘겨주는 인터페이스
    public void doFilter(ServletRequest request, ServletResponse response) {
        if (pos < n) {
            Filter filter = filters[pos++].getFilter();
            filter.doFilter(request, response, this); // this(체인 자신)를 다시 넘김
            return;
        }
        servlet.service(request, response);   // 필터를 다 소진하면 서블릿 실행
    }
}

// 개발자가 작성하는 Filter 구현체: chain.doFilter() 호출 여부/시점을 직접 제어
public class MyAuthFilter implements Filter {
    // jakarta.servlet.Filter: 개발자가 구현하는 인터페이스 메서드
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain) {
      if (!isAuthenticated(req)) {
          ((HttpServletResponse) res).sendError(401);
          return; // chain.doFilter()를 안 부르면 여기서 체인이 끊김
      }
      chain.doFilter(req, res); // 통과시켜야 다음 필터/서블릿으로 진행
    }
}
```

1. 각 `Filter.doFilter(req, res, chain)` 내부에서 개발자가 `chain.doFilter(req, res)`를 호출하면, 그게 다시 이 `ApplicationFilterChain.doFilter()`로 재진입하면서 `pos`가 하나씩 증가해서 다음 필터로 넘어간다.
2. 필터들을 재귀 호출로 순회해서 `pos == n`(필터를 모두 소진)이 되는 순간 `servlet.service(request, response)`가 호출되어 실제 서블릿 로직이 실행된다.
3. 개발자가 `chain.doFilter()`를 호출하지 않으면 체인이 거기서 멈추고 서블릿까지 도달하지 않는다.

> 왜 이렇게 설계했는가? 이게 서블릿 필터 스펙의 핵심 설계인 Chain of Responsibility 패턴이다.

해당 패턴으로 `ApplicationFilterChain.doFilter()`가 각 `Filter.doFilter(req,res,chain)`를 호출하지만, 그 다음 단계로 넘어갈지(`chain.doFilter()` 호출 여부)는 필터를 작성한 개발자 코드가 결정할수있게된다.

그러면 인증 실패, 권한 없음, 캐시 히트 등의 이유로 `chain.doFilter()`를 호출하지 않으면, 요청이 다음 필터나 서블릿(`servlet.service()`)까지 도달하지 못하고 거기서 응답이 끝내도록 할수있다.

또한 로깅/트랜잭션 시작처럼 `chain.doFilter()` 호출 전후로 코드를 감싸면, 전처리/후처리 (AOP스러운 패턴) 구현 가능하다.

### 3. 스프링에서의 서블릿과 필터체인 동작 흐름

![image3](/assets/img/posts/2026-07-26-tomcat-coyote부터-catlina까지-동작-흐름과-원리/i3v88Do.png)

> Spring에서는 서블릿을 어떻게 사용할까?

Spring MVC에서는 `DispatcherServlet` 하나가 `/`에 매핑되어 모든 요청을 받는다(Front Controller 패턴). 다만 `DispatcherServlet`이 직접 컨트롤러를 찾아 실행하는 게 아니라, `HandlerMapping`에게 위임해 요청 URL에 매칭되는 컨트롤러 메서드를 조회하고, `HandlerAdapter`에게 위임해 그 메서드를 실제로 호출한다.

> 스프링에서는 필터 체인을 어떻게 사용할까?

`DelegatingFilterProxy`는 톰캣 체인 안에 Filter 하나로 등록되어 `FilterChainProxy`(Spring 빈)에게 처리를 위임하고,`FilterChainProxy`가 내부적으로 `VirtualFilterChain` 패턴을 통해 매칭된 `SecurityFilterChain`의 필터 목록을 한 번 더 순회한다. 이를 통해 필터 체인의 실질적인 구성과 제어는 톰캣이 아닌 Spring이 갖게 된다.
