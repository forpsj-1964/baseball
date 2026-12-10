# 휴대폰 앱 개발·오프라인·용량·배포 상세 보고서

- 작성일: 2026-12-10
- 대상: 현재 숫자 야구 웹앱을 Android/iOS 휴대폰에서 사용하는 경우
- 관련 문서: [앱 형태 비교 보고서](./APP_FORMS_REPORT.md), [휴대폰 앱 추가 용량 예측 보고서](./PHONE_APP_SIZE_REPORT.md)

## 1. 핵심 결론

현재 프로젝트는 Flask 서버와 웹 화면으로 구성되어 있어 휴대폰에서 그대로 오프라인 앱처럼 실행되지는 않는다. 오프라인 플레이를 원한다면 화면 파일만 앱에 넣는 것으로는 부족하고, 게임 로직과 기록 저장도 휴대폰에서 실행되도록 설계해야 한다.

이 숫자 야구 게임처럼 화면과 규칙이 단순한 앱에는 다음 선택이 현실적이다.

- **스토어 등록 없이 설치 아이콘과 오프라인 실행이 목적:** PWA를 검토한다. 초기 웹 파일을 내려받고 캐시한 다음에는 오프라인 사용이 가능하도록 만들 수 있다.
- **Android/iOS 앱스토어 배포와 기기 저장을 함께 원함:** Capacitor 하이브리드 앱을 우선 검토한다. 웹 화면을 많이 재사용하고 Android System WebView 및 iOS WKWebView를 이용한다.
- **플랫폼별 고유 UI나 복잡한 기기 기능이 필요:** Flutter/React Native 또는 네이티브 앱을 검토한다. 현재 웹 화면을 더 많이 다시 만들어야 할 수 있다.

아래 용량은 개발 전의 예측치다. 실제 APK/AAB/IPA를 빌드하지 않았으므로 확정치가 아니며, 최종 크기는 Release 빌드와 앱스토어의 기기별 용량 보고서로 확인해야 한다.

## 2. 현재 프로젝트의 출발점

현재 프로젝트는 대략 다음과 같이 작동한다.

```text
브라우저 화면 (HTML/CSS/JavaScript)
  └─ Flask API (Python, 127.0.0.1:5000)
       ├─ 게임 진행 상태: 서버 메모리
       └─ 완료 기록: baseball_records.json
```

현재 모바일 프런트엔드 파일인 HTML, CSS, JavaScript 합계는 **24,793 bytes (약 24.2 KiB)**다. 전체 코드 파일은 버전 보관본과 테스트를 포함해 약 **103.3 KiB**다. 이 수치는 소스 파일 크기이고, 휴대폰에 설치되는 앱 크기와는 다르다.

서버 주소 `127.0.0.1`은 요청을 보낸 기기 자신을 의미한다. 따라서 앱을 휴대폰에 설치해도 휴대폰의 `127.0.0.1`은 PC의 Flask 서버가 아니다. 현재 게임 API를 그대로 쓰려면 Flask 서버를 네트워크에 배포해야 하고, 완전한 오프라인 플레이를 원하면 게임 로직이 기기에서 동작해야 한다.

현재 프로젝트 지침에 맞춰 게임 기록의 JSON 구조와 기록 필드는 유지하는 것을 기본 설계로 한다. 모바일에서 저장 위치를 바꾸거나 JSON 대신 SQLite로 옮기는 것은 별도 결정이 필요하다.

## 3. 오프라인 지원 설계

### 오프라인에서 동작해야 하는 구성

1. **앱 화면:** HTML/CSS/JavaScript를 캐시하거나 앱 패키지에 포함한다.
2. **게임 로직:** 정답 생성, 추측 유효성 검사, Strike/Ball 판정, 최대 시도 횟수와 승패 처리를 앱 안에서 수행한다.
3. **진행 중 게임:** 앱이 일시 중지되거나 종료되어도 판을 복구해야 한다면 각 추측 후 현재 게임 상태를 저장한다.
4. **게임 기록:** 완료된 기록을 앱의 사용자 전용 저장소에 보관한다.
5. **순위 화면:** 네트워크가 없을 때는 로컬 기록으로 계산한 기기 내 순위를 표시한다.

현재처럼 진행 중 게임을 Flask 프로세스 메모리에만 두면, 프로세스나 앱이 종료된 뒤 복구되지 않는다. 오프라인 앱에서는 현재 정답, 시도 횟수, 히트 추측, 시작 시각을 기기 내 저장소에 기록하는 기능이 필요하다.

