---
title: "[Java] 클래스 파일의 메모리 로드 과정 - Bytecode 실행과 Runtime Data Area의 변화 (1)"
date: 2024-06-14 20:36:00 +0900
categories: ["Java", "JVM"]
tags: ["bytecode", "cds", "class data", "class file", "class loader", "constant pool", "dynamic linking", "rumtime data area", "runtime constant pool", "symbolic reference"]
render_with_liquid: false
thumbnail: /assets/img/posts/29/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/Java-%ED%81%B4%EB%9E%98%EC%8A%A4-%ED%8C%8C%EC%9D%BCclass%EC%9D%98-%EB%A9%94%EB%AA%A8%EB%A6%AC-%EB%A1%9C%EB%93%9C-%EA%B3%BC%EC%A0%95-ytecode-%EC%8B%A4%ED%96%89%EA%B3%BC-Runtime-Data-Area%EC%9D%98-%EB%B3%80%ED%99%94"
---

## Overview

Java 프로그램이 실행되면서 JVM의 메모리 구조는 어떻게 변화할까 궁금하였다. 해당 과정을 이해하기 위해, 바이트 코드를 명령어와 JVM의 Runtime Data Area와 맵핑시키면서 분석하였다. 또한 클래스 파일(.class)에는 어떤 데이터가 저장되어 있고, 메서드 영역에 로드된 이후에는 어떻게 변화되는지도 파악할 수 있었다.

---

## 사람이 읽을 수 있는 형태의 바이트 코드로 변환

#### Java Source Code

아래는 Main 클래스의 main 메서드에서 AddExample 인스턴스를 생성하고 add메서드를 호출하여 반환값을 받는 코드이다. 바이트 코드 분석을 위해서 간단한 코드로 진행하였다.

```java
public class Main {  
    public static void main(String[] args) {  
        AddExample addExample = new AddExample();  
        int result = addExample.add(5, 32768); // add 메소드 호출  
    }  
}
```

```java
public class AddExample {  
    public int add(int a, int b) {  
        return a + b;  
    }  
}
```

#### Java ByteCode

