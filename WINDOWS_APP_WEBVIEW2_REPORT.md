# Windows 앱 및 WebView2 상세 보고서

- 작성일: 2026-12-10
- 대상: 현재 숫자 야구 Flask 웹앱을 Windows 데스크톱 앱으로 배포하는 경우
- 관련 문서: [앱 형태 비교 보고서](./APP_FORMS_REPORT.md)

## 1. 요약

현재 웹 화면을 Windows 프로그램처럼 실행하려면 **PyWebView로 앱 창을 만들고, PyInstaller로 Python 앱을 묶는 방법**이 적합한 후보이다. 이 방식은 현재 HTML/CSS/JavaScript 화면과 Flask 게임 로직을 상당 부분 재사용한다.

다만 앱 자체와 브라우저 엔진은 별개 구성요소다.

1. **PyWebView 앱**: 창을 만들고 Python 코드와 웹 화면을 연결한다.
2. **PyInstaller 패키지**: 앱, Python 실행기, Flask 등 Python 의존성을 묶는다.
3. **WebView2 Runtime**: 창 안에서 HTML/CSS/JavaScript를 표시하는 Microsoft Edge 기반 웹 엔진이다.

Windows에서는 WebView2 런타임을 앱과 함께 고정 버전으로 배포할 수도 있고, 자동 업데이트되는 Evergreen 런타임을 설치해 공유할 수도 있다. 대부분의 일반 앱에는 Evergreen 방식이 관리와 디스크 사용 면에서 간편하다. Microsoft는 Evergreen 방식을 대부분의 개발자에게 권장한다.

## 2. 소스 크기와 설치 파일 크기의 차이

소스 코드가 작아도 실행 파일은 Python과 라이브러리를 포함하므로 훨씬 커질 수 있다.

| 항목 | 현재 수치 또는 예상치 | 설명 |
|---|---:|---|
| 현재 코드 파일 16개 | 105,799 bytes (약 103.3 KiB) | 버전 보관본과 테스트 포함, 문서·데이터 제외 |
| 현재 프로젝트 파일 | 146,512 bytes (약 143.1 KiB) | `.venv`, 캐시, `.git` 제외 |
| Windows 앱용 추가 소스 | 수 KB~수십 KB 수준일 가능성 | 창 실행 및 패키징 설정 코드 기준의 대략적인 추정 |
| PyInstaller + PyWebView 배포물 | 약 30–70 MiB라는 초기 계획 추정 | 실제 빌드로 측정한 값이 아니며 Python 버전·아키텍처·의존성에 따라 달라짐 |
| WebView2 Evergreen Bootstrapper | Microsoft 문서 기준 약 2 MB | 런타임 자체가 아니라 온라인으로 런타임을 설치하는 작은 설치 도구 |
| 오프라인 런타임/고정 버전 런타임 | 크기 변동이 크며 100 MiB 초과 가능 | 실제 배포할 아키텍처와 버전의 다운로드 파일을 확인해야 함 |

30–70 MiB는 지금까지 확인한 소스 크기에서 자동으로 계산한 값이 아니라, Python 런타임과 앱 의존성을 포함한 패키징을 가정한 **계획용 추정치**다. 아직 PyInstaller 빌드를 만들지 않았으므로 확정 크기로 보면 안 된다.

PyInstaller는 기본적으로 프로그램과 Python 인터프리터, 필요한 라이브러리를 한 폴더에 모은다. `--onefile` 옵션은 이를 하나의 실행 파일로 묶지만, 실행 시 임시 폴더에 압축을 푸는 구조라 시작이 느려질 수 있다. 그래서 첫 배포 검증은 문제를 찾기 쉬운 폴더형(one-folder) 패키지로 하는 편이 좋다.

## 3. WebView2란?

WebView2는 Microsoft Edge의 웹 기술을 앱 내부에 넣어 HTML 화면을 표시할 수 있게 하는 구성요소다. 별도의 브라우저 창을 여는 것이 아니라, Windows 앱 창 안의 웹뷰 영역에서 페이지를 렌더링한다.

WebView2 앱은 **WebView2 Runtime**을 필요로 한다. 이 런타임은 Edge 웹 엔진을 앱 시나리오에 맞게 제공하며, 사용자가 시작 메뉴에서 실행하는 일반 브라우저와는 다르다. 따라서 “Microsoft Edge가 설치되어 있다”는 사실과 “앱이 사용할 WebView2 Runtime이 사용 가능하다”는 것을 같은 조건으로 취급하면 안 된다.

