---
title: "[Gradle] Gradle 구성요소와 빌드 과정"
date: 2024-07-09 00:09:27 +0900
categories: ["Build"]
tags: ["Dependency", "Spring Boot", "build", "gradle", "gradle wrapper", "groovy", "jar", "library"]
render_with_liquid: false
thumbnail: /assets/img/posts/46/thumb.png
tistory_url: "https://devjohnpark.tistory.com/entry/Gradle-%EA%B5%AC%EC%84%B1%EC%9A%94%EC%86%8C%EC%99%80-%EB%B9%8C%EB%93%9C-%EA%B3%BC%EC%A0%95"
---

먼저 Gradle 구성 요소와 빌드 과정을 보기전에, 이해하기 쉽도록 간략하게 일반적인 빌드 과정에 대해서 설명하였다.

## Build란?

프로그래머가 작성한 소스코드를 실행 가능한 파일로 만드는 과정을 빌드(build)라고 한다. 

![image1](/assets/img/posts/46/01.png)

프로그래머는 소스코드를 작성한다. 컴파일은 인간이 이해하기 쉬운 소스 코드를 컴퓨터와 가까운 코드(어셈블리어, 바이트 코드, 기계어)로 변환하는 단계이다.

빌드는 컴파일 단계를 포함하며, 이후 작성한 소스코드에 필요한 구성 요소(라이브러리나 리소스 파일 등)를 결합하여 실행 가능한 소프트웨어를 만들어내는 과정이다.

빌드까지 마쳤으면, 실행 가능한 파일이 생성되고 실행할 준비가 완료된것이다. 이후 해당 파일을 실행하면 메모리에 로드되고 작성된 프로그램이 프로세스가 된다. 그리고 배포(Deploy)는 사용자들이 이용 가능한 환경에서 빌드된 실행 가능한 파일을 실행시키는 것이다.

---

## Gradle이란?

Gradle은 JVM 위에서 실행되는 java나 kotlin을 위한 빌드 시스템이며, 프로젝트에 필요한 라이브러리를 가져오고, 작성한 소스 코드를 컴파일 후, 테스트를 실행하고, 배포 가능한 형태로 패키징을 수행하는, 일련의 빌드 라이프 사이클을 자동화해주는 빌드 자동화 툴이다. 

![image2](/assets/img/posts/46/02.png)

그리고 빌드시에 프로젝트에 필요한 라이브러리를 자동으로 원격 저장소에서 다운로드받거나 로컬 저장소에서 가져올때, 개발자가 명시한 라이브러리 뿐만아니라 의존관계가 있는 라이브러리까지 다운로드 받을수 있도록 의존성(dependencies)을 관리해준다. 

![image3](/assets/img/posts/46/03.png)

---

## Gradle 구성 요소

다음은 Spring Boot 프로젝트 디렉터리 구조이다. 여러 gradle 관련 파일을 볼 수 있다. 

![image4](/assets/img/posts/46/04.png)

#### 1. setting.gradle

settings.gradle 파일은 Gradle 빌드 시스템에서 멀티 프로젝트 빌드를 설정하는 데 중요한 역할을 한다. 이를 통해 프로젝트 이름을 설정하고 하위 프로젝트를 포함하여, 프로젝트의 디렉토리 구조를 설정할 수 있다. 이는 프로젝트의 디렉터리 구조를 설정하는 작업이므로, Gradle 빌드 초기화 과정에서 settings.gradle 파일을 로드하여서 정의된 설정을 읽어들인다.

다음 예시는 settings.gradle 파일에 작성된 스크립트이며, 멀티 프로젝트 빌드를 설정할 경우이다.

```
// 루트 프로젝트의 이름 설정
rootProject.name = 'my-multi-project'

// 하위 프로젝트 포함
include 'projectA'
include 'projectB'
include 'projectC'
```

아래와 같이 멀티 프로젝트 설정이 없는 경우 루트 프로젝트만 정의된 기본 설정을 사용한다.

```
rootProject.name = 'hello-spring'
```

#### 2. .gradle

다운로드한 의존성의 캐싱을 위한 캐시와, 반복적인 작업을 피하기 위한 빌드 스크립트의 변경 상태 정보를 저장하는 디렉토리이다. 그리하여 Gradle은 캐싱과 반복된 빌드 작업을 피하여, 빠르고 최적화된 빌드를 수행할 수 있다. 첫번째 빌드보다 두번째 빌드가 더 빠른 이유이다.

