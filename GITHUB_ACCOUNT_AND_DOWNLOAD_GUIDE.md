# GitHub 계정·저장소 안내

확인 기준일: 2026-12-08

## 확인된 공개 정보

- GitHub 계정: [forpsj-1964](https://github.com/forpsj-1964)
- 저장소: [forpsj-1964/baseball](https://github.com/forpsj-1964/baseball)
- 공개 여부: Public
- 기본 브랜치: `main`
- 저장된 현재 프로그램: `baseball.py`, Version 5
- Version 5 보관본: `org/baseball_5.py`
- 최근 프로젝트 저장 커밋: [9f0b994](https://github.com/forpsj-1964/baseball/commit/9f0b9948ca5490d2d2bebe749728b7996825f31d)

저장소에는 소스와 버전 보관 파일, `AGENTS.md`, `baseball_records.json`이 포함되어 있습니다. 요청에 따라 게임 기록 JSON도 업로드했습니다. `.venv`와 `__pycache__`는 업로드하지 않았습니다.

## GitHub에서 확인되는 활동

- 저장소 생성 시각은 GitHub 기록 기준 2026-12-08 05:45 UTC (한국 시간 14:45)입니다.
- 초기 커밋 `7ebddffa`는 계정 `forpsj-1964` 작성자로 기록되어 있으며, README에는 `# baseball`이 있습니다.
- Version 5 프로젝트 커밋 `9f0b994`는 2026-12-08 05:49 UTC (한국 시간 14:49)에 `main` 브랜치로 push 되었습니다.
- 초기 커밋 메타데이터에는 공개된 작성자 이메일 정보가 포함되어 있습니다. 주소는 여기 반복하지 않습니다. 최근 프로젝트 커밋은 GitHub no-reply 주소를 사용했습니다.
- GitHub 기록으로 저장소 및 커밋 상태는 확인했지만, 초기 저장소·README를 웹사이트에서 만들었는지 Git 명령으로 만들었는지는 확인할 수 없습니다.
- 계정의 비밀번호, 2단계 인증 상태, 복구 수단, 로그인 세션, 토큰 등 비공개 계정 설정은 확인하지 않았습니다.

## 계정 및 저장소 관리 권장 사항

1. **2단계 인증**: GitHub 프로필 메뉴 → **Settings** → **Password and authentication**에서 2FA를 설정하고, 복구 코드는 안전한 오프라인 장소에 보관하세요.
2. **이메일 개인정보 보호**: **Settings → Emails**에서 이메일 공개 설정을 확인하세요. 새 커밋에는 GitHub no-reply 주소를 사용하면 개인 이메일 노출을 줄일 수 있습니다. 이 설정은 과거 커밋의 이메일을 자동으로 바꾸지 않습니다.
3. **공개 데이터 확인**: 이 저장소는 공개입니다. 따라서 `baseball_records.json`의 사용자 ID, 승패, 시도 횟수, 날짜·시간도 누구나 볼 수 있고 복사할 수 있습니다. 공개가 원치 않는다면 저장소를 Private으로 바꾸거나 기록 파일을 제거하는 것을 검토하세요. 파일을 새 커밋에서 삭제해도 이전 커밋 기록에는 남을 수 있습니다.
4. **접근 권한 점검**: Settings의 **Sessions**, **Applications**, **Developer settings → Personal access tokens**에서 모르는 세션·앱·토큰이 있는지 확인하고 사용하지 않는 항목은 폐기하세요. 비밀번호나 토큰을 채팅, 코드, 공개 저장소에 입력하지 마세요.
5. **저장소 공개 설정**: 저장소의 **Settings → General**에서 저장소 공개 범위와 접근 권한을 확인할 수 있습니다.

공식 안내:
- [GitHub 2FA 설정 및 복구](https://docs.github.com/en/authentication/securing-your-account-with-two-factor-authentication-2fa)
- [커밋 이메일 설정 및 비공개 유지](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address)

## 프로젝트 다운로드

### ZIP 다운로드

1. [저장소 페이지](https://github.com/forpsj-1964/baseball)로 이동합니다.
2. **Code → Download ZIP**을 선택해 `main` 브랜치의 파일을 다운로드합니다.
3. 압축을 풀고 터미널에서 폴더로 이동합니다.

직접 다운로드 링크: [main 브랜치 ZIP](https://github.com/forpsj-1964/baseball/archive/refs/heads/main.zip)

ZIP은 현재 파일 스냅샷이며 Git 커밋 이력은 포함하지 않습니다.

### Git으로 복제

Git이 설치되어 있으면 다음 명령으로 전체 커밋 이력과 함께 복제할 수 있습니다.

```shell
git clone https://github.com/forpsj-1964/baseball.git
cd baseball
```

복제한 저장소를 최신 상태로 갱신하려면:

```shell
git pull origin main
```

### 개별 파일 다운로드 및 실행

- [현재 실행 파일 `baseball.py` 원문](https://raw.githubusercontent.com/forpsj-1964/baseball/main/baseball.py)
- Python 3.7 이상이 필요합니다.
- Linux/macOS: `python3 baseball.py`
- Windows: `py -3 baseball.py` (또는 설치된 Python에 연결된 `python baseball.py`)
- 기존 게임 기록을 유지하려면 `baseball_records.json`도 스크립트와 같은 폴더에 두세요. 프로그램은 이 폴더에 기록을 저장하므로 쓰기 권한이 필요합니다.

## 참고

이 문서는 확인 가능한 공개 저장소 정보와 일반적인 사용 절차를 정리한 것입니다. 비공개 계정 상태를 대신 확인하거나 변경한 것은 아닙니다. 이 문서 자체는 GitHub에 push하지 않았습니다.