PyWebView는 Windows에서 WebView2 기반 엔진을 사용할 수 있다. PyWebView 문서는 Windows 의존성으로 `pythonnet`을 설명하며, 최신 Chromium 엔진을 쓰려면 WebView2 Runtime이 필요하다고 안내한다. 이 앱을 배포할 때는 런타임 존재 여부를 확인하고, 없는 PC에서 어떻게 설치할지 정해야 한다.

### 이 프로젝트에서의 화면 흐름

```text
사용자
  └─ baseball.exe 실행
       ├─ Flask API 서버를 로컬에서 실행
       └─ PyWebView 창을 열어 로컬 웹 화면 표시
            └─ WebView2 Runtime이 HTML/CSS/JavaScript 렌더링
```

현재 Flask 서버는 `127.0.0.1`에 바인딩되어 로컬 접근을 전제로 한다. 데스크톱 앱으로 감쌀 때도 서버를 네트워크 전체에 공개하지 않고, 앱 종료 시 서버도 함께 안전하게 끝내도록 구성해야 한다.

## 4. WebView2 Runtime 배포 방식

### Evergreen Runtime

Evergreen 방식은 앱 패키지와 별도로 장치에 설치되는 공유 런타임을 사용한다.

- 보안 및 웹 엔진 업데이트가 자동으로 적용된다.
- 여러 앱이 같은 런타임 설치본을 공유하므로 각 앱이 엔진 전체를 복제할 필요가 없다.
- 특정 런타임 버전을 앱이 고정해서 요구할 수는 없다.
- Microsoft 문서 기준 Windows 11에는 런타임이 포함되어 있고, 대부분의 적격 Windows 10 장치에도 설치되어 있다. 그래도 예외가 있을 수 있어 설치 여부 확인이 권장된다.

런타임이 없을 때 온라인 설치에는 **Evergreen Bootstrapper**를 사용할 수 있다. Microsoft 문서상 약 2 MB인 이 파일은 작은 설치 도구이며, 실행 시 인터넷에서 장치에 맞는 런타임을 내려받아 설치한다. 즉, 2 MB가 WebView2 엔진 전체 크기를 뜻하지 않는다.

인터넷 연결이 없는 환경에는 큰 **Evergreen Standalone Installer**가 제공된다. 오프라인으로 설치할 수 있지만 배포물 크기가 커질 수 있으므로, 이 프로젝트에서 선택한 설치 프로그램의 실제 크기를 별도로 확인해야 한다.

### Fixed Version Runtime

Fixed Version 방식은 특정 WebView2 Runtime 버전을 앱 파일과 함께 제공한다.

- 런타임 버전을 앱 개발자가 통제할 수 있다.
- 앱마다 런타임 파일을 포함해야 하므로 배포 크기와 디스크 사용량이 증가한다.
- 런타임 보안 업데이트가 자동으로 따라오지 않는다. 개발자가 새 런타임을 확인해 앱과 함께 업데이트해야 한다.
- Microsoft 문서에 따르면 Fixed Version 런타임은 일반 설치 프로그램으로 설치하는 대신 앱과 함께 배포하고 앱이 그 파일을 사용하도록 구성한다.

특별한 버전 고정 또는 오프라인 요구가 없다면 Fixed Version은 이 프로젝트의 첫 배포 방식으로 권장하지 않는다.

## 5. 크기에 영향을 주는 구성

최종 파일의 크기는 “WebView2 앱”이라는 이름만으로 결정되지 않는다. 아래 요소를 따로 계산해야 한다.

1. **Python 실행 환경**: PyInstaller 패키지에는 선택한 Python 버전과 아키텍처에 맞는 인터프리터가 포함된다.
2. **Python 의존성**: Flask, PyWebView, pythonnet 및 필요한 네이티브 파일이 포함된다.
3. **웹앱 파일**: HTML, CSS, JavaScript, 아이콘 등 현재 프로젝트 자산이다. 현재 소스 크기에서 차지하는 비중은 작다.
4. **WebView2 Runtime**: Evergreen 공유 런타임을 사용하면 앱별 패키지에서 런타임 전체를 제외할 수 있다. Fixed Version은 런타임 파일을 함께 배포해야 한다.
5. **설치 도구와 압축**: one-folder ZIP, 단일 EXE, 설치 프로그램은 파일 배치와 압축률이 서로 다르다.