- **8.8**: 사용 중인 Gradle 버전에 해당하는 캐시 디렉토리이며, Gradle의 버전에 따라 디렉토리 이름이 달라질 수 있다.
- **buildOutputCleanup**: 빌드 결과 정리와 관련된 파일이 저장된다.
- **vcs-1**: 버전 관리 시스템과 관련된 캐시 파일이 저장될 수 있습니다.
- **file-system.probe**: Gradle이 파일 시스템 상태를 추적하기 위해 사용하는 파일이다.

#### 3. gradle/wrapper/gradle-wrapper.jar

**Spring Initiallizer로 프로젝트를 생성하고 실행하였을때, gradle-wrapper.jar 파일이 실행되어서 해당 프로젝트에 호환되는 버전의 Gradle이 자동으로 설치된다.**

JAR(Java ARchive) 파일에는 실행에 필요한 모든 클래스와 리소스가 압축되어있고 java 프로그램을 패키징하고 배포하는 표준 형식이다. 따라서 JVM은 이러한 JAR 파일 내부의 구조를 분석하고 읽어서 실행할 수 있다.

JAR 파일은 ZIP 파일 형식을 기반으로 하며, 여러 클래스 파일, 메타데이터, 리소스 파일 등을 포함할 수 있다.

```
 unzip -l gradle-wrapper.jar
```

- **unzip**: ZIP 형식의 압축 파일을 다루기 위한 유틸리티이다. 이 명령어를 사용하여 ZIP 파일을 압축 해제하거나 목록을 나열할 수 있다.
- **-l**: unzip 명령어의 옵션 중 하나로, 압축을 해제하지 않고 ZIP 파일의 내용을 목록으로 나열하는 옵션이다.
- **gradle-wrapper.jar**: JAR 파일은 ZIP 파일 형식을 기반으로 하기 때문에 unzip 명령어를 사용할 수 있다.

아래의 gradle-wrapper.jar 파일의 여러 클래스에서 org.gradle.wrapper.GradleWrapperMain 클래스가 실행되면, gradle-wrapper.properties 파일을 참조하여 지정된 버전의 배포판 Gradle을 원격으로 다운로드하거나 로컬 캐시에 이미 존재하는 경우 이를 사용한다.

```java
Archive:  gradle-wrapper.jar
  Length      Date    Time    Name
---------  ---------- -----   ----
    10174  01-01-1970 09:00   META-INF/LICENSE
       63  01-01-1970 09:00   META-INF/MANIFEST.MF
      368  01-01-1970 09:00   org/gradle/cli/CommandLineArgumentException.class
      947  01-01-1970 09:00   org/gradle/cli/CommandLineOption.class
     1206  01-01-1970 09:00   org/gradle/cli/CommandLineParser$AfterOptions.class
     1885  01-01-1970 09:00   org/gradle/cli/CommandLineParser$BeforeFirstSubCommand.class
     3682  01-01-1970 09:00   org/gradle/cli/CommandLineParser$KnownOptionParserState.class
     1175  01-01-1970 09:00   
     ...
     4650  01-01-1970 09:00   org/gradle/wrapper/Download.class
      690  01-01-1970 09:00   org/gradle/wrapper/GradleUserHomeLookup.class
    10665  01-01-1970 09:00   org/gradle/wrapper/GradleWrapperMain.class
     5562  01-01-1970 09:00   org/gradle/wrapper/Install$1.class
      487  01-01-1970 09:00   org/gradle/wrapper/Install$InstallCheck.class
     7130  01-01-1970 09:00   org/gradle/wrapper/Install.class
     1054  01-01-1970 09:00   org/gradle/wrapper/Logger.class
      362  01-01-1970 09:00   org/gradle/wrapper/PathAssembler.class
     1614  01-01-1970 09:00   org/gradle/wrapper/SystemPropertiesHandler.class
     1616  01-01-1970 09:00   org/gradle/wrapper/WrapperConfiguration.class
     3269  01-01-1970 09:00   org/gradle/wrapper/WrapperExecutor.class
```

#### 4. gradle/wrapper/gradle-wrapper.properties

Gradle Wrapper의 설정 파일로, 사용할 Gradle의 버전과 다운로드 URL이 지정된다.

```
distributionBase=GRADLE_USER_HOME  
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-8.8-
bin.zip  
networkTimeout=10000  
validateDistributionUrl=true  
zipStoreBase=GRADLE_USER_HOME  
zipStorePath=wrapper/dists
```

gradle-wrapper.jar는 gradle-wrapper.properties 파일의 설정을 읽어 필요한 Gradle 버전을 다운로드하거나 로컬 캐시에서 로드하여 빌드 작업을 수행한다.

#### 5. build.gradle

build.gradle 는 스크립트 파일로, 파일에 정의된 대로 빌드 작업을 수행한다. 프로젝트애 필요한 의존성을 다운로드하고 빌드, 테스트, 패키징, 문서화 등을 포함한 전체 빌드 프로세스를 수행한다.

