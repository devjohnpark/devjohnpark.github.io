---
title: "[Java] CLI와 IntelliJ 소스코드 실행 비교"
date: 2024-07-08 22:41:44 +0900
categories: ["Java", "Java Language"]
tags: ["IntelliJ", "JAVA API", "JAVA_HOME", "JDK", "build tool", "classfile", "classpath", "gradle"]
render_with_liquid: false
thumbnail: /assets/img/posts/45/thumb.png
description: "Java 소스코드를 작성하고 실행하기 위해서는 특정 경로에 컴파일된 클래스 파일을 저장하고, 클래스 파일을 올바르게 참조하여 실행하도록 클래스 경로(CLASSPATH)를 설정한다."
image: /assets/img/posts/45/thumb.png
---

Java 소스코드를 작성하고 실행하기 위해서는 특정 경로에 컴파일된 클래스 파일을 저장하고, 클래스 파일을 올바르게 참조하여 실행하도록 클래스 경로(CLASSPATH)를 설정한다. 이 글에서는 CLI(Command Line Interface) 환경에서 소스코드를 컴파일하고 실행하는 방법과 IntelliJ IDEA와 같은 통합 개발 환경(IDE)에서 소스코드 실행 버튼만 누르면, 어떻게 자동으로 실행되는지에 대해 설명한다.

## CLI 소스코드 실행 환경 설정 및 실행

#### 소스코드 컴파일 후 특정 경로에 저장

작성한 소스코드를 실행하기 위하여, 특정 디렉터리 경로에 컴파일한 클래스 파일(.class)로 저장해야한다.

```java
package com.shop.book

class Test {
    public static void main(String[] args) {
        System.out.println("Test");
    }
}
```

java compiler로 -d(destination) 옵션을 통해 지정한 패키지 경로를 찾아, 소스파일을 컴파일하여 클래스 파일을 생성하는 명령어이다. 만일, 기존의 디렉토리가 존재하지 않으면 디렉토리 생성을 해준다. -d옵션 뒤에는 해당 패키지의 루트 디렉터리의 경로를 지정한다.

```bash
javac -d [root_directory_of_package] [source_file_name].java
```

위의 소스코드에 대한 클래스 파일을 out 디렉터리 하위에 저장한다면, 아래의 명령어와 같고 클래스파일은 다음과 같은 경로에 저장된다.

```bash
javac -d out Test.java
```

```java
out
└── com
    └── shop
        └── book
            └── Test.class
```

아래와 같이 현재 디렉토리 표현인 .으로 설정하면, 해당 예시의 현재 경로는 /usr/lib/jvm/java-21-openjdk-amd64이다. 패키지의 루트 디렉터리의 경로를 /usr/lib/jvm/java-21-openjdk-amd64로 지정하는 것이다.

```bash
root@ubuntuserver:/usr/lib/jvm/java-21-openjdk-amd64# javac -d . [source_file_name.java]
```

그렇다면 컴파일된 클래스 파일이 저장 경로는, 패키지의 루트 디렉터리의 경로(현재 디렉터리 경로))에서 패키지 경로(package com.shop.book)까지 반영되어 /usr/lib/jvm/java-21-openjdk-amd64/com/shop/book 디렉터리에 Test.class가 저장된다.

#### 클래스 경로(CLASSPATH) 지정

**패키지 루트 디렉터리를 클래스 패스(CLASSPATH)에 포함시켜, 자바 어플리케이션을 실행시키는 java 프로그램이 CLASSPATH을 기점으로 하위에 저장된 클래스명을 찾을 수 있다.**

**java 소스코드를 실행시키기 위해서, 개발자가 작성한 클래스 파일과 해당 클래스 파일에서 가져다 쓰는 Java API인 표준 라이브러리의 여러 클래스가 필요하다. 따라서 java 프로그램은 개발자가 작성한 클래스 파일과 Java API인 표준 라이브러리를 읽기 위해서, 해당 리소스에 대한 경로 지정이 필요하다. 이를 위해 클래스의 경로를 저장하는 환경 변수(environment variable)인 CLASSPATH가 있다.**

**환경 변수는 시스템(OS)과 프로그램(Application) 간의 중요한 설정 정보를 전달하는 역할을 하며, 프로그램 실행 시 환경 변수가 자동으로 전달된다. 이후 프로그램은 환경 변수를 통해 필요한 리소스를 참조하여 사용할 수 있다.**