Electron은 일반적으로 앱과 Chromium 런타임을 함께 묶는 구조여서 앱별 다운로드가 더 커질 수 있다. WebView2 방식은 Windows의 공유 런타임을 활용할 수 있다는 점이 이 프로젝트에 유리하다. 다만 정확한 비교 크기는 각 방식의 빌드 산출물을 실제로 만들어 측정해야 한다.

## 6. 100 MiB GitHub 파일 규칙 적용

GitHub는 일반 Git 저장소에서 **100 MiB보다 큰 개별 파일을 차단**하고, 50 MiB를 초과하는 파일에는 경고한다. 저장소 전체의 권장 크기와 개별 파일의 제한은 다른 기준이다.

이 프로젝트에서는 다음과 같이 적용한다.

- 소스 저장소에는 PyInstaller로 만든 빌드 산출물과 큰 런타임 설치 파일을 기본적으로 넣지 않는다.
- 일반 Git에 올리는 모든 개별 파일은 100 MiB 미만인지 업로드 전에 확인한다.
- 런타임이나 오프라인 설치 파일이 100 MiB를 넘으면, 먼저 Evergreen Bootstrapper처럼 작은 온라인 설치 방식을 검토한다.
- 큰 파일을 반드시 배포해야 하는 경우에는 임의로 압축·분할해 기능을 깨뜨리지 말고, 적절한 배포 방법을 결정하기 전에 사용자와 대안을 확인한다.

Git LFS 또는 GitHub Releases는 큰 파일을 다루는 별도 선택지지만, 각각 저장 용량·전송량·배포 관리 조건이 다르므로 필요가 확인된 뒤 결정한다.

## 7. 이 프로젝트의 권장 배포 설계

1. **PyWebView + PyInstaller**로 현재 Flask와 화면을 재사용한다.
2. 먼저 one-folder 패키지로 실행, 창 종료, API 접근, 기록 저장을 검증한다.
3. Windows 11 및 일반적인 Windows 10에서는 설치된 Evergreen Runtime을 사용한다.
4. 앱 설치 시 WebView2 Runtime을 확인한다. 없고 인터넷이 가능하면 Microsoft의 작은 Bootstrapper를 내려받아 런타임을 설치하도록 안내한다.
5. 설치 파일에 큰 오프라인 런타임을 무조건 포함하지 않는다. 오프라인 지원이 필수일 때만 실제 파일 크기를 재고 별도 배포를 검토한다.
6. 게임 기록 파일은 설치 폴더가 아니라 사용자가 쓸 수 있는 `%LOCALAPPDATA%` 아래에 보관하도록 패키징 전에 조정한다. 현재 코드는 `baseball.py` 옆 경로를 사용하므로, 설치 위치가 쓰기 금지인 경우 저장 오류가 날 수 있다.
7. 측정된 각 산출물의 크기를 기록하고, GitHub 업로드 전 50 MiB 경고와 100 MiB 제한을 확인한다.

## 8. 빌드 후 확인할 항목

- 실제 Windows PC에서 WebView2 Runtime이 있는 경우 앱이 정상 실행되는가?
- Runtime이 없는 환경을 재현했을 때 설치 안내 또는 Bootstrapper가 정상 동작하는가?
- 인터넷을 끊은 경우의 동작이 예상한 대로인가?
- 앱을 종료해도 백그라운드 Flask 프로세스가 남지 않는가?
- 기록 JSON을 설치 폴더가 아닌 사용자 데이터 폴더에 쓰고 다시 읽을 수 있는가?
- one-folder ZIP, one-file EXE, 설치 프로그램 각각의 실제 크기는 얼마인가?
- GitHub에 올리는 개별 파일이 100 MiB 미만이며, 50 MiB 초과 파일은 의도한 것인가?

## 참고 자료

- [Microsoft: Distribute your app and the WebView2 Runtime](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution)
- [Microsoft: Evergreen vs. fixed version of the WebView2 Runtime](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/evergreen-vs-fixed-version)
- [PyWebView: Installation and platform dependencies](https://pywebview.flowrl.com/guide/installation.html)
- [PyInstaller: What PyInstaller does and one-folder/one-file modes](https://pyinstaller.org/en/stable/operating-mode.html)
- [GitHub: About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
