---
title: "[Java] 인스턴스 메서드 호출 및 실행 과정 - Bytecode 실행과 Runtime Data Area의 변화 (3)"
date: 2024-06-16 17:59:54 +0900
categories: ["Java", "JVM"]
tags: ["Resolution", "Runtime Data Area", "constant pool", "instance method", "pc register", "runtime constant pool", "string constant pool", "symbolic reference", "virtual method", "vtable"]
render_with_liquid: false
thumbnail: /assets/img/posts/31/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/Java-3-Instance-Method-%ED%98%B8%EC%B6%9C-%EB%B0%8F-%EC%8B%A4%ED%96%89-%EA%B3%BC%EC%A0%95-Bytecode-%EC%8B%A4%ED%96%89%EA%B3%BC-Runtime-Data-Area%EC%9D%98-%EB%B3%80%ED%99%94"
---

[2. Instance 생성과 Constructor 호출 및 실행 과정](https://devjohnpark.tistory.com/entry/Java-2-Instance-%EC%83%9D%EC%84%B1%EA%B3%BC-Constructor-%ED%98%B8%EC%B6%9C-%EB%B0%8F-%EC%8B%A4%ED%96%89-%EA%B3%BC%EC%A0%95-Bytecode-%EC%8B%A4%ED%96%89%EA%B3%BC-Runtime-Data-Area%EC%9D%98-%EB%B3%80%ED%99%94) 내용에 이어서 인스턴스 메서드(Instance Method) 호출 및 실행 과정을 다룰것이다.

[[Java] 2. Instance 생성과 Constructor 호출 및 실행 과정 - Bytecode 실행과 Runtime Data Area의 변화

앞선, 1. 클래스 파일(.class)의 메모리 로드 과정 내용에 이어서 인스턴스(Instance) 생성과 생성자(Constructor) 호출 및 실행 과정을 다룰것이다. 생성자에 대한 내용은 Constructor에 설명되어있다. [Java]

devjohnpark.tistory.com](https://devjohnpark.tistory.com/entry/Java-2-Instance-%EC%83%9D%EC%84%B1%EA%B3%BC-Constructor-%ED%98%B8%EC%B6%9C-%EB%B0%8F-%EC%8B%A4%ED%96%89-%EA%B3%BC%EC%A0%95-Bytecode-%EC%8B%A4%ED%96%89%EA%B3%BC-Runtime-Data-Area%EC%9D%98-%EB%B3%80%ED%99%94)

## 인스턴스 참조 값과 인자 값 로드

#### 인스턴스 참조 값 로드

이전에 invokespecial #9 명령어를 실행하여, 생성자 호출을 통해 인스턴스 초기화까지 수행되었다. 이후, 인스턴스 메서드 호출을 위하여 인스턴스 참조 값과 인자 값 로드되어야한다.

다음, astore_1 명령어에 의하여 Operand Stack에서 인스턴스 참조 값이 pop되어 Local Variable Array의 1번 슬롯에 저장된다. 해당 인스턴스 참조 값은 인스턴스 참조 변수인addEaxmple에 저장되는 값이다.

```java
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
        ...
SourceFile: "Main.java"
```

aload_1 명령어는 add 메서드를 호출하기 위해 AddExample 클래스의 인스턴스에 대한 참조 값을 Operand Stack에 로드한다. JVM이 인스턴스를 참조하고 인스턴스 메서드를 호출하는 연산을 수행하기 위하여, 인스턴스 참조 값을 push하는 것이다.

#### 인스턴스 인자 값 로드

iconst_5 는 정수 상수 값 5을 Operand Stack에 push하라는 명령어이다. 그리고 ldc #10는 인덱스 #10을 통하여 Runtime Constant Pool에 저장된 상수 값 32768을 가져와서 Operand Stack에 push하라는 명령어이다.

iconst_5 명령어에서 operand가 따로 없고 opcode에 상수 5가 포함되어 있다. 이는 5는 작은 정수라서 런타임 상수풀에 저장하지 않고, 컴파일러가 opcode에 정수를 저장하는 최적화를 하였다. 그리하여 JVM이 PC Register가 가리키던 바이트 코드 명령어을 읽고 Operand Stack에 5를 즉각 push한다. 반면에, 32768는 큰 값이기 때문에 Runtime Constant Pool 참조를 통하여 가져온다. 

![image1](/assets/img/posts/31/01.png)

정수, 부동 소수점의 상수 값(리터럴)은 심볼릭 참조를 하지 않고 모두 Runtime Constant Pool 내에 저장된다. 정수 리터럴과 다르게, 문자열 리터럴은 Runtime Constant Pool에서 심볼릭 참조를 통해 문자열 리터럴이 저장된 실제 주소로 resolution한다. 문자열 리터럴은 힙영역의 String Constant Pool에 해당 문자열 객체가 저장되어 있다.

String Constant Pool은 메모리 사용 최적화를 위해서, 동일한 문자열 리터럴이 여러 번 생성되는 것을 방지한다. 해당 Pool에 해당 문자열이 이미 존재하면, 기존 문자열 객체의 참조를 사용한다. 그리고 해당 문자열이 존재하지 않으면, 새로운 문자열 객체를 생성하여 Pool에 저장하고 그 참조를 사용한다.

> PC Register란?  
>   
> PC(Program Counter) Register는 JVM 내부에서 각 스레드가 현재 실행 중인 명령어의 위치를 추적하는 역할을 한다. 즉. 스레드가 실행해야 할 JVM의 Method Area에 있는 바이트코드 명령어의 주소를 가리킨다. 그리고 스레드가 실행되면 PC 레지스터는 다음 실행할 명령어의 주소를 가리킨다.  
>   
> JVM은 멀티 스레드 환경을 지원하기 때문에 각 스레드마다 고유한 PC Register를 가진다. 즉, 스레드별로 실행 중인 명령어를 독립적으로 추적하는 것이다. PC Register는 스레드가 생성될때 할당되고 스레드마다 하나씩 존재한다. 그리고 각 스레드마다 고유한 Stack을 갖고 나머지 Heap, Method Area는 모든 스레드가 공유하게된다.  
>   
> 스레드가 자바 메서드를 수행하고 있으면 JVM의 바이트코드 명령어의 주소를 PC Register에 저장하게 된다.반면, 자바 메서드가 네이티브 메서드를 호출하면 JNI(Java Native Interface) 를 통해 네이티브 메서드 호출한다.  
>   
> 바이트 코드가 아닌 네이티브 코드(C, C++)를 실행시켜야 되기 때문이다. 이때, JVM에서 네이티브 메서드는 Stack 대신 Native Method Stack에 push되게 된다. 그러므로 JVM의 스택 기반 연산에 필요한 PC Register는 사용되지 않는다. 네이티브 메소드 스택에 푸시된 후, 네이티브 메서드는 운영체제와 CPU의 레지스터에 의해 제어 및 실행된다. 그리고 네이티브 메서드가 종료되면 제어가 다시 JNI를 통해 JVM으로 돌아온다.

---

## 인스턴스 메서드 호출

인스턴스 메서드 호출은 위해서 인스턴스 참조 값과 인자 값의 로드까지 수행되었고, 다음은 인스턴스 메서드 호출을 수행한다. 인스턴스 메서드를 호출하는 명령어(invokevirtual #11)가 실행되면, 인스턴스를 참조하여 메서드에 필요한 필요한 인수(argument)를 전달을 수행한다. Operand Stack에서 인수 값(32768, 5)와 인스턴스 참조 값(Instance reference value)를 차례대로 pop하여 메서드를 호출한다.

```java
public static void main(java.lang.String[]);
    descriptor: ([Ljava/lang/String;)V
    flags: (0x0009) ACC_PUBLIC, ACC_STATIC
    Code:
      stack=3, locals=3, args_size=1
        ...
        12: invokevirtual #11                 // Method package_name/AddExample.add:(II)I
        15: istore_2
        16: return
...
SourceFile: "Main.java"
```

인스턴스 메서드가 호출되면, 런타임 상수 풀에서 **인스턴스가 호출한 메서드가 어떤 클래스의 메서드인지 확인이 필요하다.**

아래의 예시 코드에서 Parent obj = new Child();를 보면, 부모 클래스 타입으로 선언하고 자식 클래스의 인스턴스를 생성이 가능하다. 자식 클래스는 부모 클래스에게 상속을 받았기 때문에, 자식 클래스가 부모 클래스를 포함한 더 큰 범위의 타입이다. 그리하여 인스턴스의 실제 클래스 타입을 확인하여, 각 클래스 별로 저장된 클래스 데이터(메서드, 필드 등)을 참조해서 값을 읽거나 쓸수 있다.

```java
class Parent {
    public void a() {
        System.out.println("Call Parent Method");
    }

    public void b() {
        System.out.println("Call Parent Method");
    }
}

class Child extends Parent {
    @Override
    public void b() {
        System.out.println("Call Child Method");
    }

    public void c() {
        System.out.println("Call Child Method");
    }
}

public class Main {
    public static void main(String[] args) {
        Parent obj = new Child();
        obj.a(); // Parent 클래스의 a() 호출
        obj.b(); // Child 클래스의 b() 호출
        bj.c(); // Child 클래스의 c() 호출
    }
}
```

위의 예시에서는 런타임에 메서드 호출시, 인스턴스(obj)의 실제 타입이 Child 클래스임을 확인한다.

자식 클래스는 부모 클래스의 필드와 메서드를 상속받는다. 자식 클래스(Child)에서 a 메서드는 부모 클래스(Parent)의 메서드이고, b메서드는 오버라이드하여 자식 클래스(Child)의 메서드이다.

인스턴스(obj)에서 a메서드를 호출할 경우에, 해당 메서드가 어떤 클래스에서 구현된 메서드인지 찾아야한다. 인스턴스(obj)의 실제 타입이 Child 클래스임을 확인하고, 부모 클래스 데이터에 존재하는 Parent 클래스의 a 메서드를 호출해야한다. 그러므로 Parent클래스에 대한 클래스 데이터에 접근하여 a 메서드를 찾아야한다.

a메서드가 처음 호출된 이후 부터는, 자식 클래스(child)에도 a메서드의 주소가 가상 메서드 테이블(virtual method table, vtable)이란 곳에 저장된다.각 클래스는 vtable을 가지고 있으며, 이 테이블은 해당 클래스와 모든 상위 클래스로부터 상속된 메서드 정보와 메서드 코드의 주소를 가리키는 포인터가 저장되어 있다. 그러므로 vtable 안에는 부모 메소드 주소부터 최고 조상인 Object 클래스의 메소드의 주소까지 모두 저장되어있다.

따라서 하위 클래스에 오버라이드가 되어있지 않은 메서드 일지라도, 하위 클래스의 vtable에 상위 클래스들의 메서드의 주소가 저장되어 있다. 이 효과로 호출할 인스턴스 메서드의 위치를 참조하여 빠르게 호출할 수 있다.

자식 클래스의 vtable에는 해당 클래스에서 정의된 메서드 외, 오버라이드 되지 않은 상위 클래스들의 메서드와 오버라이드된 메서드의 주소가 저장된다. 

![image2](/assets/img/posts/31/02.png)

이제 보다 자세하게 인스턴스 메서드가 어떻게 호출되는지 알아보자. invokevirtual #11 명령어가 수행되면 Run-time Constant Pool의 #11인덱스를 참조한다. 해당 인덱스를 참조하여 add메서드를 호출하기 위한 정보들을 알아내기 위해서이다.

```java
public class package_name.Main
  minor version: 0
  major version: 66
  flags: (0x0021) ACC_PUBLIC, ACC_SUPER
  this_class: #15                         // package_name/Main
  super_class: #2                         // java/lang/Object
  interfaces: 0, fields: 0, methods: 2, attributes: 1
Constant pool:
  ...
   #7 = Class              #8             // package_name/AddExample
   #8 = Utf8               package_name/AddExample
   #9 = Methodref          #7.#3          // package_name/AddExample."<init>":()V
  #10 = Integer            32768
  #11 = Methodref          #7.#12         // package_name/AddExample.add:(II)I
  #12 = NameAndType        #13:#14        // add:(II)I
  #13 = Utf8               add
  #14 = Utf8               (II)I
  ...
```

위의 Constant pool의 #11 = Methodref을 볼수 있다. #11 index를 통하여 Methodref에 접근하였다. 타입명 그대로 Method reference를 하기위하여 클래스 정보(#7)과 메서드 정보(#12)를 얻을수 있다.

클래스 정보가 저장된 #7 index를 참조하면, 클래스 타입명(package_name/AddExample)이 나온다. 이로써 메서드가 정의된 인스턴스의 실제 클래스 타입을 알아냈다.

메서드 정보가 저장된 #12 인덱스를 참조하면 NameAndType #13:#14나오고, 메서드명(#13)과 메서드 시그니처(#14)을 알 수 있다. 메서드명 add와 메서드 시그니처 (II)I는 int 타입 두 개의 파라매터와 반환 타입이 int 임을 알 수 있다.

이로써, 클래스명과 메서드 정보를 결합하면 package_name/AddExample.add:(II)I으로 심볼릭 참조하는 것을 알 수 있다. 이는 addExample 인스턴스 변수로 호출한 add메서드가 AddExample 클래스의 메서드인 것을 확인한 것이다.

위의 예시처럼 인스턴스의 실제 클래스 타입과 호출된 메서드가 구현된 클래스 타입이 일치할 경우에는, 해당 클래스 데이터에서 메서드 코드가 저장된 주소를 알 수 있다.

만일, 심볼릭 참조를 하던 메서드가 상위 클래스의 메서드라면, 상위 클래스로 올라가며 동일한 클래스의 메서드를 찾을 때까지 반복적으로 수행된다. 일치하는 메서드를 찾으면, 인스턴스의 실제 클래스 타입에 해당하는 클래스 데이터의 vtable에 찾은 메서드의 주소를 저장한다. 

![image3](/assets/img/posts/31/03.png)

vtable에는 해당 클래스의 메서드 뿐만 아니라, 상위 클래스의 모든 메서드를 상속을 받아서 메서드 코드의 위치를 저장한다. 이 저장 방식은 하위 클래스에 없는 가상의 메서드를 생성하고 상위 클래스의 메서드 코드 주소와 맵핑시시킨다. 그리하여 인스턴스 메서드를 호출하는 invokevirtual 명령어에서 virtual이란 의미는, virtual method라는 것을 의미하는 것이다.

vtable에는 아직 호출되지 않은 메서드의 주소값은 null로 초기화되어있다. 이후, 심볼릭 참조를 해소하면서 호출할 메서드 주소를 찾으면, vtable에 메서드 정보(클래스 타입, 메서드명)와 맵핑된 포인터에 메서드의 주소를 저장한다. 해당 포인터는 메서드 코드의 첫 번째 명령어를 가리키며, 이 포인터를 통해 JVM이 해당 메서드의 코드를 실행한다.

인스턴스 메서드의 첫번째 호출 이후 부터는 인스턴스 메서드가 속한 실제 클래스 타입을 확인 후, vtable로 접근하여 포인터를 통해 즉시 메서드를 실행시킨다. 그리하여 상위 클래스로 올라가며 동일한 클래스의 메서드를 찾는 과정은 필요하지 않아, 메서드 호출 속도를 크게 증가시킨다. 

![image4](/assets/img/posts/31/04.png)

이어서, add 메서드가 호출되면서 argument(5, 32768)를 parameter로 넘겨서 add 메서드의 스택 프레임의 Local Array Variable에 저장된다. 

![image5](/assets/img/posts/31/05.png)

vtable에 add 메서드 코드가 저장된 메모리 주소를 저장했으므로, 다음 호출부터는 vtable에서 즉시 호출이 가능하다. 이제 해당 포인터를 사용하여 add 메서드를 호출한다.

---

## Instance Method 실행

add메서드가 호출 되어, 아래의 public int add(int, int) 메서드의 바이트 코드를 찾아 실행시킨다. 메서드 실행을 위해서, PC Register는 바이트 코드의 첫번째 명령어를 가리키고 있게 된다.

```java
public int add(int, int);
    descriptor: (II)I
    flags: (0x0001) ACC_PUBLIC
    Code:
      stack=2, locals=3, args_size=3
         0: iload_1
         1: iload_2
         2: iadd
         3: ireturn
    ...
```

메서드 호출시 전달 받은 argument(5, 32768)를 parameter로 넘겨받아 Local Array Variable에 저장된다. iload_1와 iload_2를 통하여, Local Array Variable 1, 2번 slot에 저장된 5와 32768를 Operand Stack에 로드한다. 그리고 iadd 명령어를 통해 Operand Stack에 로드된 5와 32768를 pop하면서 더한 값(32773)을 반환한다. 

![image6](/assets/img/posts/31/06.png)

---

## 반환값 전달과 메서드 복귀

ireturn 명령어의 실행으로 add메서드의 결과값(32773)이 반환되어, main메서드 프레임의 Operand Stack에 push된다. 그리고 호출한 메서드의 호출 지점의 바로 다음 명령어의 주소를 저장되어있다. 이 주소가 복귀 주소(Return Address)이다. 현재 메서드의 프레임에 제거하고 복귀 주소를 통하여, 호출 지점 다음 명령어부터 실행을 재개한다.

```java
public int add(int, int);
    descriptor: (II)I
    flags: (0x0001) ACC_PUBLIC
    Code:
      stack=2, locals=3, args_size=3
        ...
         3: ireturn
      LineNumberTable:
        line 7: 0
```

![image7](/assets/img/posts/31/07.png)

istore_2 명령어에 의하여 Operand Stack에서 top이 가리키는 값(32773)이 pop되어 Local Variable Array의 2번 slot에 저장된다.

```java
 public static void main(java.lang.String[]);
    descriptor: ([Ljava/lang/String;)V
    flags: (0x0009) ACC_PUBLIC, ACC_STATIC
    Code:
      stack=3, locals=3, args_size=1
         ...
        15: istore_2
        16: return
}
SourceFile: "Main.java"
```

![image8](/assets/img/posts/31/08.png)

이후, return 명령어가 실행되면 main 메서드 스택에 제거되고 프로그램이 종료된다.

---

**참고자료**

- <https://docs.oracle.com/javase/specs/jvms/se21/html/index.html>
- Inside the Java Virtual Machine (Bill Venners)
