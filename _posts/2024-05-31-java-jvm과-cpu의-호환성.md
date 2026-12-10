---
title: "[Java] JVM과 CPU의 호환성"
date: 2024-05-31 23:19:28 +0900
categories: ["Java", "JVM"]
tags: ["CISC", "CPU", "RISC", "arm", "computer architecture", "cpu architecture", "instruction", "jvm interpreter", "jvm jit compiler", "x86"]
render_with_liquid: false
thumbnail: /assets/img/posts/18/thumb.png
description: "Java로 작성한 프로그램의 독립성을 위해서는 JVM 역할이 필요하다. 결국, JVM은 CPU와 OS에 종속되기 때문이다. 그렇다면 그중 CPU의 어떤 부분이 JVM과의 호환이 필요한지를 알아보고, 어떻게 JVM으로 해결했는지 자세하게 파헤쳐볼것이다."
image: /assets/img/posts/18/thumb.png
---

Java로 작성한 프로그램의 독립성을 위해서는 JVM 역할이 필요하다. 결국, JVM은 CPU와 OS에 종속되기 때문이다. 그렇다면 그중 CPU의 어떤 부분이 JVM과의 호환이 필요한지를 알아보고, 어떻게 JVM으로 해결했는지 자세하게 파헤쳐볼것이다.

---

## 명령어와 CPU 아키텍처

#### 명령어와 폰노이만 구조

컴퓨터는 연산을 수행하는 기계이며, 프로그램은 명령어(Instruction)들의 연속된 연산으로 실행된다. 명령어는 +/-과 같은 연산과, 1 + 2의 식에서 연산할 대상인 1과 2 처럼 데이터가 있을 것이다. 그리하여 폰노이만은 **명령을 내리는 놈**인 제어장치(Control Unit), **연산을 하는 놈**인 산술/논리 장치(Arithmetic Logic Unit), **데이터를 저장하는 놈**인 메모리(Memory)으로 역할을 분리하여, 아래의 폰노이만 구조를 생각해낸 것이 아닌가 싶다. 

![명령어와 폰노이만 구조](/assets/img/posts/18/01.png)

그러므로 명령어는 어떤 종류의 연산인지, 해당 연산에는 어떤 데이터가 필요한지 알아야한다. 따라서 **명령어 실행에 필요한 데이터**가 메모리의 어느 위치에 있는지 알아야할 것이다. 또한 **실행할 명령어**도 메모리의 어느 위치에 있는지도 필요할 것이다. 프로그램의 코드는 실행되면, 명령어가 되어 메모리에 올라가기 때문이다.

이러한 프로그램의 실행 호름 상태(명령어와 데이터)를 어디에 위치하는지를 저장하는 것이 레지스터(Register)의 역할이다. 레지스터에는 일반적으로 PC(Program Counter), AC(Accumulator), MAR(Memory Addresss Reigser), IR(Intruction Register), MBR(Memory Buffer Register)가 있다. 

![명령어와 폰노이만 구조](/assets/img/posts/18/02.png)

#### 명령어 구조

명령어 구조를 살펴보자. 명령어(Instruction)은 크게 연산 코드(Operation Code, Opcode), 오퍼랜드(Operand), 주소 모드(Addressing Mode)로 이루어져있다. 

![명령어 구조](/assets/img/posts/18/03.png)

- 연산 코드: LOAD, ADD 등 수행할 연산을 뜻한다.
- 오퍼랜드: 연산을 수행할 대상(2, 3과 같은 숫자)이나 대상이 저장된 메모리나 레지스터의 주소이다.
- 주소 모드: 오퍼랜드의 주소를 지정하는 방식을 설정한 값이며, 오퍼랜드에 대해 어떻게 접근하는 방식의 차이가 있다.

#### 명령어 구조에 따른 CPU 설계

수행할 연산(opcode)은 사칙연산뿐만 아니라 다양한 연산이 존재한다.

예를 들어, 인텔사의 CPU는 서버, 데스크탑을 지원하기 위해 복잡한 연산에 필요한 명령어들을 만들었다. 반면에 ARM Holdings plc사의 CPU는 모바일이나 임베디드에 적합하도록 낮은 전력을 사용하여 배터리 수명을 늘리고 발열이 적도록 만들고자 하였다. 그러므로 단순한 연산을 처리하는 간소화된 명령어를 설계하였다. 이렇게 CPU를 제조할때, CPU를 탑재할 컴퓨터의 용도에 맞게 명령어를 설계한다.

그러므로 명령어의 복장성과 다양성에 따라서, **연산의 종류**가 달라지고 **피연산자의 개수**도 달라진다. 따라서 프로그램의 실행 호름 상태(명령어와 데이터)를 저장하는 **레지스터의 종류와 개수**도 달라진다. 그에 따라 **레지스터와 메모리 접근 방식(주소 지정 방식)**도 달라지게 된다.

