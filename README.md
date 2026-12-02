# 헤리티지이음 선교팀 웹사이트

주소: https://heritageieum.kr

## 어떻게 돌아가나요

```
관리자 화면(Pages CMS)에서 글·사진 수정 → 저장
        ↓  (GitHub에 자동 저장)
GitHub Actions가 build.py 실행 → 사이트 새로 만들기 (1~2분)
        ↓
heritageieum.kr 에 반영
```

| 폴더·파일 | 내용 |
|---|---|
| `content/*.json` | 사이트의 모든 글. 관리자 화면이 이 파일들을 고칩니다 |
| `static/images/` | 관리자 화면에서 올린 사진이 저장되는 곳 |
| `templates/` | 디자인(style.css)과 동작(script.js) |
| `build.py` | 글과 디자인을 합쳐 `_site/`에 완성된 사이트를 만듭니다 |
| `.pages.yml` | 관리자 화면 메뉴와 입력 칸 설정 |
| `.github/workflows/deploy.yml` | 저장할 때마다 사이트를 자동으로 올리는 설정 |

## 처음 한 번만 하는 설정

### 1. GitHub에 올리기
1. github.com 계정을 만듭니다.
2. **GitHub Desktop**(desktop.github.com)을 설치하고 로그인합니다.
3. GitHub Desktop → File → **Add local repository** → 이 폴더를 고릅니다.
   "저장소가 아니다"라고 나오면 **create a repository**를 누릅니다.
4. 첫 저장(Commit) 후 **Publish repository**를 누릅니다. 이름은 `heritageieum`, "Keep this code private"는 체크 해제합니다.

### 2. GitHub Pages 켜기
1. GitHub의 저장소 → **Settings** → **Pages**
2. Source를 **GitHub Actions**로 바꿉니다.
3. **Custom domain**에 `heritageieum.kr`을 넣고 Save.

### 3. 가비아 DNS 연결
가비아 → My가비아 → DNS 관리툴 → heritageieum.kr → DNS 설정

| 타입 | 호스트 | 값 |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | `GitHub아이디.github.io.` |

연결되면(몇 분~하루) Settings → Pages에서 **Enforce HTTPS**를 켭니다.

### 4. 관리자 화면 연결
1. https://app.pagescms.org 에 들어가 **Sign in with GitHub**
2. 안내에 따라 Pages CMS 앱을 `heritageieum` 저장소에 설치합니다.
3. 저장소를 고르면 왼쪽에 메뉴 8개가 나옵니다.

## 평소에 고칠 때
1. https://app.pagescms.org 로그인
2. 왼쪽 메뉴에서 고칠 곳을 골라 수정하고 **Save**
3. 1~2분 뒤 heritageieum.kr 을 새로고침하면 반영되어 있습니다.

다른 팀원도 관리자로 쓰려면: GitHub 저장소 → Settings → Collaborators 에서 그분의 GitHub 아이디를 추가합니다.

## 검색 등록
1. 네이버 서치어드바이저(searchadvisor.naver.com), 구글 Search Console에 사이트를 등록합니다.
2. 소유 확인 방법으로 **HTML 태그**를 고르고, `content="…"` 안의 값만 복사해
   관리자 화면 → 기본 정보 → 네이버(구글) 소유 확인 코드에 붙여 넣고 저장합니다.
3. 2분 뒤 소유 확인 버튼을 누르고, 사이트맵 `https://heritageieum.kr/sitemap.xml` 을 제출합니다.

## 내 컴퓨터에서 미리 보기
```
python3 build.py
python3 -m http.server 5174 --directory _site
```
브라우저에서 http://localhost:5174