### PWA로 오프라인 플레이

PWA는 웹 앱 매니페스트와 서비스 워커를 이용해 설치 경험과 리소스 캐싱을 제공한다. 서비스 워커는 네트워크 요청을 가로채 캐시된 화면 파일을 돌려줄 수 있다.

- 첫 접속 및 초기 화면 파일 캐시에는 보통 인터넷 연결이 필요하다.
- 서비스 워커가 화면 파일을 성공적으로 캐시한 뒤에는 오프라인에서도 앱 화면을 열 수 있게 설계할 수 있다.
- 서비스 워커는 보안 컨텍스트에서 동작해야 하므로 배포 사이트는 HTTPS를 사용한다. 개발용 `localhost`는 예외로 취급된다.
- 앱 화면을 캐시해도 Flask API 호출은 자동으로 오프라인 처리되지 않는다. 현재 프런트엔드의 API 요청을 로컬 게임 로직으로 전환해야 한다.
- 브라우저 저장소는 브라우저 프로필에 속하며, 브라우저 데이터 삭제나 기기 변경에 영향을 받는다. 일반 웹앱처럼 임의 위치의 `baseball_records.json` 파일을 자유롭게 쓰는 방식과는 다르다.

PWA는 온라인 서버를 유지해 설치와 업데이트를 제공하는 데 편리하다. 다만 온라인 순위나 계정 간 기록 공유를 계속 제공하려면 서버 연결과 동기화 설계가 필요하다.

### Capacitor 앱으로 오프라인 플레이

Capacitor는 웹 화면을 Android/iOS 네이티브 컨테이너 안에서 실행한다. 화면 파일과 게임 로직을 앱 패키지에 포함하면 최초 실행 이후 인터넷 없이 게임을 진행할 수 있다.

- Android는 기기의 Android System WebView를 사용한다.
- iOS는 WKWebView를 사용한다.
- 게임 로직을 JavaScript로 실행하고, 완료 기록을 앱 내부 사용자 데이터 폴더에 JSON으로 저장할 수 있다.
- Capacitor Filesystem 같은 플러그인을 사용하면 앱의 전용 저장 공간에 JSON 파일을 두는 구조를 검토할 수 있다.
- 브라우저 기반 PWA와 달리 네이티브 앱 컨테이너를 설치해야 하며, 기기 권한과 빌드 설정도 관리해야 한다.

이 프로젝트에서는 게임 기록 JSON 구조를 유지하고 앱별 사용자 데이터 폴더에 저장하는 설계를 우선 검토한다. SQLite는 기록 조회나 동시성 요구가 커질 때의 대안이며, 저장 방식 변경을 결정하기 전에는 도입하지 않는다.

### 오프라인과 기록 동기화

오프라인 상태에서는 서버의 공용 순위를 갱신할 수 없다. 다음 두 종류의 화면을 구분하는 것이 좋다.

- **기기 내 기록/순위:** 휴대폰에 저장된 기록만으로 표시하며 인터넷이 없어도 동작한다.
- **공용 기록/순위:** 서버와 연결해 여러 사람 또는 여러 기기의 기록을 모아 계산한다. 오프라인일 때는 마지막으로 받아둔 값만 보여주거나 이용 불가 상태를 명확히 표시한다.

나중에 동기화를 추가하려면 각 게임 기록에 고유 ID를 부여하고, 전송 대기 기록을 연결 복구 후 제출하며, 중복 업로드와 충돌을 처리해야 한다. 사용자 ID만으로 여러 기기의 주인이 같은 사람인지 안전하게 확인하기는 어려우므로 계정·인증 정책도 별도로 필요하다. 게임 규칙의 오프라인 동작과 공용 순위 동기화는 별도 기능으로 계획해야 한다.

## 4. 구현 방법과 단계

### 권장 구조

스토어 앱과 오프라인을 모두 원한다면 다음 구조를 우선 검토한다.

```text
Capacitor 앱
  ├─ 공유 웹 UI (모바일 대응 HTML/CSS)
  ├─ JavaScript 게임 코어
  ├─ 로컬 게임 상태 및 JSON 기록 저장
  └─ 선택 기능: 인터넷 복구 시 Flask API로 기록 동기화
```

Flask 웹앱은 기존 PC 브라우저 버전으로 유지할 수 있다. 모바일 게임 코어를 JavaScript로 두면 웹뷰 안에서 바로 실행할 수 있지만, 기존 Python 게임 로직과 구현 언어가 달라진다. 양쪽 결과가 달라지지 않도록 동일한 규칙 테스트를 두는 것이 중요하다.