이렇게 명령어의 구조가 달라질 수 있으며, 명령어의 구조에 맞게 이해하고 수행하기 위한 **CPU의 설계**가 달라진다. 따라서 명령어 세트(모음)에 맞게 CPU Architecture 방식이 달라져, 명령어 집합 구조(Instruction Set Architecture)라고 한다.

명령어 집합 구조(ISA)에는 대표적으로 CISC(Complex Instruction Set Computer)와 RISC(Reduced Instruction Set Computer)가 있다. CISC는 비교적 복잡하고 긴 명령어이고, 명령어의 개수가 많다. RISC는 비교적 간단하고 짧은 명령어이고, 명령어 개수가 적다.

---

## 명령어 집합 구조(ISA)에 따른 CPU 아키텍처

이러한 명령어 집합 구조(ISA)가 다르면, 이전에 설명했던 **레지스터의 종류 및 개수와 레지스터와 메모리 접근 방식**뿐만 아니라 복합적으로 많은 요소 들이 달라진다.

#### 명령어 차이에 따른 해석 방식의 차이

명령어 집합 구조(ISA)에 따라 명령어를 어떻게 이해하고 수행해야하는지 다르기 때문에, **명령어를 해석하는 방식**도 달라질것이다. CPU 내부의 제어 장치(Control Unit)는 명령어를 해석하고 제어 신호를 보낸다. 그러므로 **명령어 집합 구조(ISA)에 따라 제어 장치도 다르게 설계한다는 것**을 의미한다. 

![명령어 차이에 따른 해석 방식의 차이](/assets/img/posts/18/04.png)

#### 명령어 복잡성에 따른 파이프라인의 차이

제어 장치는 **클럭 단위**로 명령어를 해석하여 CPU 내부(ALU, Register)과 외부(Memory, Disk)로 명령을 수행하라는 신호를 보낸다. 그리하여 명령어의 설계 방식에 따라서 복잡한 명령어의 수행에는 여러 클럭 주기가 소요되고 간단한 명령어의 수행에는 짧은 클럭 주기가 소요된다.

명령어의 수행은 인출(Fetch) -> 해석(Decode) -> 실행(Excute) -> 저장(Write Back) 같은 과정으로 진행된다. 명령어 집합 구조(ISA) 따라서 각 단계(인출, 해석, 실행, 저장)의 수행 시간(클럭 주기)이 달라진다. 여러개의 명령어가 지체 없이 일괄 수행되는 것을 명령어 파이프라인(Pipeline)이라 한다. 

![명령어 복잡성에 따른 파이프라인의 차이](/assets/img/posts/18/05.png)

명령어 집합 구조(ISA) 따라 **명령어의 길이와 연산의 복잡성**에 다르기 때문에, 명령어 파이프라인 과정도 최적화가 필요하다. 

![명령어 복잡성에 따른 파이프라인의 차이](/assets/img/posts/18/06.png)

이렇게 명령어 집합 구조(ISA)에 맞게 레지스터 종류 및 개수와 레지스터와 메모리 접근 방식, 제어 장치의 명령어 해석 방식과 명령어 파이프라인 등을 고려하여 CPU 아키텍처를 설계해야한다.

대표적인 CPU 아키텍처는 x86과 ARM이 있다. x86 아키텍쳐는 CISC을 채택하였다. 그에 반해, ARM 아키텍처는 RISC 채택하였다. CPU의 명령어는 x86이나 ARM 같은 아키텍쳐와 호환되는 0과 1로 구성된 기계어(Machine Code)로 실행된다. 아키텍쳐와 호환되는 기계어를 강조해서 Native Machine Code라고도 부른다.

---

## x86-64과 ARM64 아키텍처의 어셈블리어

다음은 동일한 C언어 코드를 x86-64과 ARM64 아키턱처에 해당하는 명령어의 어셈블리어(Assembly Language)로 변환한 형태이다. 어셈블리어는 저수준 언어로서 하드웨어를 직접 제어할수 있다. 어셈블리어는 기계어와 1:1로 맵핑되어 실행된다.

```java
#include <stdio.h>

int main() {
    int a = 10;
    int b = 20;
    int c = 30;
    int result = a + b + c;
    return 0;
}
```

아래의 mov, add는 가장 기본적인 사칙 연산의 opcode이므로 겹치고 다른 opcode도 보인다. 그리고 operand는 레지스터 종류와 개수에 따라 다른 것을 볼 수 있다. 이렇게 CPU 아키텍처에 따라 명령어도 달라서 어셈블리어도 다른 것을 알 수 있다.