다음은 build.gradle 파일이며, Gradle 빌드 시스템의 빌드 스크립트이다. build.gradle 파일과 같이.gradle 형식의 파일은 Groovy로 작성된다. JVM은 Groovy를 해석하고 실행할 수 있어서, 빌드 스크립트가 실행될수 있다.

```
// 프로젝트에 사용할 플러그인을 정의 (java 플러그인, spring-boot 플러그인 등)
plugins {  
    id 'java'  
    id 'org.springframework.boot' version '3.3.1'  
    id 'io.spring.dependency-management' version '1.1.5'  
}  

group = 'com.example'  
version = '0.0.1-SNAPSHOT'  

java {  
    toolchain {  
       languageVersion = JavaLanguageVersion.of(21)  
    }  
}  

// 아래의 dependencies에 존재하는 라이브러리를 mavenCentral 사이트에서 다운로드한다는 의미 (필요하면 특정 사이트의 url 설정가능)
repositories {  
    mavenCentral()  
}  

// 프로젝트에 필요한 라이브러리 의존성을 정의
dependencies {  
    implementation 'org.springframework.boot:spring-boot-starter-thymeleaf'  
    implementation 'org.springframework.boot:spring-boot-starter-web'  
    testImplementation 'org.springframework.boot:spring-boot-starter-test'  
    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'  
}  

// 태스크를 정의하여 빌드시에 다양한 작업을 수행 가능 (디폴트, JUnit 테스트)
tasks.named('test') {  
    useJUnitPlatform()  
}
```

예전에는 빌드 스크립트를 작성하여 하나 하나 값 설정 해줘야됬지만, Spring Initializr 덕분에 자동으로 빌드 스크립트가 작성된 build.gradle 생성할수 있다. 이 파일은 프로젝트의 빌드, 테스트, 배포 등의 작업을 구성하고 관리하는 데 사용된다.

**plugins를 보면, Spring Boot Gradle 플러그인을 통하여 Gradle에서 Spring Boot 지원을 제공하는 것을 알 수 있다. 이를 통해, Spring Boot 애플리케이션의 의존성을 포함시키고, 작성한 소스 코드를 컴파일 후, 테스트를 실행하고, 배포 가능한 형태의 단일 JAR 파일(Fat Jar)로 패키징을 수행하는, 일련의 빌드 라이프 사이클이 자동화되어 수행된다.**

tasks를 보면, 자동으로 Jnit 테스트가 수행되도록 정의되었는데, gradle의 사용자 작업 정의 기능을 통해 사용자가 수행할 작업을 정의하여서 빌드시에 테스트 작업이나 다양한 작업을 수행하도록 설정할 수 있다.

**Gradle은 dependencies에 정의된 라이브러리 뿐만아니라, 해당 라이브러리와 의존관계가 있는 라이브러리도 모두 다운로드 한다.** Spring Initializr에서 추가한 라이브러리는 spring-boot-starter-thymeleaf와 spring-boot-starter-web 뿐이지만, 이 라이브러리와 의존관계가 있는 여러 라이브러리도 네트워크를 통해 다운로드 한다.

Intellij에서 프로젝트 빌드 이후에, External Libraries를 보면, 위의 정의된 의존성 있는 라이브러리(dependencies) 4개 이외에도 수많은 라이브러리도 포함된 것을 볼 수 있다. 

![image5](/assets/img/posts/46/05.png)

Intellj의 오른쪽 상단의 Gradle 버튼을 누르면, gradle이 빌드한 의존성이 있는 여러 라이브러리가 각 Classpath에 저장되어 있는것을 확인할 수 있다. 

![image6](/assets/img/posts/46/06.png)

#### 6. gradlew

gradlew 유닉스 쉘 스크립트 파일이며, 이 파일의 스크립트는 gradle-wrapper.jar 파일을 실행한다. (gradlew.bat는 Window의 batch 파일이다.)

gradlew 파일이 있는 경로로 이동한 후에, 아래의 Gradle 빌드 스크립트를 실행하는 명령어을 실행시키면 빌드가 수행된다.

```bash
./gradlew build
```

빌드 수행이 성공적으로 마치면, 빌드 산출물이 프로젝트 디렉터리내의 build 파일애 저장된다.

만일, 빌드 수행이 잘 안될 경우에는 아래의 명령어를 실행시키면 build 파일을 삭제하고 다시 빌드하기 때문에 잘 수행될 것이다.

```bash
./gradlew clean build
```

#### 7. build