### 단계별 작업

1. **요구사항 결정**
   - Android만 필요한지, iPhone도 필요한지
   - 앱스토어 배포가 필요한지
   - 게임과 기록 조회를 완전히 오프라인에서 해야 하는지
   - 순위가 기기별인지, 온라인 공용인지
   - 현재 게임의 중간 상태도 앱을 닫은 뒤 복구해야 하는지
2. **모바일 UI 점검**
   - 세로 화면, 키보드 표시, 터치 크기, 화면 회전, safe area를 검토한다.
   - 입력 칸이 숫자·영문을 쉽게 입력할 수 있는 키보드를 요청하는지 확인한다.
3. **게임 코어 분리 또는 포팅**
   - JavaScript에서 서로 다른 세 문자 생성과 Strike/Ball 계산을 구현한다.
   - 기존 규칙인 20회 제한, 최근 히트 세 추측, 승패 기록을 보존한다.
   - Python과 JavaScript 구현이 같은 입력에 같은 결과를 내도록 테스트한다.
4. **로컬 저장**
   - 진행 중 게임 상태와 완료 기록을 저장한다.
   - JSON 형식과 기존 기록 필드를 유지하는 방법을 정한다.
   - 기록 백업·내보내기·복구 정책을 마련한다.
5. **오프라인 앱 셸**
   - PWA는 매니페스트, 아이콘, 서비스 워커 캐시 전략을 추가한다.
   - Capacitor는 화면을 앱에 포함하고 Filesystem 플러그인 등 로컬 저장 방식을 연결한다.
6. **테스트**
   - 비행기 모드에서 첫 실행, 새 게임, 승리·패배, 기록 확인을 시험한다.
   - 앱을 강제 종료한 뒤 진행 중 게임과 기록이 보존되는지 확인한다.
   - 저장소 용량 부족, 기록 파일 손상, 앱 업데이트 후 데이터 유지 여부를 확인한다.
7. **Release 빌드**
   - Debug 파일이 아닌 최적화된 Release 빌드의 크기를 기록한다.
   - Android와 iOS는 별도 빌드·서명·실기기 테스트를 진행한다.

## 5. 추가 용량 예측과 근거

### 현재 기준 크기

- HTML/CSS/JavaScript 화면: **24,793 bytes (약 24.2 KiB)**
- 이 게임의 화면과 로직 데이터는 작다. 패키지 크기의 큰 부분은 플랫폼 앱 컨테이너, 네이티브 라이브러리, 플러그인 및 배포 방식이 될 가능성이 높다.

### 개발 전 예산 범위

| 방식 | 저장소에 더해질 파일 예상 | 설치/다운로드 크기 예상 | 확실성 |
|---|---:|---:|---|
| PWA 오프라인 기능 | 약 0.05–0.5 MiB (매니페스트, 서비스 워커, 아이콘, 캐시 설정 추정) | APK/IPA 없음. 브라우저 캐시에 현재 화면 파일과 아이콘 등이 저장되며 브라우저별 상한과 실제 크기는 다름 | 낮음~중간. 아이콘과 캐시 파일에 따라 달라짐 |
| Capacitor Android | 약 0.1–2 MiB의 플랫폼 설정/앱 코드 추정. `node_modules`와 빌드 결과 제외 | 기기별 다운로드를 약 5–20 MiB로 계획할 수 있음. AAB 전체 업로드 크기와 실제 다운로드/설치 크기는 다름 | 낮음. 플러그인과 Android 빌드 설정을 정한 뒤 측정 필요 |
| Capacitor iOS | 약 0.1–2 MiB의 플랫폼 설정/앱 코드 추정. 빌드 결과 제외 | 초기 계획용 다운로드 범위 약 10–30 MiB | 낮음. Xcode Archive와 App Store 측정 필요 |
| Flutter/React Native 등 | 약 0.5–5 MiB 이상의 소스/설정 추정 | 프레임워크와 네이티브 의존성에 따라 수십 MiB가 될 수 있음. 일반 범위를 확정하기 어려움 | 낮음. 실제 Release 빌드 필수 |

위 숫자는 공식 플랫폼의 보장치가 아니라 이 프로젝트의 기능이 단순하고 큰 이미지·영상이 없다는 가정에 기반한 **대략적인 계획 범위**다. Capacitor에 SQLite·분석·광고 등 플러그인을 추가하거나 폰트·이미지를 다수 포함하면 커질 수 있다. Python 런타임을 모바일 앱에 내장하는 방식은 표에 포함하지 않았으며, 플랫폼별 포팅과 패키징이 복잡해져 별도 크기 검증이 필요하다.

