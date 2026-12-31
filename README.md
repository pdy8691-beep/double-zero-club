# Double Zero Club — Android 앱 (Capacitor)

Double Zero Club(룰렛·슬롯 소셜 카지노, **가상 칩 전용**)의 안드로이드 껍데기와 웹 자산, 스토어 자산, 개인정보처리방침을 담은 저장소입니다.

- 패키지: `com.parkdoyeon.doublezero` · versionCode 1 / versionName 1.0.0 · minSdk 24 · target/compile 36
- 앱 구성: Capacitor 8.7.2 (Node 불필요, `capacitor-libs/`에 소스 포함), **광고 SDK 없음**, 인터넷 권한 없음
- 게임: `app/src/main/assets/public/index.html` — 단일 HTML, 폰트 로컬 번들(`fonts/`), 세로 고정, 오프라인 동작
- 라이브 웹: https://pdy8691-beep.github.io/double-zero-club/ (개인정보처리방침 `privacy.html`, 브라우저 체험 `play.html`)

## 폴더

| 경로 | 내용 |
|---|---|
| `double-zero-club.properties` | 앱 주소·버전·개인정보 URL — **바꿀 때는 이 파일만** |
| `app/` | 안드로이드 모듈 (WebView 자산은 `app/src/main/assets/public/`) |
| `capacitor-libs/capacitor-android/` | Capacitor 코어 소스 (Node 없이 Gradle만으로 빌드) |
| `docs/` | GitHub Pages: `index.html`, `privacy.html`, `play.html`, `fonts/` |
| `store-kit/` | 아이콘 512, 그래픽 1024×500, 스크린샷 1080×1920, 소개문 |
| `scripts/make_web.py` | 원본 HTML → 오프라인 `index.html`/`play.html` 변환 (폰트 로컬화·safe-area) |
| `.github/workflows/android-build.yml` | push 시 debug APK + unsigned release AAB 빌드 |

## 빌드

GitHub Actions `Android Build (APK / AAB)`가 push마다 `assembleDebug bundleRelease`를 돌리고 `app-debug.apk`·`app-release-unsigned.aab`를 아티팩트로 남깁니다. 로컬 빌드는 JDK 21 + Android SDK 36이 필요합니다.

```sh
./gradlew assembleDebug bundleRelease
```

업로드용 서명 키는 저장소 **밖**(`work/upload-keys/double-zero-club/`)에 있습니다.

## 정책 메모

- **가상 칩 전용**: "Virtual chips only. Free to play. No real money gambling or prizes." — 게임 첫 화면·하우스 룰에 명시.
- 스토어 등록 시 타겟층 **만 18세 이상**, IARC 설문의 **모의 도박(Simulated Gambling)** 기준으로 작성.
- 광고 없음(AdMob SDK 미포함) · 인앱 결제 없음 · 계정 없음 · 수집 데이터 없음.