```
x86-64
mov eax, 10         // a = 10
mov ebx, 20         // b = 20
mov ecx, 30         // c = 30
imul ebx, ecx       // b * c
add eax, ebx        // a + (b * c)
xor eax, eax        // Return 0
ret                 // Return to caller

ARM64 Instruction
MOV X0, #10       // a = 10
MOV X1, #20       // b = 20
MOV X2, #30       // c = 30
MUL X1, X1, X2    // b * c
ADD X0, X0, X1    // a + (b * c)
RET               // Return
```

그리고 CPU의 스펙(레지스터 크기)에 따라 32bit' 와 64bit로 구분된다. 이는 한번에 처리할 수 있는 데이터의 크기이다. 그리하여 Windows는 주로 x86(32bit) 및 x64(64bit) 아키텍처를 지원하고 Linux는 ARM(32bit), ARM64(64bit), x86, x86-64와 같이 더 다양한 하드웨어 아키텍처를 지원한다.

---

## JVM과 CPU의 호환

이로써, 바이트 코드는 JVM에서 CPU 아키텍처의 명령어로 변환되어야 CPU에서 실행이 가능하다는 것을 알 수 있었다. 이제는 JVM의 Interpreter와 JIT Compiler가 어떻게 바이트 코드를 실행시키는지에 대해서 알아보자. 

![JVM과 CPU의 호환](/assets/img/posts/18/07.png)

#### Interpreter

JVM의 인터프리터(Interpreter)는 바이트 코드를 한줄 한줄씩 해석하여 CPU 아키텍처에 맞는 기계어(machine code)를 실행시킨다. **하지만 바이트 코드는 CPU 아키텍쳐와 독립적이 코드인데, 인터프리터는 한줄씩 읽으며 바로 실행이 가능한 이유는 무엇일까?**

JVM의 인터프리터(Interpreter)는 바이트 코드를 한줄 한줄씩 해석하여 실행시킨다. **하지만 바이트 코드는 CPU 아키텍쳐와 독립적이 코드인데, 인터프리터는 한줄씩 읽으며 바로 실행이 가능한 이유는 무엇일까?**

예를 들어서 설명하자면, 다음 main()메서드 내의 int 타입 지역 변수끼리 덧셈 연산을 하고 결과값을 출력하는 코드를 컴파일하면 아래의 바이트 코드로 변환된다.

```java
public static void main(String[] args) {    
    int x = 1;  
    int y = 2;  
    int z = x + y;  
    System.out.println(z);  
}
```

```java
0: iconst_1
1: istore_1
2: iconst_2
3: istore_2
4: iload_1
5: iload_2
6: iadd
7: istore_3
8: getstatic     #7                  // Field java/lang/System.out:Ljava/io/PrintStream;
11: iload_3
12: invokevirtual #13                 // Method java/io/PrintStream.println:(I)V
15: return
```

바이트 코드 중에서 스택 상위 두 정수값을 더하는 명령어의 opcode인 iadd는 ARM 아키텍쳐의 CPU에서 실행된다면, 기계어와 1대1로 맵핑되는 ADD 어셈블리어로 실행되어야한다.

실제로 JVM 인터프리터에서 iadd는 매크로 어셈블리어를 통해 add 어셈블리어로 변환되고 기계어로 인코딩되어 실행된다. 실제 동작을 알아보기 위해서는 코드를 분석해야한다.

