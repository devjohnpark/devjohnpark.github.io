---
title: "[Java] JVM과 OS의 호환성"
date: 2024-05-31 23:34:02 +0900
categories: ["Java", "JVM"]
tags: ["JAVA API", "LINKING", "Linux", "OS", "System call", "java native interface", "java thread model", "jvm", "os library"]
render_with_liquid: false
thumbnail: /assets/img/posts/19/thumb.png
description: "Java로 작성한 프로그램의 독립성을 위해서는 JVM 역할이 필요하다. 결국, JVM은 CPU와 OS에 종속되기 때문이다. 그렇다면 그중 OS의 어떤 부분이 JVM과의 호환이 필요한지를 알아보고, 어떻게 JVM으로 해결했는지 자세하게 파헤쳐볼것이다."
image: /assets/img/posts/19/thumb.png
---

Java로 작성한 프로그램의 독립성을 위해서는 JVM 역할이 필요하다. 결국, JVM은 CPU와 OS에 종속되기 때문이다. 그렇다면 그중 OS의 어떤 부분이 JVM과의 호환이 필요한지를 알아보고, 어떻게 JVM으로 해결했는지 자세하게 파헤쳐볼것이다.

---

## OS의 명령어

아래는 OS의 쉘 명령어(Shell Command)이다. Window와 macOS는 쉘 명령어가 아예 다르며, macOS와 linux는 Unix 기반의 운영 체제이므로 비슷하다. 이처럼, OS 마다 CPU 아키텍처와 호환되게 만든 자신들만의 쉘 명령어 들이 있다.

```
Window
dir           # 현재 디렉토리의 파일과 디렉토리 목록을 출력
cd Desktop    # Desktop 디렉토리로 이동
mkdir new_dir # 새로운 디렉토리를 생성
copy file1.txt file2.txt   # file1.txt를 file2.txt로 복사
move file1.txt new_dir\file1.txt  # file1.txt를 new_dir 디렉토리로 이동
del file.txt  # 파일을 삭제합니다.

macOS
ls              # 현재 디렉토리의 파일과 디렉토리 목록을 출력
cd Desktop      # Desktop 디렉토리로 이동
mkdir new_dir   # 새로운 디렉토리를 생성
cp file1.txt file2.txt   # file1.txt를 file2.txt로 복사
mv file1.txt new_dir/file1.txt  # file1.txt를 new_dir 디렉토리로 이동
rm file.txt     # 파일을 삭제

Linux
ls              # 현재 디렉토리의 파일과 디렉토리 목록을 출력합니다.
cd Documents    # Documents 디렉토리로 이동합니다.
mkdir new_dir   # 새로운 디렉토리를 생성합니다.
cp file1.txt file2.txt   # file1.txt를 file2.txt로 복사합니다.
mv file1.txt new_dir/file1.txt  # file1.txt를 new_dir 디렉토리로 이동합니다.
rm file.txt     # 파일을 삭제합니다.
```

OS는 큰 맥락에서는 제공하는 기능은 같을 수 있지만, 위처럼 OS 마다 명령어가 다르단 것은 실제 구현 기술은 다르단 것을 의미한다. 결국 OS도 프로그램이며, 다른 프로그램들을 관리하고 지원하는 특별한 프로그램인 것인다.

그러므로 당연히 OS 마다 서로 다른 코드로 작성되어 있다. 따라서 프로그램은 OS에게 서비스를 받기 위하여 OS의 어떠한 함수를 호출해야 할 것이다. 이로써, OS에게 서비스를 제공받는 프로그램은 OS 마다 호환이 되게 구현이 되어야한다.

---

## OS 라이브러리

#### C Standard Library

프로그램은 OS을 통해서 시스템 자원(CPU, Memory, Disk 등)을 할당 받고 실행되어서 프로세스가 된다. 프로세스가 된 뒤에는 프로세스 관리(생성 및 종료, 스케줄링), I/O 시스템(입출력 장치, 네트워크 통신, 파일 시스템) 등을 제공받는다. 이는 직접 하드웨어와 상호작용하지 않고, OS가 제공하는 추상화된 인터페이스를 통해 필요한 작업을 수행할 수 있도록 해준다. 이러한 기능을 제공하기 위하여 OS 라이브러리를 제공한다.

Linux는 C Standard Library인 glibc을 쓰고, Windows는 Standard Library로 Microsoft C 런타임 라이브러리(CRT)를 쓴다. 서버에서는 오픈소스인 리눅스를 주로 쓰기 때문에 Linux의 표준 C 라이브러리인, glibc에 대해서 다룰것이다.

Linux의 커널은 대부분 C언어로 작성되어 있다. Linux에서 표준 C언어 라이브러리인 glibc가 포함되어 있다. glibc는 GNU 프로젝트의 Standard Library C의 준말이다. 

![C Standard Library](/assets/img/posts/19/01.png)

아래는 명령어 실행화면은 ubuntu에서 ldd (list dynamic dependencies) 명령어를 실행시켜서 링킹된 공유 라이브러리(libc.so 등) 확인할 수 있다. 해당 명령어는 OS에 설치된 JVM을 실행시키는 명령줄 도구 프로그램인 java 실행 파일의 의존하는 동적 라이브러리를 나열하라는 것이다.

![C Standard Library](/assets/img/posts/19/02.png)

시스템 콜은 CPU 아키텍처에 종속되어 어셈블리 코드를 사용하여 호출해야한다. 그리하여 OS는 내부적으로 시스템 콜을 호출을 하는 함수를 제공한다. glibc에서는 시스템 콜의 wrapper 함수를 제공한다. 이 함수는 각 아키텍처별로 존재하므로, C언어로 이 함수만 호출하면된다.

#### OS API