### 용량을 정확하게 측정하는 법

- Android: Release `.aab`를 만들고 Google Play Console의 기기별 다운로드/설치 크기를 확인한다. AAB는 게시 묶음이며 Google Play가 기기 설정에 맞는 APK를 만들어 전달한다.
- iOS: Xcode Archive와 App Store Connect/App Size Report를 사용해 다운로드 크기와 설치 크기를 확인한다.
- Debug 빌드는 디버깅 자료 때문에 Release 크기를 대표하지 않는다.
- 업로드 파일, 기기별 다운로드, 설치 후 공간은 서로 다른 숫자일 수 있으므로 같은 표에서 구분해 기록한다.

### GitHub 100 MiB 정책과 구분

앱스토어에서 받는 파일 크기와 소스 저장소의 파일 한도는 별개다. `.apk`, `.aab`, `.ipa`는 재생성 가능한 빌드 산출물이므로 일반적으로 Git 소스 저장소에는 커밋하지 않는다. 소스 저장소에는 앱 소스와 설정만 두고, 출시용 앱 파일은 별도 배포 경로를 사용한다. 일반 Git에 올리는 개별 파일은 100 MiB 미만으로 유지하고, 50 MiB 초과 시 업로드 경고를 확인한다.

## 6. 배포 방식 및 준비 사항

### PWA로 직접 설치

- 웹앱을 HTTPS 주소에 배포한다.
- 사용자는 Android 브라우저의 설치 메뉴 또는 iOS Safari의 홈 화면 추가 기능을 이용한다.
- Play Console/App Store Connect에 앱을 등록하지 않아도 되며, 네이티브 APK/IPA 업로드도 없다.
- 업데이트는 서버에 웹 파일을 배포하고 브라우저가 새 파일을 가져오는 방식이다.
- PWA 기능과 설치 UI는 브라우저·OS별 차이가 있으므로 Android와 iPhone 양쪽에서 직접 시험한다.
- 현재 Flask API를 계속 사용한다면 공개 HTTPS 서버가 필요하다. 완전 오프라인으로 사용하려면 게임 로직과 기록 저장을 클라이언트로 옮겨야 한다.

### Android 앱스토어 배포

일반적인 Capacitor 출시 절차는 다음과 같다.

1. 개발 PC에 Node.js, Android Studio, Android SDK 등 필요한 도구를 설치한다.
2. Capacitor Android 프로젝트를 만들고 실기기/에뮬레이터에서 테스트한다.
3. 출시용 키와 서명을 설정하고 Release Android App Bundle (`.aab`)을 만든다.
4. Play Console의 앱 정보, 스토어 등록정보, 콘텐츠 등급, 개인정보 및 데이터 안전 관련 항목을 작성한다.
5. 내부·비공개 테스트를 거친 후 Production으로 출시를 신청한다.

확인한 Capacitor v9 문서 기준 Android 지원은 API 26 이상이며, Android 10 이상은 Android System WebView를 사용한다. 실제 구현 시 선택한 Capacitor 버전의 최신 Android 요구사항을 다시 확인한다.

확인한 Google Play 안내 기준으로 개발자 계정은 **US$25 일회 등록비**가 있다. 2023-11-13 이후 생성된 개인 개발자 계정은 프로덕션 공개 전 **12명 이상의 테스터가 14일 연속 비공개 테스트에 참여**해야 하는 요건이 안내되어 있다. 계정 유형과 정책은 바뀔 수 있으므로 실제 가입·출시 전에 Play Console 최신 안내를 확인한다.

### iOS 앱스토어 배포

일반적인 Capacitor iOS 출시에는 macOS와 Xcode가 필요하다. 대략적인 절차는 다음과 같다.

1. Xcode에서 iOS 플랫폼 프로젝트를 열고 시뮬레이터와 실제 iPhone에서 시험한다.
2. Bundle ID, 서명 인증서, provisioning profile을 설정한다.
3. Archive를 만들고 App Store Connect에 업로드한다.
4. 앱 정보, 개인정보 처리 항목, 스크린샷 등 제출 자료를 작성한다.
5. TestFlight 베타 시험과 App Review를 거쳐 App Store에 공개한다.

확인한 Capacitor v9 문서 기준 iOS 지원은 iOS 16 이상이며, 앱 안의 웹 화면에는 WKWebView를 사용한다. Xcode의 최소 버전도 Capacitor 릴리스에 따라 달라지므로 실제 개발 시 해당 버전의 환경 요구사항을 확인한다.

