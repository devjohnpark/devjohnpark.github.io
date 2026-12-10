---
title: "[Java] if문과 switch문의 비교 (Jump Table)"
date: 2024-05-28 22:29:04 +0900
categories: ["Java", "Java Language"]
tags: ["branch table", "jump table", "switch"]
render_with_liquid: false
thumbnail: /assets/img/posts/13/thumb.png
description: "if문에서는 어떠한 조건이 true을 만족할때까지 순차적으로 조건식을 확인해야한다. 그러므로 경우의 수가 많아질수록 조건식(if-else)이 많아져서, 조건식에 대한 처리시간이 많이 걸린다. switch문에서는 하나의 조건식으로 많은 경우의 수를 처리할 수 있다."
image: /assets/img/posts/13/thumb.png
---

if문에서는 어떠한 조건이 true을 만족할때까지 순차적으로 조건식을 확인해야한다. 그러므로 경우의 수가 많아질수록 조건식(if-else)이 많아져서, 조건식에 대한 처리시간이 많이 걸린다.

```java
if (score >= 90) {
    System.out.println("A");
} else if (score >= 80) {
    System.out.println("B");
} else if (score >= 70) {
    System.out.println("C");
} else if (score >= 60) {
    System.out.println("D");
} else {
    System.out.println("F");
}
```

switch문에서는 하나의 조건식으로 많은 경우의 수를 처리할 수 있다. if문 보다 간결하며, 처리해야할 경우의 수가 많을 수록 if문 보다 처리 속도가 더 빠르다. 그렇지만 처리 속도가 빨라도 가독성이 좋지 않을 경우에는 if문이 좋을 것이다.

```java
switch (score / 10) {
    case 10:
    case 9:
        System.out.println("A");
        break;
    case 8:
        System.out.println("B");
        break;
    case 7:
        System.out.println("C");
        break;
    case 6:
        System.out.println("D");
        break;
    default:
        System.out.println("F");
}
```

다만, switch문은 if문보다는 제약조건이 많다. switch문에서의 조건식은 **정수(문자도 정수), 문자열**이어야한다. 그리고 경우의 수를 나타내는 case문의 값은 **정수(문자) 상수, 문자열 리터럴만** 가능하며 중복은 안된다. 쉽게 말해, case문은 정수나 문자(열)의 고정된 값이 와야한다.

switch문에 들어온 이후, case문 내의 break문이나 default문을 만나면 switch문을 빠져나간다. 헌데, case문에서 고의적으로 break을 생략시켜서 다른 case문도 수행하도록 쓸수도 있다. default문은 일반적으로switch문의 마지막에 작성하기 때문에, break이 없어도 switch문을 탈출한다.

```java
int num = 2;

switch (num) {
    case 1:
        System.out.println("Case 1");
        // break 문 생략하여 다음 case 문도 수행됨
    case 2:
        System.out.println("Case 2");
        // break 문 생략하여 다음 case 문도 수행됨
    case 3:
        System.out.println("Case 3");
        break;
    default:
        System.out.println("Default case");
        break;
}
```

가장 흥미로운 점은 **switch문은 조건식을 계산 후에, 결과값과 일치하는 case문으로 바로 이동**한다는 것이다. switch-case은 내부적으로 자바 컴파일러에 의해 **Jump Table(Branch Table)** 등의 자료 구조를 사용하여 최적화를 한다. 그러므로 **조건식의 결과값에 맞는 case로 바로 점프(Jump)** 할 수 있다. 이로 인해, switch 문은 case 문을 순차적으로 확인하지 않고, 즉시 일치하는 case문으로 이동하여 실행한다.

```java
int value = 3;

switch (value) {
    case 1:
        System.out.println("Value is 1");
        break;
    case 2:
        System.out.println("Value is 2");
        break;
    case 3:
        System.out.println("Value is 3"); // Value is 3
        break;
    default:
        System.out.println("Value is not 1, 2, or 3");
        break;
}
```

위의 코드를 실제로 어떻게 컴파일러가 최적화 했는지 확인해보기위해서, 컴파일된 바이트 코드를 disassemble하려고 한다. javap -c Conditional 명령어를 실행시켜, 바이트 코드로 구성된 Conditional.class 파일을 disassemble하여 출력하였다. 아래의 출력된 바이트코드는 JVM이 이해할 수 있는 저수준 명령어로, 각 명령어는 JJVM이 수행할 연산(opcode)과 데이터 또는 데이터의 위치 혹은 명령어의 위치를 나타내는 피연산자(operand)로 구성되어 있다. 마치 어셈블리어와 비슷한 것을 볼 수 으며, 바이트 코드도 마찬가지로 저수준의 명령어 단위로 수행되는 작업을 기술하기 때문이다.