CLASSPATH에 **패키지의 루트 디렉터리 경로**와 **라이브러리 경로**를 지정해준다. 따로 CLASSPATH를 지정하지 않는다면, 디폴트로 현재 디렉토리(.)로 설정된다. 프로덕션 환경에서는 성능 최적화를 위해, CLASSPATH 경로를 필요한 리소스만 명확히 지정하도록 하는 것이 좋다. **클래스 파일을 검색하여 동적으로 로딩하기 때문이다.** 그리고 현재 디렉토리에 많은 파일이 포함되어 있으면, 리소스를 찾는 데 시간이 더 걸릴수 있다.

**Java API인 표준 라이브러리 클래스**나 **작성한 클래스 파일**은 일반적으로 JDK 디렉터리 하위에 저장하고, JDK 디렉터리 경로를 JAVA_HOME으로 설정한다. JAVA_HOME은 Java Development Kit(JDK)의 설치 디렉토리를 가리키는 환경 변수이다. 이 변수를 참조하여 개발 도구(javac, jdb)와 빌드 도구(Gradle, Maven)는 JDK를 올바르게 참조하고 사용할 수 있으며, 자바 애플리케이션의 개발과 실행을 원활히 진행할 수 있다.

Java 8까지는 Java API인 표준 라이브러리 클래스 rt.jar 파일로 압축되어 제공되었다. 그러나 Java 9부터 모듈 시스템이 도입되어서 여러 모듈로 나뉘어 관리되며, 모듈은 .jmod 형식으로 제공된다. 이 모듈들은 JAVA_HOME/jmods 디렉터리에 모듈화되어 포함된다. 

![클래스 경로(CLASSPATH) 지정](/assets/img/posts/45/01.png)

아래는 리눅스에서 설정하는 환경변수이다.

```bash
# 사용자 마다 설정
view ~/.bash_profile
source ~/.bash_profile

# 시스템 전역으로 설정
view /etc/profile
source /etc/profile

# : 으로 경로 구분
# 현재 디렉터리 경로: .
export JAVA_HOME=/usr/lib/jvm/temurin-21
export PATH=$PATH:$JAVA_HOME/bin
export CLASSPATH=.:$JAVA_HOME/:[작성한 클래스 파일이 저장된 패키지의 루트 디렉터리 경로]

# CLASSPATH 설정 확인
echo $CLASSPATH
```

이렇게 설정된 CLASSPATH는 자바 프로그램을 실행시 자동으로 사용되며, CLASSPATH를 사용하여 필요한 클래스 파일과 라이브러리를 찾는다. 만일, 클래스 파일(.class)이 CLASSPATH에 존재하지 않는다면 JVM은 ClassNotFoundException이 발생하게 된다.

#### java 프로그램 실행

이제 패키지의 루트 디렉터리인 CLASSPATH가 설정되었으므로, 클래스명(com.shop.book.Main)을 사용하여 클래스 파일을 실행시킬 준비를 마쳤다. JDK의 bin 디렉터리의 바이너러로 구성된 실행파일인 java를 사용하여, 클래스명을 포함한 명령어로 클래스 파일(Main.class)을 실행할 수 있다.

```bash
java com.shop.book.Main
```

자바에서 제공하는 위의 java 프로그램은 자바 애플리케이션을 실행하기 위해 자바 가상 머신(JVM)을 시작하고 관리하는 프로그램이다. 위의 명령어가 실행되면, JVM이 메모리에 로드되어 자바 바이트코드를 실행할 수 있는 환경을 갖춰지고, 바이트 코드로 구성된 클래스 파일(Main.class)을 로드하고 링킹한다. 이후 해당 클래스의 public static void main(String[] args) 메서드를 호출하여 프로그램 실행을 시작한다.

---

## IDE의 소스코드 실행 환경

**IntelliJ 빌드 시스템은 java 코드를 실행 할 때 컴파일 과정과 실행 과정을 한번에 자동으로 처리해준다. 하지만 원래\위에서 처럼, java 소스코드를 실행시키기 위해서는 javac 프로그램을 직접 사용하여 컴파일 후에 컴파일된 클래스 파일을 java 프로그램으로 실행시켜야 한다. 그러나 intellij에서는 java 소스코드를 실행 할 때 이 과정을 자동으로 처리해준다.** 이를 어떻게 수행하였는지 알아보기 위해 IntelliJ IDEA 소스코드 실행 환경 출력문 분석하였다.

다음 내용은 IntelliJ IDEA에서 com.shop.book.Main.java 를 실행했을 때, 콘솔에서 실행 환경에 대한 내용을 출력한다.