확인한 Apple 공식 안내 기준 Apple Developer Program은 **US$99/년**이다. 무료 Apple 개발자 계정으로 개인 기기 테스트를 할 수 있지만, 정식 배포·TestFlight 등에는 유료 멤버십이 필요하다. 지역별 세금·결제 조건과 프로그램 비용은 신청 시 최신 내용을 확인한다.

Apple은 앱을 심사하며, 웹 화면만 단순히 감싼 앱도 완성도, 사용자 경험, 개인정보 고지 등 App Review 지침을 충족해야 한다. 앱스토어 등록은 자동 승인되지 않는다.

### 직접 설치와 스토어 설치

- Android APK를 직접 전달하면 사용자가 출처를 확인하고 직접 설치해야 하며, 업데이트도 직접 전달해야 한다.
- iOS는 일반 사용자에게 Android처럼 파일 하나를 자유롭게 전달하는 방식이 제한적이다. 개인 테스트는 Xcode, 베타 공유는 TestFlight, 공개 배포는 App Store 절차를 검토한다.
- 앱을 가족·개인 용도로만 쓸지, 공개 사용자에게 배포할지에 따라 PWA, 테스트 배포, 정식 스토어 중 선택이 달라진다.

## 7. 이 프로젝트에 대한 권장안

### 인터넷 없이 혼자 플레이하는 것이 우선

1. 우선 PWA와 Capacitor 중 설치·사용 편의에 맞는 방식을 선택한다.
2. JavaScript 게임 코어를 기기에서 실행하도록 만들고, 기존 사용자 ID·시도·승패·시간·히트 표시 규칙을 보존한다.
3. 기록 JSON의 기존 구조를 유지하면서 앱 사용자 데이터 공간에 저장하는 방법을 설계한다.
4. 인터넷이 없을 때는 로컬 기록 기반 순위임을 화면에 명확히 표시한다.
5. 첫 설치·업데이트를 위해 온라인 연결이 필요한지 사용자에게 알린다.

### 여러 사용자 간 공용 순위도 필요한 경우

오프라인 플레이는 가능하게 두되, 인터넷 연결이 생겼을 때 기록을 Flask 서버에 동기화하는 구조가 필요하다. 서버가 없는 동안 공용 순위는 실시간 갱신되지 않는다. 사용자 ID만 입력하는 현재 구조를 여러 기기에서 신뢰성 있게 연결하려면 계정 확인과 동기화 정책도 따로 설계해야 한다.

### 개발 진행 권장 순서

1. 오프라인 플레이만 할지 공용 순위 동기화도 할지 결정한다.
2. 앱스토어 배포가 필수인지 확인한다. 필수가 아니면 PWA가 가장 간단하다.
3. 공용 순위나 스토어 배포가 필요하면 Capacitor를 우선 검토한다.
4. 작은 프로토타입을 만든 뒤 Android Release와 iOS Archive의 실제 용량을 측정한다.
5. 실제 기기에서 비행기 모드, 앱 강제 종료, 기록 복구, OS별 키보드·레이아웃을 시험한다.
6. 측정된 크기와 배포 요구를 바탕으로 정식 구현 범위와 유지보수 비용을 결정한다.

## 참고 자료

- [Capacitor 공식 문서](https://capacitorjs.com/docs)
- [Capacitor Android: Android System WebView 요구사항](https://capacitorjs.com/docs/android)
- [Capacitor iOS: WKWebView 사용](https://capacitorjs.com/docs/ios)
- [Android Developers: Android App Bundle](https://developer.android.com/guide/app-bundle)
- [Android Developers: WebView](https://developer.android.com/develop/ui/views/layout/webapps/webview)
- [Google Play Console 계정 및 등록비](https://support.google.com/googleplay/android-developer/answer/6112435?hl=en)
- [Google Play 개인 계정 앱 테스트 요건](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en)
- [Google Play 출시 절차](https://support.google.com/googleplay/android-developer/answer/9859348?hl=en)
- [Apple Developer Program 및 멤버십](https://developer.apple.com/programs/)
- [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Apple WKWebView](https://developer.apple.com/documentation/webkit/wkwebview)
- [MDN: Service Worker API와 오프라인 캐시](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API)
- [MDN: PWA 설치 안내](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Installing)
- [Flutter: 앱 크기 측정](https://docs.flutter.dev/perf/app-size)
- [GitHub: 대용량 파일 제한](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