```java
public class conditional.Conditional {
  public conditional.Conditional();
    Code:
       0: aload_0
       1: invokespecial #1                  // Method java/lang/Object."<init>":()V
       4: return

  public static void main(java.lang.String[]);
    Code:
       0: iconst_3
       1: istore_1
       2: iload_1
       3: tableswitch   { // 1 to 3
                     1: 28
                     2: 39
                     3: 50
               default: 61
          }
      28: getstatic     #7                  // Field java/lang/System.out:Ljava/io/PrintStream;
      31: ldc           #13                 // String Value is 1
      33: invokevirtual #15                 // Method java/io/PrintStream.println:(Ljava/lang/String;)V
      36: goto          69
      39: getstatic     #7                  // Field java/lang/System.out:Ljava/io/PrintStream;
      42: ldc           #21                 // String Value is 2
      44: invokevirtual #15                 // Method java/io/PrintStream.println:(Ljava/lang/String;)V
      47: goto          69
      50: getstatic     #7                  // Field java/lang/System.out:Ljava/io/PrintStream;
      53: ldc           #23                 // String Value is 3
      55: invokevirtual #15                 // Method java/io/PrintStream.println:(Ljava/lang/String;)V
      58: goto          69
      61: getstatic     #7                  // Field java/lang/System.out:Ljava/io/PrintStream;
      64: ldc           #25                 // String Value is not 1, 2, or 3
      66: invokevirtual #15                 // Method java/io/PrintStream.println:(Ljava/lang/String;)V
      69: return
}
```

javap는 java의 disassembler이며, 바이트 코드로 컴파일된 클래스 파일(.class)을 disassemble 하여서 바이트코드를 인간이 읽을 수 있는 형식으로 출력하는 프로그램이다. 이를 통해서 컴파일된 java 프로그램이 실제로 어떻게 동작하는지, 컴파일러가 어떻게 최적화를 수행했는지 등을 확인할 수 있다. 또한 -c 옵션을 사용하면 disassemble 된 클래스 파일의 각 메소드에 대한 바이트코드를 출력한다.

위의 tableswitch 명령어를 보면, 각 case 문의 값에 따른 이동할 코드 블록의 index를 확인할 수 있다. 프로그램의 실행 흐름을 바꾸는 역할을 하는 조건문을 수행하기 때문에, 피연산자(operand)가 명령어의 위치(index)이다.

1: 28는 case 문의 값 (1)에 대한 코드 블록의 위치인 index(28)이며, 28 index를 따라가면 "Field java/lang/System.out:Ljava/io/PrintStream;"을 볼 수 있다.

이는 main 메서드 내부에 getstatic 명령어를 통해 java.lang.System.out 필드에 대한 참조를 나타낸다. 그리고 해당 필드는 표준 출력 스트림에 해당하는 java.io.PrintStream 객체의 참조를 나타낸다.

28 index 뿐만 아니라, 나머지 case 문의 값에 대한 index를 따라가면 모두 System.out.println()메서드를 실행시키는 것을 알 수 있다.

이를 통해, 자바 컴파일러(javac)는 위의 switch 문을 최적화하기 위해 다음과 같은 점프 테이블(Jump Table)을 생성할 것으로 유추해볼 수 있다.

```yaml
Index: 1 2 3 default
Jump: P1 P2 P3 P_default
```

Index는 가능한 case문의 값들이다. 

Jump는 해당 case 값에 대한 코드 블록의 시작 주소이다.

case문의 값은 정수(문자)인 상수와 문자열 리터럴만 존재하므로, 컴파일러가 컴파일시에 어떤 값이 들어올지 미리 알수 있어서 Index에 저장이 가능하다. 그리하여 case문의 값은 정수 상수, 문자열 리터럴등의 고정값이 가능했던 것이다. 그리고 부동 소수점 상수는 오차가 발생하여 불일치 할수 있으므로 switch-case 문에서 사용할 수 없도록 제한하는 것으로 보인다.

위의 코드에서 value가 3인 경우, 컴파일러는 Branch Table(Jump Table)에서 Index값이 3에 해당하는 P3를 사용하여 즉시 "Value is 3"을 출력하는 코드 블록으로 점프한다.

만일, switch 조건식의 값이 Index와 일치하는 값이 없을 경우에는 default에 해당하는 P_default을 사용하여 바로 "Value is not 1, 2, or 3"을 출력하는 코드 블록으로 점프한다. 이를 통해 switch 문은 O(1) 시간으로 매우 빠르게 실행될 수 있다. 허나, if-else 문은 최악의 경우 조건식 개수만큼의 O(N)의 시간이 걸린다.

---

챰고 자료

- <https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-4.html#jvms-4.10.1.9.tableswitch>