각 OS는 고유한 System Call과 여러 기능의 API(Application Programming Interface)를 라이브러리로 제공한다. POSIX API는 표준 C언어 라이브러리인 glibc에 포함되어 있다.

Window의 라이브러리에는 Window API가 있고, Linux의 라이브러리는 POSIX API(Unix 계열)가 있다. 아래는 Windows와 Linux는 각각의 API를 통해 파일을 열고 닫는 코드이다. 서로 코드가 다른 것을 볼 수 있다.

**Window API**

```java
#include <windows.h>

void openFileWindows() {
    HANDLE hFile;
    hFile = CreateFile("example.txt",                // 파일 이름
                       GENERIC_READ,                 // 읽기 권한
                       0,                            // 공유 모드
                       NULL,                         // 보안 속성
                       OPEN_EXISTING,                // 파일이 존재할 때만 열기
                       FILE_ATTRIBUTE_NORMAL,        // 파일 속성
                       NULL);                        // 템플릿 파일 핸들

    if (hFile == INVALID_HANDLE_VALUE) {
        // 오류 처리
    }

    // 파일 수정

    // 파일 사용 후 닫기
    CloseHandle(hFile);
}
```

**POSIX API**

```java
#include <fcntl.h>
#include <unistd.h>

void openFileLinux() {
    int fd;
    fd = open("example.txt", O_RDONLY);              // 파일 이름과 읽기 전용 모드

    if (fd == -1) {
        // 오류 처리
    }

    // 파일 사용 후 닫기
    close(fd);
}
```

WinAPI는 CreateFile 함수를 사용하고, POSIX API는 open 함수를 사용한다. 이러한 API는 운영 체제의 기능을 제공하며, 라이브러리 형태로 제공되어 응용 프로그램에서 호출할 수 있다.

---

## Java API와 OS Library

#### Java Standard API & JNI(Java Native Interface)

Java Standard API는 위와 같은 OS Standard Library를 사용하여 OS한테 서비스를 제공받는다.

정확하게는 Java API는 OS Library 위에서 고수준(사용자 혹은 어플리케이션 계층)의 추상화 계층을 통하여, 파일 입출력, 네트워킹, 스레드 생성 및 관리 등을 일관된 인터페이스로 사용할 수 있게 한다.

그것을 가능하게 해준 것이 JVM의 JNI(Java Native Interface)이다. JNI는 네이티브 코드(C, C++)로 작성된 함수와 Java로 작성된 메소드의 맵핑된 인터페이스이다. 

![Java Standard API & JNI(Java Native Interface)](/assets/img/posts/19/03.png)

#### Native Method & Native Library

리눅스에서 실행되는 Java Application은 JVM의 JNI를 통해 네이티브 메소드를 호출하여, 링킹된 glibc(native library)의 함수를 호출하고, 그 결과를 Java Application으로 반환한다. 네이티브 메소드는 C나 C++언어로 작성되있기 때문에, 표준 C 라이브러리인 glibc을 호출이 가능한 것이다. 

![Native Method & Native Library](/assets/img/posts/19/04.png)

#### Java의 Method Call에서 OS의 System Call과 작업 수행까지

예를들어, Java API 중 java.lang.Thread 패키지는 OS의 스레드 추상화하고 상호 작용하기 위해 여러 클래스와 메서드를 제공한다. 아래의 코드에서는 Thread 클래스의 start() 메서드가 있다.

```java
public static void main(String[] args) {
    Thread thread = new Thread(() -> {
        // 스레드가 실행할 작업
        System.out.println("Hello from another thread!");
    });
    thread.start(); // 스레드 시작
}
```

start() 메서드를 호출하면 유저 스레드 생성을 하고, JVM의 JNI를 통해서 네이티브 메서드을 호출한다. 그러면 커널모드 전환을 위해서 링킹된 glibc 라이브러리에서 시스템 콜의 wrapper 함수를 호출한다. 이후 OS에서 커널 스레드를 생성하고 유저 스레드와 매핑하여 작업을 수행한다. 

![Java의 Method Call에서 OS의 System Call과 작업 수행까지](/assets/img/posts/19/05.png)

---

## OS의 실행 파일의 형식의 차이

프로그램이 실행될려면 OS의 실행 파일의 형식(format)도 일치해야한다. 실행 파일의 형식이 다르단 것은 저장과 실행에서의 차이로 이어진다. OS에 의하여, 저장된 실행 파일이 실행 되어서 프로세스가 되는 과정이 수행되기 때문이다.

저장 관점에는 실행 파일은 해당 파일 시스템(File System)에서 지원하는 기능 및 구조를 따른다. 실행 관점에서는 실행 파일의 포맷에 따라 로딩(Loding)와 링킹(Linking)하여 실행하는 방식의 차이가 있다. 여기서 로딩이란, 실행 파일을 디스크에서 메모리로 적재하는 과정이다. 그리고 링킹은 소스코드 파일을 실행시키기 위해서 라이브러리를 연결시켜서 하나의 실행 가능한 프로그램으로 결합하는 과정이다. 이렇게 링킹이 수행되면 실행파일이 된다.

Window는 PE(Portable Executable) 포맷이며, 실행 파일의 확장자명 .exe 이다.

Linux는 ELF(Executable and Linkable Format)이며, 확장자명이 없는 바이너리 실행 파일이다.

아래는 순서대로 Window와 Linux에서 실행 파일이 메모리에 적재된 상태이다. 직관적으로 봐도 다른 것을 볼 수 있다.

**PE(Portable Executable)** 

![OS의 실행 파일의 형식의 차이](/assets/img/posts/19/06.png)

**ELF(Executable and Linkable Format)** 

![OS의 실행 파일의 형식의 차이](/assets/img/posts/19/07.png)
