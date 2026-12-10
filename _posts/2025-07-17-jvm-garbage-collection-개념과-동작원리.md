---
title: "[JVM] Garbage Collection 개념과 동작원리"
date: 2025-07-17 17:58:19 +0900
categories: ["Java", "JVM"]
tags: ["garbage collection"]
render_with_liquid: false
thumbnail: /assets/img/posts/105/thumb.png
description: "C나 C++로 작성하는 프로그램은 개발자가 직접 동적으로 할당된 메모리 영역에 대한 해제를 해줘야했다. 이렇게 런타임중에 할당한 메모리 영역을 사용하고 필요없어졌을때 정상해제가 안된다면, 메모리 누수가 발생해서 프로세스가 OS로부터 할당받은 메모리 영역이 고갈된다."
image: /assets/img/posts/105/thumb.png
---

## 개요

#### GC(Garbage Collection)는 왜 필요할까?

C나 C++로 작성하는 프로그램은 개발자가 직접 동적으로 할당된 메모리 영역에 대한 해제를 해줘야했다. 이렇게 런타임중에 할당한 메모리 영역을 사용하고 필요없어졌을때 정상해제가 안된다면, 메모리 누수가 발생해서 프로세스가 OS로부터 할당받은 메모리 영역이 고갈된다.

Java에서는 필요없게된 Heap 영역의 객체를 자동을 해제해주고 개발자는 로직 작성에만 신경쓸수 있도록 개발하였다. 이러한 작업을 수행하는 주체는 Garbage Collector라하며, 사용이 끝나 필요없는 쓰레기(garbage) 객체를 회수(collection)하는 작업이라서 GC(Garbage Collection)라고 부른다.

#### GC의 장점

- 개발자의 실수로인한 메모리 누수를 방지할수 있다.
- 해제된 메모리에 접근하는 오류를 방지할수 있다.
- 해제된 메모리를 또 해제하는 오류를 방지할수 있다.

#### GC의 단점

- **GC가 동작할때는 어떠한 메모리 영역이 해제의 대상이 될지 탐색하고 해제한다. 이때 프로그램의 실행중 해제하는 메모리 영역을 참조하면 안되기때문에, 이 구간동안에는 프로그램의 로직 실행이 멈춰진다.**
- GC의 동작 시점은 고정되지 않았기때문에 실시간성이 매우 중요한 프로그램은 개발자가 직접 동적 메모리 영역을 해제하는 언어를 사용하는 것이 적합하다.

---

## GC 알고리즘 종류

GC는 프로그램에서 더 이상 사용하지 않는 객체를 자동으로 제거해주는 매커니즘이다. 그렇다면 제일 중요한 것은 '**객체를 어떤 시점에 제거할 것인가**'에 대한 판단하는 메커니즘일 것이다.

#### Reference Counting

객체의 참조 회수를 카운팅해서 0이면 해제 를 하고 1이상이면 해제하지 않는 알고리즘이다.

문제는 객체간의 참조 관계가 B → C, C → B인 경우 둘 다 참조 수가 1이지만, 실제로는 사용하지 않는 객체일수있다. **이렇게 순환 참조(Circular Reference)를 할 경우에 메모리 회수를 하지 못한다.**

#### Mark and Sweep

GC 루트(Root)에서 시작하여 **도달할 수 있는(reachable) 객체만 살아있다고 간주**해서, 그래프 순회를 통해 **도달 가능한 객체에 표시(mark)**를 하고 **도달 불가능한 객체(unreachable)는 제거(sweep)**하는 알고리즘이다.

![Mark and Sweep](/assets/img/posts/105/01.png)

이 알고리즘은 객체간의 참조 관계가 B → C, C → B이어도 B와 C를 참조하는 객체가 없으면 해제되기 때문에 순환 참조 문제가 해결된다.

하지만 **reference counting** 방식은 객체의 참조 개수가 0이 되는 순간 메모리 해제를 하면되지만, **mark and sweep** 방식은 **도달 가능한 객체를 탐색하는 시점을 정확히 알수 없기때문에 애플리케이션 실행과 별개로 GC 실행이 필요**하다. 따라서 컴퓨터 리소스를 따로 GC 실행에 사용해야하기 때문에 오버헤드가 발생한다.

**JVM의 GC는 기본적으로 Mark and Sweep 방식**이다. 그러므로 JVM의 GC의 Root Space는 Heap 영역을 참조하는 영역이다. 메서드가 실행되면 stack의 local 변수나 native method stack의 C/C++로 작성된 JNI 조가 heap 영역을 참조할수있다. 또한 method area의 static 변수도 heap 영역의 객체를 참조할수있다. 

![Mark and Sweep](/assets/img/posts/105/02.png)