아래부터는 OpenJDK(<https://github.com/openjdk/jdk)의> 소스코드이다. 바이트 코드 iadd를 ARM 32 비트 명령어로 변환하는 과정을 살펴볼것이다.

JVM 인터프리터가 자바의 여러 바이트코드를 해석하는데 사용하는 템플릿 파일의 일부 코드이다.

```java
// /openjdk/jdk/src/hotspot/share/interpreter/templateTable.cpp

// Java spec bytecodes ubcp|disp|clvm|iswd   in out generator argument
def(Bytecodes::_iadd , ____|____|____|____, itos, itos, iop2 , add);
```

위의 코드에서 def 매크로는 자바 바이트코드의 opcode iadd와 ARM 어셈블리어의 opcode add를 매핑하는 역할을 한다. 그리고 interpreter 디렉터리 내에 templateTable 클래스애서 주어진 코드 주석에서 iop2(instruction opcode)가 'generator'로 언급되어 있는 것을 볼수 있다. 'generator' 의미는 iop2 함수가 자바 바이트코드 명령어를 처리하고 이에 대응하는 어셈블리어 또는 기계어 코드를 생성하여 실행하는 역할을 한다는 뜻한다. 이렇게 JVM 인터프리터에 의해 해석되고, 이 다음부터 적절한 내부 루틴을 호출하게 된다.

TemplateTable 클래스의 iop2라는 함수를 정의한 코드이다. 호출된 iop2 함수는 Operation 타입의 인자로 add가 넘어가고, switch문에서 __ add_32 (R0_tos, arg1, arg2) 매크로 함수를 호출한다. 이는 정의된 add_32(R0_tos, arg1, arg2) 함수가 호출된다.

```java
// /openjdk/jdk/src/hotspot/cpu/arm/templateTable_arm.cpp
void TemplateTable::iop2(Operation op) {
    transition(itos, itos);

    const Register arg1 = R1_tmp;
    const Register arg2 = R0_tos;

    __ pop_i(arg1);

    switch (op) {
        case add : __ add_32 (R0_tos, arg1, arg2); break;
        case sub : __ sub_32 (R0_tos, arg1, arg2); break;
        case mul : __ mul_32 (R0_tos, arg1, arg2); break;
        case _and : __ and_32 (R0_tos, arg1, arg2); break;
        case _or : __ orr_32 (R0_tos, arg1, arg2); break;
        case _xor : __ eor_32 (R0_tos, arg1, arg2); break;
        case shl : __ andr(arg2, arg2, 0x1f); __ mov (R0_tos, AsmOperand(arg1, lsl, arg2)); break;
        case shr : __ andr(arg2, arg2, 0x1f); __ mov (R0_tos, AsmOperand(arg1, asr, arg2)); break;
        case ushr : __ andr(arg2, arg2, 0x1f); __ mov (R0_tos, AsmOperand(arg1, lsr, arg2)); break;
        default : ShouldNotReachHere();

    }
}
```

add_32 함수가 호출되어, ARM_INSTR_3 매크로는 주어진 인자들로 add_32 함수를 구현된다.

```java
// /openjdk/jdk/src/hotspot/cpu/arm/macroAssembler_arm.hpp

#define ARM_INSTR_3(common_mnemonic, arm32_mnemonic, arg1_type, arg2_type, arg3_type) \

    void common_mnemonic(arg1_type arg1, arg2_type arg2, arg3_type arg3) { \
        arm32_mnemonic(arg1, arg2, arg3); \
    }

    ARM_INSTR_3(add_32, add, Register, Register, int)

#undef ARM_INSTR_3
```

위의 매크로 호출로 다음과 같은 함수를 생성된다. 그리고 add_32 함수는 add 함수를 호출된다.

```java
void add_32(Register arg1, Register arg2, int arg3) {
    add(arg1, arg2, arg3);
}
```

add 함수는 F(add, 4) 매크로에 의해 생성된 함수이며, F(add, 4) 매크로는 add 함수를 구현한다.

```java
// /openjdk/jdk/src/hotspot/cpu/arm/assembler_arm_32.hpp
// Arithmetic instructions
#define F(mnemonic, opcode) 

    void mnemonic(Register rd, Register rn, AsmOperand operand, AsmCondition cond = al) { 
        emit_int32(cond << 28 | opcode << 21 | rn->encoding() << 16 | rd->encoding() << 12 | operand.encoding()); 

    } 

    F(andr, 0)
    F(eor, 1)
    F(sub, 2)
    F(rsb, 3)
    F(add, 4)
    F(adc, 5)
    F(sbc, 6)
    F(rsc, 7)
    F(orr, 12)
    F(bic, 14)

#undef F
```

이렇게 생성된 add 함수를 호출하여 ARM 어셈블리어로 구성된 명령어를 인코딩하고, 이 인코딩된 명령어는 emit_int32 함수를 통해 코드 버퍼에 저장되거나 CPU에 전달되어 실행된다.

```java
void add(Register rd, Register rn, Operand operand, Condition cond = al) {
    emit_int32(cond << 28 | 4 << 21 | rn.encoding() << 16 | rd.encoding() << 12 | operand.encoding());
}
```

이로써 JVM 인터프리터가 어떻게 바이트 코드의 opcode를 CPU 아키텍처에 맞는 어셈블리어로 변환되고 기계어로 인코딩되어 실행되는지 알 수 있었다.

#### JIT(Just In Time) Compiler

또한 바이트 코드에서 메서드가 호출될 때마다, 프로파일러(Profiler)가 해당 카운터를 증가시키고 카운터를 유지한다. 특정 임계값에 도달하면 해당 메서드를 'HOT' 으로 간주한다. 'HOT' 으로 식별되면, JIT 컴파일러는 해당 바이트 코드를 네이티브 머신 코드(Native Machine Code)로 컴파일하여 최적화를 시킨다. 이는 직접적으로 CPU 아키텍처의 명령어로 변환시키는 것이며, 즉시 CPU가 실행 시킬수 있어 성능이 크게 향상된다. 이렇게 프로그램 실행 시점에 바이트 코드를 컴파일을 하여서 'Just In Time'이라 붙였다.

이렇게 JVM 마다 CPU 아키텍처에 호환되는 명령어로 변환해주기 때문에, Java 소스코드는 CPU 아키턱처와 호환되는 JVM에서만 실행되면 된다.

---

**참고자료**

- <https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-6.html>