위의 소스 파일(Main.java, AddExample.java)를 자바 컴파일러(javac)로 컴파일(compile)하여 클래스 파일(Main.class, AddExample.class)로 변환하였다. 이후 바이너리로 구성된 클래스 파일을 자바 디스어셈블러(javap)로 사람이 읽을 수 있는 형태로 변환하였다. 순서대로 Main.class과 AddEample.class의 변환된 코드이다. 컴파일과 디스어셈블 방법은 [Java 소스코드 Compile, Hex Dump, Disassemble](https://devjohnpark.tistory.com/entry/Java-Compile-Hex-Dump-Disassemble)에 설명되어있다.

```java
public class package_name.Main
  minor version: 0
  major version: 66
  flags: (0x0021) ACC_PUBLIC, ACC_SUPER
  this_class: #15                         // package_name/Main
  super_class: #2                         // java/lang/Object
  interfaces: 0, fields: 0, methods: 2, attributes: 1
Constant pool:
   #1 = Methodref          #2.#3          // java/lang/Object."<init>":()V
   #2 = Class              #4             // java/lang/Object
   #3 = NameAndType        #5:#6          // "<init>":()V
   #4 = Utf8               java/lang/Object
   #5 = Utf8               <init>
   #6 = Utf8               ()V
   #7 = Class              #8             // package_name/AddExample
   #8 = Utf8               package_name/AddExample
   #9 = Methodref          #7.#3          // package_name/AddExample."<init>":()V
  #10 = Integer            32768
  #11 = Methodref          #7.#12         // package_name/AddExample.add:(II)I
  #12 = NameAndType        #13:#14        // add:(II)I
  #13 = Utf8               add
  #14 = Utf8               (II)I
  #15 = Class              #16            // package_name/Main
  #16 = Utf8               package_name/Main
  #17 = Utf8               Code
  #18 = Utf8               LineNumberTable
  #19 = Utf8               main
  #20 = Utf8               ([Ljava/lang/String;)V
  #21 = Utf8               SourceFile
  #22 = Utf8               Main.java
{
  public package_name.Main();
    descriptor: ()V
    flags: (0x0001) ACC_PUBLIC
    Code:
      stack=1, locals=1, args_size=1
         0: aload_0
         1: invokespecial #1                  // Method java/lang/Object."<init>":()V
         4: return
      LineNumberTable:
        line 3: 0

  public static void main(java.lang.String[]);
    descriptor: ([Ljava/lang/String;)V
    flags: (0x0009) ACC_PUBLIC, ACC_STATIC
    Code:
      stack=3, locals=3, args_size=1
         0: new           #7                  // class package_name/AddExample
         3: dup
         4: invokespecial #9                  // Method package_name/AddExample."<init>":()V
         7: astore_1
         8: aload_1
         9: iconst_5
        10: ldc           #10                 // int 32768
        12: invokevirtual #11                 // Method package_name/AddExample.add:(II)I
        15: istore_2
        16: return
      LineNumberTable:
        line 5: 0
        line 6: 8
        line 7: 16
}
SourceFile: "Main.java"
```

```java
public class package_name.AddExample
  minor version: 0
  major version: 66
  flags: (0x0021) ACC_PUBLIC, ACC_SUPER
  this_class: #7                          // package_name/AddExample
  super_class: #2                         // java/lang/Object
  interfaces: 0, fields: 0, methods: 2, attributes: 1
Constant pool:
   #1 = Methodref          #2.#3          // java/lang/Object."<init>":()V
   #2 = Class              #4             // java/lang/Object
   #3 = NameAndType        #5:#6          // "<init>":()V
   #4 = Utf8               java/lang/Object
   #5 = Utf8               <init>
   #6 = Utf8               ()V
   #7 = Class              #8             // package_name/AddExample
   #8 = Utf8               package_name/AddExample
   #9 = Utf8               Code
  #10 = Utf8               LineNumberTable
  #11 = Utf8               add
  #12 = Utf8               (II)I
  #13 = Utf8               SourceFile
  #14 = Utf8               AddExample.java
{
  public package_name.AddExample();
    descriptor: ()V
    flags: (0x0001) ACC_PUBLIC
    Code:
      stack=1, locals=1, args_size=1
         0: aload_0
         1: invokespecial #1                  // Method java/lang/Object."<init>":()V
         4: return
      LineNumberTable:
        line 3: 0

  public int add(int, int);
    descriptor: (II)I
    flags: (0x0001) ACC_PUBLIC
    Code:
      stack=2, locals=3, args_size=3
         0: iload_1
         1: iload_2
         2: iadd
         3: ireturn
      LineNumberTable:
        line 7: 0
}
SourceFile: "AddExample.java"
```

---

## Constatnt pool과 Run-time Constant Pool

#### Constatnt pool

아래는 Main.class에서 Constatnt pool일부를 가져왔다.

```
Constant pool:
    #7 = Class              #8             // package_name/AddExample
    #8 = Utf8               package_name/AddExample
    #9 = Methodref          #7.#3          // package_name/AddExample."<init>":()V
    #10 = Integer            32768
    #11 = Methodref          #7.#12         // package_name/AddExample.add:(II)I
    #12 = NameAndType        #13:#14        // add:(II)I
    #13 = Utf8               add
    #14 = Utf8               (II)I
...
SourceFile: "Main.java"
```

**Constant pool은 해당 클래스의 모든 정보를 저장하는 테이블이며, constant pool table이라고도 불린다.** 왼쪽열(#7 = Class)에서 #7은 index이며, Class는 type이다. 그리고 오른쪽 열(#8)는 value이다. 그리고 #8을 따라가면 Utf8 타입과 package_name/AddExample라는 value로 도달한다.

**Contant Pool이란 이름에 걸맞게 여러 상수가 저장되어 있으며, 상수 값(constant values)과 심볼릭 참조(Symbolic References)을 위한 상수(Class/Super Class Name, Interface Names, Field/Method Data)로 나뉜다.** 

![image1](/assets/img/posts/29/01.png)

상수 값에는 정수/문자열 상수 값 등이 저장되고, 심볼릭 참조는 클래스명, 부모 클래스명, 인터페이스명, 메서드 정보, 필드 정보등의 상수를 식별자로 사용하여 각 데이터에 간접 참조하는 방식이다.

위의 Constatnt pool에서는 32768(정수 상수), #8(인덱스 상수), package_name/AddExample(문자열 상수)가 저장된 것을 볼수 있다. 이러한 상수 중에서 상수 값( 32768)을 저장하고, #8은 constant pool table 행에 접근하기 위한 인덱스이다. 그리고 **popackage_name/AddExample은 메모리 주소가 아니라, 클래스명이나 메서드명으로 간접 참조하는 심볼릭 참조이다.**

**아직 package_name/AddExample 클래스 파일은 메모리에 로드 되지 않아서, 메모리 주소를 직접 참조를 할 수 없는 상태이다.** 클래스 파일(AddExample.class)은 파일 시스템을 통하여 디렉토리 구조로 디스크에 저장되어있는 파일이다. package_name/AddExample은 프로젝트의 디렉토리 구조에 따른 것이다.

#### Run-time Constant Pool

여기서는 package_name/Main 클래스의 main 메서드가 entry point이기 때문에, Main.class는 이미 메서드 영역(Method Area)에 로드된 상태이다. **Main.class의 Constant Pool는 메서드 영역에 로드되면 런타임시의 Contant Pool로 표현 되게 되는데, 이를 'Run-time Constant Pool'이라한다.**

---

## Symbolic Reference와 Resolution

이어서 package_name/AddExample클래스 파일이 어떻게 메서드 영역에 로드 되는지 살펴볼려고한다.

현재 main메서드가 호출되어 실행중이므로, 해당 메서드에 대한 스택 프레임(stack frame)이 생성되어있다. 그 다음 위의 바이트 코드에서 첫번째 명령어인 new #7는 해석시, 아래의 Constatnt pool 에서 #7 인덱스는 테이블 행(Class #8)을 가리킨다. 그리고 #8은 package_name/AddExample 클래스를 가리킨다.

```
Constant pool:
    #7 = Class              #8             // package_name/AddExample
    #8 = Utf8               package_name/AddExample // Symbolic Reference
...
```

**package_name/AddExample 클래스의 클래스 파일(.class)이 아직 로딩(loading) 되지않았다면, 클래스 로더(ClassLoader)에게 요청하여 메서드 영역에 로딩을 하도록 한다.** 해당 클래스 파일의 Contant Pool을 참조하여 필요한 만큼의 메모리를 할당한다. 이후 로드가 되고 나면, JVM이 데이터를 알맞게 읽을 수 있도록, 클래스 파일이 JVM 명세와 동일한 구성인지를 검사를 한다.

**이어서, 기존의 Contant Pool에서 클래스명(package_name/AddExample)으로 심볼릭 참조했던 것이, Runtime Constant Pool에서는 메모리 주소(0xXXX)로 변경되어 저장되는 것이다. 이것을 해소(Resolution)라고 한다.** 이로써, 메모리에서 어떤 클래스 데이터가 다른 클래스 데이터로 참조할수 있게되므로 **링킹(linking)** 과정이 모두 끝마치게된다. 그리고 Symbolic Reference을 Resolution 후에, static field가 있다면 타입에 맞는 초기값으로 설정한다. 초기화 내용은 [변수의 초기화](https://devjohnpark.tistory.com/entry/%EB%B3%80%EC%88%98%EC%9D%98-%EC%B4%88%EA%B8%B0%ED%99%94-%EC%B4%88%EA%B8%B0%ED%99%94-%EB%B8%94%EB%A1%9D-Initialization-Block)에 설명되어 있다.

위의 Constant pool에서는 클래스명(package_name/AddExample)으로 symbolic reference을 했던것이, **메모리에 로드된 상수 풀을 저장하는 Runtime Constant pool에서는 resolution을 하여 AddExample 클래스가 저장된 메모리의 주소를 가리킨다.**

```
Runtime Constant pool:
    #7 = Class              #8             // package_name/AddExample
    #8 = Utf8               0xXXX          // Resolution
...

SourceFile: "Main.java"
```

**이처럼 JVM은 위의 클래스 파일을 동적으로 로딩하기 때문에, 아직 메모리에 로드되지 않은 클래스를 주소값으로 참조할 수 없다.** 그러므로 다른 클래스를 참조할때, 아직 로딩 되지않은 클래스 파일을 클래스명과 같은 **문자열 식별자로 참조**를 하여서 필요한 클래스 파일을 메서드 영역(Method Area)에 로딩한다.

****이렇게 메서드 실행시, symbolic Reference를 통해 필요한 클래스 파일을 dynamic loading하고 linking을 한다.**** **이것을 가능하게 한 ClassLoader를 사용하면, 서버에서 실행 중인 자바 프로그램에 컴파일된 새로운 클래스나 업데이트된 클래스를 로딩하고 링킹 할 수 있다. 그러면 애플리케이션의 실행을 중단하지 않고 기능을 확장하거나 수정할 수 있게되는 것이다.**

아래 그림은 위의 과정에 대한 누적된 JVM의 Runtime Datat Area에 대한 스냅샷이다. 

![image2](/assets/img/posts/29/02.png)

main 메서드가 호출되어 Stack에 해당 메서드를 수행하기 위한 메모리 공간인 static main method frame생성된다. 그리고 해당 프레임 내의 Reference to Runtime Constant Pool을 통하여, Method Area에 저장된 Main Class Data의 Run-time Constant Pool을 참조하고 있다. Main Class Data는 메모리에 로드된 Main.class이다.

**클래스 파일이 로딩할때, 클래스 내의 모든 데이터에 대한 sysmbolic reference를 resolution하는 것은 아니다. 초기에 필요한 데이터만 로딩해놓은 후에 데이터가 필요할때 마다 sysmbolic reference를 동적으로 resolution 하여서 Run-time Constant Pool에 저장한다.**

예들 들어서, static main 메서드에서 AddEaxmple 클래스의 static method를 처음 호출한다면, 코드와 도식화의 플로우는 다음과 같다. 

```java
public class Main {  
    public static void main(String[] args) {  
        AddExample.exampleMethod(); // AddExample 클래스의 static 메소드 호출  
    }  
}
```

![image3](/assets/img/posts/29/03.png)

 

Runtime Constant Pool에서 static 메서드가 어느 클래스에 구현 되어 있는지, 클래스 명(Class Name)을 확인하고 메서드 정보(Method Data)를 확인한다. AddExample 클래스의 exampleMethod 메서드인 것을 알았으니, 해당 메서드 코드가 저장되어 있는 AddExample 클래스의 클래스 데이터(AddExample Class Data)에 접근한다. 여기서 메서드 주소를 가져와서 Runtime Constant Pool에 저장한다. 이로써 다음부터는 Runtime Constant Pool에 접근하면, 즉시 static 메서드 호출 및 실행 가능하다.

클래스 파일이 로딩시, 초기에 필요한 데이터에 대한 Symbolic Reference는 Eager Resolution 방식으로 처리된다. **Eager Resolution**란 클래스 피일 로딩 시점에 심볼릭 참조를 해소를 하는 것이다. 이러한 참조는 주로 클래스의 상속 구조, 인터페이스 구현, 정적 필드 및 초기화 블록, 기본 생성자와 관련이 있다. 나머지 심볼릭 참조는 메서드나 데이터가 필요할때 해소되는 **Lazy Resolution** 방식으로 처리될 수 있다.

#### Eager Resolution

클래스가 로드될 때, 해당 클래스의 **부모 클래스에 대한 참조**는 즉시 해소(resolution)된다. **이는 부모 클래스에 참조하여 상속 계층 구조(메서드, 필드 등)를 설정하기 위해 필요하다.** 그리고 인터페이스도 상속되기 때문에, **인터페이스에 대한 참조**도 클래스 파일의 로딩 시점에 해소하여 인터페이스의 구조(메서드, 상수)를 상속받아야한다.

**클래스 파일이 로드되고 나서부터는 다른 클래스에서 해당 클래스의 정적 필드(static field) 를 참조 할 수 있다. 그러므로 클래스 로딩 시점에 심볼릭 참조를 해소하고 값을 초기화하면, 정적 필드에 대한 모든 의존성이 미리 해결되어 런타임 중에 발생할 수 있는 의존성 문제를 줄일 수 있다.** 그리하여 **정적 필드**와 정적 필드의 초기화를 시키는 **정적 초기화 블록(static initializer)** 의 블록에서 필요한 모든 참조가 클래스 파일 로딩 시점에 해소되어야 한다. 정적 필드에 대해서는 해당 글 [선언에 따른 변수의 종류](https://devjohnpark.tistory.com/entry/%EB%B3%80%EC%88%98%EC%99%80-%EB%A9%94%EC%84%9C%EB%93%9C%EC%9D%98-%EC%A2%85%EB%A5%98), 정적 변수 초기화에 대해서는 [변수의 초기화](https://devjohnpark.tistory.com/entry/%EB%B3%80%EC%88%98%EC%9D%98-%EC%B4%88%EA%B8%B0%ED%99%94-%EC%B4%88%EA%B8%B0%ED%99%94-%EB%B8%94%EB%A1%9D-Initialization-Block)에 설명되어있다.

**기본 생성자(Default Constructor) 는 클래스의 인스턴스 생성시에 인스턴스 변수를 초기화하는 메서드이며, 부모 클래스의 인스턴스 변수 초기화도 보장한다. 그리하여 인스턴스 생성할 수 있는 시점 전에, 기본 생성자의 심볼릭 참조가 미리 해결이 되어야 빠르게 초기화가 가능하고 런타임 중에 오버헤드를 줄인다.** 따라서 클래스 로딩 시점에 기본 생성자의 심볼릭 참조가 해소되어야한다. 생성자 관련 내용은 [Constructor](https://devjohnpark.tistory.com/entry/Java-Constructor-this-this)에 설명되어있다.

#### Lazy Resolution

클래스 파일이 로딩된 후에, 메서드의 코드는 메서드 영역(Method Area)에 저장된다. 메서드가 정의된 클래스명과 메서드 정보(메서드명, 파라매터 타입과 개수와 반환 타입)으로 메서드 코드에 대한 심볼릭 참조를 유지하다가, 메서드가 호출이 되면 해소하여 메서드 코드가 저장된 메모리 주소 값으로 변경되어 참조한다. 필드(Field)도 데이터 접근 시점에 심볼릭 참조가 해소된다.

**그렇다면 클래스 파일 로딩시에, 해당 클래스의 모든 메서드에 대한 심볼릭 참조 해소한다면 어떻게 될까?** **메서드 내에서 다른 클래스의 인스턴스를 생성하고 메서드를 호출하기 때문에, 다른 클래스의 클래스 데이터에 참조를 해야한다. 그렇단것은 해당 메서드에서 참조하는 모든 의존성 있는 클래스들의 로딩과 링킹이 연쇄적으로 필요해지게된다.**

예시로 Main.java 소스 코드로 보면 main 메서드 내에서 다른 클래스(AddExample)의 인스턴스를 생성하고 해당 인스턴스의 메서드를 호출한다.

```java
public class Main {  
    public static void main(String[] args) {  
        AddExample addExample = new AddExample();  
        int result = addExample.add(5, 32768); // add 메소드 호출  
    }  
}
```

Main Class의 바이트 코드에서 Consant pool을 보면, add메서드를 호출하기 위한 인덱스(#11 = Methodref #7.#12)를 통하여, 다른 클래스명(package_name/AddExample)과 메서드명과 타입(add:(II)I)으로 심볼릭 참조하고 필드 값(5, 32768)을 읽는 것을 볼 수 있다.

```java
public class package_name.Main
  minor version: 0
  major version: 66
  flags: (0x0021) ACC_PUBLIC, ACC_SUPER
  this_class: #15                         // package_name/Main
  super_class: #2                         // java/lang/Object
  interfaces: 0, fields: 0, methods: 2, attributes: 1
Constant pool:
   #1 = Methodref          #2.#3          // java/lang/Object."<init>":()V
   #2 = Class              #4             // java/lang/Object
   #3 = NameAndType        #5:#6          // "<init>":()V
   #4 = Utf8               java/lang/Object
   #5 = Utf8               <init>
   #6 = Utf8               ()V
   #7 = Class              #8             // package_name/AddExample
   #8 = Utf8               package_name/AddExample
   #9 = Methodref          #7.#3          // package_name/AddExample."<init>":()V
  #10 = Integer            32768
  #11 = Methodref          #7.#12         // package_name/AddExample.add:(II)I
  #12 = NameAndType        #13:#14        // add:(II)I
  #13 = Utf8               add
  #14 = Utf8               (II)I
...
SourceFile: "Main.java"
```

**이러한 메서드나 필드에 대한 심볼릭 참조가 클래스 파일 로딩시에 모두 해소된다면, 동적 로딩이 무의미해지고 사용되지 않은 클래스의 로드로 인하여 메모리 낭비가 된다. 또한 심볼릭 참조가 복잡하거나 의존성이 많은 경우, 초기 로딩 단계에서 많은 연산이 필요할 수 있다. 필요할 때 해석하면 이러한 오버헤드를 피할 수 있다.**

---

## 부모 클래스 파일 로드 시점

#### 부모 클래스 파일 로드의 필요성

위의 Eager Resolution에서 부모 클래스에 대한 참조를 간략하게 설명했었지만, **부모 클래스 파일 관점**에서 살펴볼려고 한다.

**자식 클래스는 부모 클래스의 필드와 메서드를 상속을 받는다. 따라서 자식 클래스를 로드하기 전에, 부모 클래스가 로드되어 있어야 상속 계층 구조가 올바르게 유지 될 수 있다. 그리하여 JVM이 자동으로 자식 클래스가 로드되기 전에 부모 클래스가 먼저 로드한다.**

#### Class Data Sharing

**헌데, 위의 로직대로라면 최상위 계층의 클래스부터 해당 클래스까지 로드와 링킹이 필요하다. 이는 애플리케이션이 시작될 때 JVM은 클래스의 상속 계층을 확인하고, 계층적으로 하나씩 클래스를 로드하고 초기화가 필요한다는 것이다. 따라서 클래스 로딩과 초기화 시간이 필요하므로 애플리케이션 시작 속도가 상대적으로 느려진다.**

**그리하여 대부분의 자바 애플리케이션에서 필요한 클래스들을 공통 클래스 데이터를 하나로 묶어서 공유한다.** 이는 주로 아래와 같은 클래스들가 포함되어 있으며, JVM 실행 시점에 미리 로드된다. 해당 매커니즘을 CDS(Class Data Sharing)라한다.

- java.lang 패키지: Object, String, System 등의 클래스
- java.util 패키지: ArrayList, HashMap 등의 유틸리티 클래스
- 기타 기본 JDK 클래스: 예를 들어, InputStream, OutputStream, Thread 등

**이렇게 공통적인 상위 계층 클래스들과 주요 클래스들을 하나의 공유 가능한 파일로 묶어서, 새로 생성한 클래스는 공유된 클래스 데이터를 참조하여 빠르게 로딩될 수 있다.**

JVM의 클래스 로딩 과정을 디버그 모드로 실행하여, java/lang/Object 클래스가 언제 로드되는지 확인할 수 있다. java -verbose:class [class_file_name] 명령을 실행하면 JVM이 로드하는 모든 클래스에 대한 로그를 출력한다.

```java
java -verbose:class Main

[0.011s][info][class,load] java.lang.Object source: shared objects file
[0.011s][info][class,load] java.io.Serializable source: shared objects file
[0.011s][info][class,load] java.lang.Comparable source: shared objects file
```

java/lang/Object 클래스는 모든 클래스의 최상위 클래스이므로, JVM이 실행될 때 자동으로 제일 먼저 로드되는 것을 확인 할 수 있다. 그리고 shared objects file를 보면, 공유된 객체 파일이란 것을 알 수 있다.

---

**참고자료**

- <https://docs.oracle.com/javase/specs/jvms/se21/html/index.html>
- Inside the Java Virtual Machine (Bill Venners)