build 디렉터리는 개발자가 작성한 여러 클래스, 원격에서 다운로드하거나 로컬 저장소에서 가져온 의존성(라이브러리, 프레임워크 등)과 실행에 필요한 리소스등의 빌드 결과물을 저장하는 디렉터리이다. 즉, build 디렉터리에는 gradle 빌드 툴이 빌드한 산출물을 저장한다. 

![image7](/assets/img/posts/46/07.png)

Gradle이 빌드시에, 개발자가 작성한 소스코드를 javac에게 컴파일을 수행하도록하여, 컴파일된 클래스 파일들은 build/classes 디렉터리에 저장된다. 

![image8](/assets/img/posts/46/08.png)

****

**원격이나 로컬에서 땡겨온 의존관계의 라이브러리들과 위의 build/classes의 클래스 파일들이 함께 프로젝트 빌드 결과물인 JAR 파일로 패키징되어 build/libs 디렉터리에 저장된다.** 

![image9](/assets/img/posts/46/09.png)

JAR 파일은 zip 파일 형식을 기반이기 때문에, unzip 명령어로 압축을 풀수 있다.

```
unzip hello-spring-0.0.1-SNAPSHOT.jar
```

unzip hello-spring-0.0.1-SNAPSHOT.jar 파일의 압축을 해제하면, BOOT-INF, META_INF, org 파일이 추가된다. 

![image10](/assets/img/posts/46/10.png)

build/libs/BOOT-INF/classes 파일에는 build/classes에 저장되어있던 HelloSpringApplication.class 파일이 저장되어있음을 확인할 수 있다. 

![image11](/assets/img/posts/46/11.png)

build/libs/org 디렉터리에는 spring framework와 같은 프로젝트에서 의존성있는 라이브러리의 빌드 결과물이 저장된것을 알 수 있다. 

![image12](/assets/img/posts/46/12.png)

그리고 unzip -l 명령어를 사용하면, 압축을 풀지 않고도 JAR 파일의 리스트를 볼수 잇다. 라이브러리, 개발자가 작성한 컴파일된 클래스 파일, 리소스 파일, 메타데이터도 포함된것을 확인할 수 있다.

```
unzip -l hello-spring-0.0.1-SNAPSHOT.jar
```

![image13](/assets/img/posts/46/13.png)

**이로써, Spring Boot 기반의 애플리케이션은 애플리케이션 실행에 필요한 모든 의존 라이브러리와 리소스 그리고 개발자가 작성한 클래스까지 단일 JAR 파일에 포함하여 패키징된다. 이를 통해, 별도의 라이브러리 파일을 설정하거나 배포할 필요 없이, 단일 파일만으로 애플리케이션을 쉽게 배포하고 실행할 수 있다.**

---

## Gradle 빌드 과정

1. 사용자가 gradlew 파일의 스크립트를 실행하는 명령어(./gradlew build)을 실행시킨다.
2. Gradle 빌드 초기화 과정에서 settings.gradle 파일을 로드하여, 해당 파일에 정의된 설정을 읽어들이고 프로젝트의 디렉터리 구조를 설정한다.
3. 프로젝트의 디렉터리 구조 설정 이후, gradle-wrapper.jar 파일을 실행한다.
4. gradle-wrapper.jar 파일에서 org.gradle.wrapper.GradleWrapperMain 클래스가 실행되면, gradle-wrapper.properties 파일을 참조하여 지정된 버전의 배포판 Gradle을 원격으로 다운로드하거나, 로컬 캐시에 이미 존재하는 경우 이를 사용한다.
5. 지정된 Gradle을 사용하여 빌드 스크립트 파일(build.gradle)을 실행한다.
6. 빌드 스크립트 파일에 정의된대로 스크립트를 읽어 빌드 작업을 수행하고 개발자가 작성한 클래스를 포함시켜, 프로젝트 빌드 결과물은 build 디렉토리에 저장된다. 그리고 빌드된 Spring Boot 기반의 애플리케이션은 단일 JAR 파일로 패키징되어 배포가능한 형태로 build/libs 디렉터리에 저장되며, 이후 서버에서 단일 JAR 파일만 실행시키면 배포된다.
7. 다운로드한 의존성의 캐싱을 위해서 캐시와, 반복적인 작업을 피하기 위한 빌드 스크립트의 변경 상태 정보를 .gradle 디렉터리에 저장한다.

다음 수행할, 빌드된 Spring Boot 기반의 애플리케이션의 단일 jar 파일의 실행 방법과 과정은 [Spring Boot 프로젝트 생성 및 실행](https://devjohnpark.tistory.com/entry/Spring-Boot-%ED%94%84%EB%A1%9C%EC%A0%9D%ED%8A%B8-%EC%83%9D%EC%84%B1-%EB%B0%8F-%EC%8B%A4%ED%96%89)에 설명되어있다.