```bash
/Library/Java/JavaVirtualMachines/temurin-21/Contents/Home/bin/java -javaagent:/Applications/IntelliJ IDEA.app/Contents/lib/idea_rt.jar=57693:/Applications/IntelliJ IDEA.app/Contents/bin -Dfile.encoding=UTF-8 -Dsun.stdout.encoding=UTF-8 -Dsun.stderr.encoding=UTF-8 -classpath /Documents/dev/backend/java/out/production/java-study com.shop.book.Main
```

#### 1. Java 실행 파일 위치

/Library/Java/JavaVirtualMachines/temurin-21/Contents/Home/bin/java -> temurin-21버전의 java 실행 파일을 사용한다.

#### 2. Java 에이전트 설정

/Applications/IntelliJIDEA.app/Contents/lib/idea_rt.jar=57693:/Applications/IntelliJ IDEA.app/Contents/bin -> IntelliJ IDEA의 원격 디버거 에이전트를 설정하여 포트 57693을 통해서, Debugger와 JVM 간의 통신을 하여 debugging을 할 수 있도록 한다.

#### 3. 파일 인코딩 설정

-Dfile.encoding=UTF-8 -Dsun.stdout.encoding=UTF-8 -Dsun.stderr.encoding=UTF-8 -> 파일 인코딩, 표준 출력, 표준 오류 출력을 UTF-8로 설정한다.

#### 4. Class Path 설정

-classpath /Documents/dev/backend/java/out/production/java-study -> 클래스 파일이 위치한 경로를 설정되어있다. 이 경로에는 com.shop.book.Main 클래스가 포함된 컴파일된 여러 클래스 파일이 있다.

IntelliJ IDEA는 프로젝트를 생성하거나 열 때, 프로젝트 구조를 분석한다. 이 과정에서 프로젝트의 소스 파일, 라이브러리, 모듈 등을 파악한다. IntelliJ IDEA에서는 java 소스코드만 실행하는 프로젝트에서는 out(put) 디렉토리에 클래스 파일이 저장된다. 이는 프로젝트 설정에 따라 작성한 소스코드와 라이브러리등이 컴파일된 파일을 어느 경로에 저장할지 자동으로 관리한다.

IntelliJ IDEA는 프로젝트의 설정에 따라서 빌드 툴이자 빌드 시스템인 Maven나 Gradle를 인식하거나 , IntelliJ IDEA 빌드 시스템을 인식한다. Maven나 Gradle와 IntelliJ IDEA 빌드 시스템 모두 CLASSPATH를 자동으로 구성하고 필요한 라이브러리를 자동으로 원격에서 다운받거나 로컬에서 가져온다.

Settinggs > Build, Execution, Deployment에 들어가면, 어떠한 빌드 시스템으로 빌드할지 선택할 수 있다.

![4. Class Path 설정](/assets/img/posts/45/02.png)

IntelliJ IDEA 빌드 시스템을 사용하면, 자동화된 CLASSPATH 설정은 개발자가 복잡한 CLASSPATH 설정을 수동으로 할 필요 없이 빠르게 개발에 집중할 수 있도록 도와준다. 따라서, 대부분의 경우 IntelliJ IDEA가 자동으로 설정하는 CLASSPATH를 사용하면 된다.

빌드 툴인 Gradle, Maven등의 빌드 시스템을 사용하여도 CLASSPATH는 자동으로 설정되며, 해당 도구의 설정 파일 (build.gradle, pom.xml 등)을 기반으로 의존성이 있는 라이브러리나 프레임워크를 다운로드 후에 컴파일 된다면 자동으로 지정된 CLASSPATH에 포함시킨다.

다만, 빌드 툴을 사용하면 의존성 관리, 플러그인 다운로드 등 네트워크를 통해 외부 리소스를 다운로드한다. 그러므로 네트워크 상태가 좋지 않거나 다운로드 받을 라이브러리가 많을 경우에 빌드 속도가 저하되어 프로그램 실행이 느릴 수 있다.

File > Project Structure > Platform Settings > SDKs 으로 들어가면, JDK 디렉터리 경오인 JDK hoem path(JAVA_HOME)와 Sourcepath와 Classpath(CLASSPATH)를 볼 수 있다.

**Sourcepath**

![4. Class Path 설정](/assets/img/posts/45/03.png)

**Classpath**

![4. Class Path 설정](/assets/img/posts/45/04.png)

#### 5. 실행할 클래스

com.shop.book.Main -> 이 클래스가 실제로 실행되는 Main 클래스이다.