**JVM의 GC가 동작할때는 어떠한 객체가 해제의 대상이 될지 탐색하고 해제해야하기 때문에, 이때 동안은 프로그램의 실행중 해제하는 메모리 영역을 참조하면 안된다. 따라서 이구간은 애플리케이션 실행을 멈춰야하며, 이를 STW(Stop-The-World)라고한다.** 

![Mark and Sweep](/assets/img/posts/105/03.png)

**STW는 GC 과정 중 일부 구간에서 발생하며, 이 시점에는 GC 관련 스레드를 제외한 모든 애플리케이션 스레드가 일시 중단된다. 이로 인해 해당 시간 동안 애플리케이션 로직은 실행시킬수없다.**

**따라서 GC 알고리즘은 STW 구간을 최적화하는 방향으로 발전했다. STW를 최소화해야 애플리케이션 실행 흐름이 덜 끊이고 연속적으로 실행되기 때문이다.**

**여러 GC 알고리즘마다 GC 실행 단계중 STW 발생 지점이 다르지만, 모든 GC 알고리즘은 공통적으로 일부 단계에서 STW를 수반할수 밖에 없다.** **프로그램 실행중에는 객체 간의 참조가 계속 변경될수 있기 때문에, 모든 GC 알고리즘에서 어떠한 객체가 해제의 대상이 될지 결정되는 Mark를 수행하는 동안에는 STW가 발생하게된다. 즉, 객체 참조 상태에 대한 동기화 작업을 위해서 STW가 필요한것이다.**

---

## JVM의 Heap 영역 메모리 구조

#### Young Generation와 Old Generation 설계의 원인

Heap 영역은 처음 설계될 때 다음 2가지의 전제로 설계되었다.

1. **대부분의 객체는 금방 접근 불가능한 상태(Unreachable)가 된다.**
2. **오래된 객체에서 새로운 객체의 참조는 아주 적게 일어난다.**

YoungExample을 보면 새로운 객체가 생성되고 reader는 메서드의 실행이 끝나면 참조가 사라진다. 프로그램은 메서드의 호출로 동작하며, 이에 따라 대부분의 객체는 local 변수로 참조하는데 금방 접근 불가능한 상태가 되는것을 알수있다.

```java
public class YoungExample {
    public void readFile() {
        try {
            BufferedReader reader = new BufferedReader(new FileReader("data.txt"));
            String line;

            while ((line = reader.readLine()) != null) {
                String[] parts = line.split(",");  // 임시 String 배열
                // 다음 반복에서 parts는 접근 불가능
            }

            reader.close();
            // reader, line 객체들도 메서드 끝나면 접근 불가능
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
```

OldExample을 보면 메서드에서 지역 변수 dbUrl이 오래 살아남을 객체 CONFIG_CACHE을 참조하고 있다. 이렇게 일반적으로 오래된 객체가 새로운 객체의 참조는 일어나지 않는다것을 보여준다.

```java
public class OldExample {
    // 오래된 객체 (Old Generation에 있을 가능성 높음)
    private static final Map<String, String> CONFIG_CACHE = new HashMap<>();
    private static final Logger logger = LoggerFactory.getLogger(GenerationalExample.class);

    static {
        CONFIG_CACHE.put("db.url", "jdbc:mysql://localhost");
        CONFIG_CACHE.put("app.name", "MyApp");
    }

    public void processRequest() {
        // 새로운 객체들 (Young Generation)
        String requestId = UUID.randomUUID().toString();
        LocalDateTime now = LocalDateTime.now();

        // 새로운 객체가 오래된 객체 참조
        String dbUrl = CONFIG_CACHE.get("db.url"); 
    }
}
```

따라서 JVM 설계자들은 효율적인 메모리 관리를 위해 객체의 생존기간에 따라 힙영역을 크게 Young/Old generation 영역으로 나눴다. 

![Young Generation와 Old Generation 설계의 원인](/assets/img/posts/105/04.png)

**객체의 생존기간에 따라 메모리 영역을 분리**시켜서, **생존 기간이 짧은 객체는 비교적 자주 메모리 해제**를 시키고 **생존 기간이 긴 객체는 비교적 가끔 메모리 해제**를 시킬수있다.

그러면 GC 실행도 효율적으로 수행해서 **Stop-the-World를 줄이고** **힙 영역은 적합한 때에 메모리를 회수**할수있다.

Young 영역의 객체들은 GC를 자주 수행해서 금방 메모리 해제가 되기 때문에 Old 영역보다 메모리 용량이 적게 필요하다. 그러므로 Young 영역의 Old 영역보다 작게 할당된다. 그런다음 Young과 Old 영역 각각 용량이 가득 차는 시점에 필요없는 객체를 정리시키면, 각 영역의 용량의 크기에 맞게 Young 영역은 GC 빈도가 높아지고 Old 영역은 GC 빈도가 낮아진다.

- **Young Gerneration**
  - 상대적으로 젊은 객체가 할당되는 영역
    - Eden 영역: 새로운 객체(new)가 할당되는 영역이다.
    - Survivor 영역:
      - Eden에서 회수(sweep) 후, 최소 1번의 GC 이상 살아남은 객체가 복사되는 영역
      - Survivor 0 또는 Survivor 1 둘 중 하나에는 꼭 비어 있도록 하였다. Survivor 0과 1간에 번갈아가면서 살아남은 객체들이 복사되며, 이때마다 age-bit가 1씩 증가한다. 그리고 age-bit가 임계치를 넘어가면 Old 영역으로 객체들이 복사된다.
  - 대부분의 객체가 금방 Unreachable 상태가 되기 때문에 많은 객체가 Young 영역에 생성되었다가 사라진다.
  - Old 영역보다 할당되는 크기가 작으며, 영역의 크기가 작은 만큼 GC는 자주 발생한다.
  - Young 영역에 대한 GC을 Minor GC라고부른다.
- **Old Gerneration**
  - 상대적으로 늙은 객체가 할당되는 영역
  - Young 영역에서 Reachable 상태를 유지하여 살아남은 객체가 복사되는 영역
  - Young 영역보다 크게 할당되며, 영역의 크기가 큰 만큼 GC는 적게 발생한다.
  - Old 영역에 대한 GC을 Major GC 또는 Full GC라고 부른다.

#### 

#### Young Generation 영역을 Eden 영역과 Survivor 0/1 영역으로 나눈 이유

- Eden 영역과 Survivor 영역의 분리: Eden 영역과 Survivor 영역으로 나누면 Eden에 새로운 객체를 할당할때 연속적으로 포인터만 증가시키면 되므로, **O(1) 속도로 빠르게 new 객체의 메모리를 할당** 할수있다.
- Survivor 0과 1 영역의 분리: 두개의 공간으로 나눠서 Survivor 영역 간에 복사를 통해 압축되어 이동해서 **메모리 단편화(Memory Fragmentation)**도 문제도 해결할수있다.

이렇게 힙 영역을 세부적으로 나눠서 객체의 생존 기간에 따라 객체를 이동시키면, 효율적으로 사용하지 않는 객체를 제거하고 새로 생성할수도있다.

---

## GC 동작 과정

![GC 동작 과정](/assets/img/posts/105/05.png)

#### Generational Garbage Collection 과정

**1.** 새로운 객체가 생성되면 Eden Space에 할당한다. [

![Generational Garbage Collection 과정](/assets/img/posts/105/06.png)

**2.** Eden space가 가득차면, Minor GC가 시작된다. Reachable 객체들은 첫 번째 S0 survivor space로 복사되고, eden 영역에서 복사되었던 객체는 추후 새로 할당되는 객체에 의해 덮어씌워진다. S0 survivor space로 복사된 객체들은 age-bit가 1 증가한다. 

![Generational Garbage Collection 과정](/assets/img/posts/105/07.png)

**3.** 다음 Minor GC 때, S0 survivor space로 복사된 객체들은 age-bit가 1 증가하고 S1 survivor space으로 복사되게된다. 그리고 Eden space에서는 동일한 작업을 수행하고 Reachable 객체는 S1 survivor space로 복사된다.

![Generational Garbage Collection 과정](/assets/img/posts/105/08.png)

**4.** 다음 minor GC 때는 같은 과정이 반복된다. 그러나 이번엔 Reachable 객체들은 S1 survivor space에서 S0 survivor space로 복사된다. 이렇게 살아남은 객체들은 동일하게 age-bit가 1 증가한다. 

![Generational Garbage Collection 과정](/assets/img/posts/105/09.png)

**5.** Minor GC 이후, age-bit가 임계치를 넘으면 Young Generation에서 Old Generation으로 복사된다. 아래의 예는 임계치가 8일떄이다. 

![Generational Garbage Collection 과정](/assets/img/posts/105/10.png)

**6.** Minor GC가 지속되어 Young Generation의 Reachable 객체들이 Old Generation으로 복사된다. 이를 Promotion이라한다. 

![Generational Garbage Collection 과정](/assets/img/posts/105/11.png)

**8.** Old Generation이 가득 차면 Major GC가 수행되어서 Unreachble 객체를 정리(sweep)한다. 많은 GC는 메모리 단편화(Memory Fragmentation) 방지를 위해 Compact(압축)까지도 수행한다. 

![Generational Garbage Collection 과정](/assets/img/posts/105/12.png)
